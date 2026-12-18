"""
This script provides a testing framework for iLEAPP artifact modules.
It allows for running individual artifacts or entire modules against pre-defined
test cases (stored as .zip files containing forensic evidence) and comparing
the output against expected results.

Design Goals:
- Standalone Execution: Can be run from the command line for manual testing.
- IDE Integration: Designed to work as a task within the VS Code IDE for a
  streamlined developer experience.
- CI/CD Ready: Structured to be eventually integrated into continuous integration
  pipelines for automated regression testing.

Record baselines with TZ=UTC. The committed snapshots are UTC and CI runs UTC, so
recording on a host in any other zone bakes that offset into every column derived
from a naive datetime, and the snapshot then only reproduces on a machine set the
same way. It fails as a wrong value rather than an error.
"""

import sys
import os
import zipfile
import importlib
import json
from unittest.mock import MagicMock, patch
from contextlib import ExitStack
from pathlib import Path
from datetime import datetime, timezone, date
import time
import shutil
import subprocess
import argparse
import inspect
import stat

# Adjust import paths as necessary
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))
# import scripts.ilapfuncs as ilapfuncs
from scripts.context import Context
from scripts.search_files import (FileInfo, FileSeekerZip, _CLBX_VERSION_MEMBER, _PathPattern,
                                  match_form, windows_volume_roots)
from leapp_functions.app.artifact_result import ArtifactResult


def mock_logdevinfo(message):
    """
    Mocks the logdevinfo function to print to the console.

    Args:
        message (str): The message to log.
    """
    print(f"[LOGDEVINFO] {message}")


def mock_logfunc(message):
    """
    Mocks the logfunc function to print to the console.

    Args:
        message (str): The message to log.
    """
    print(f"[LOGFUNC] {message}")


def unwrap_data_list(data_list):
    """Unpacks a (data_list, html_data_list) artifact return the way artifact_processor
    does (scripts/ilapfuncs.py), so snapshots hold the plain rows the LAVA, TSV and
    timeline outputs consume instead of the two lists serialized as two giant rows."""
    if isinstance(data_list, tuple):
        return data_list[0]
    return data_list


def artifact_declaration_order(artifacts_info):
    """Artifact names mapped to their __artifacts_v2__ declaration position.

    Production runs a module's artifacts in declaration order (ileapp.py sorts
    plugins by category only, and that sort is stable), and modules with
    cross-artifact state depend on it, so tests must execute in the same order.
    """
    return {name: index for index, name in enumerate(artifacts_info)}


def order_like_seeker(staged_files, file_infos, paths, roots=None):
    """Order staged files the way a real zip run hands them to the artifact.

    ileapp.py searches each of the artifact's paths in declared order and
    extends files_found with that pattern's matches in archive order, so an
    artifact that takes the first match (get_file_path) sees the file of its
    first pattern. os.walk order depends on the file system (it flipped on the
    GitHub runner image of 2026-10-18), so it is not used for that. Files no
    pattern matches follow, sorted.

    ``roots`` are the Windows volume roots the seeker found in the whole archive,
    folder entries included; without them they are found from ``file_infos``.
    """
    if isinstance(paths, str):
        paths = (paths,)
    ordered = []
    seen = set()
    if roots is None:
        roots = windows_volume_roots(info.source_path for info in file_infos.values())
    for pattern in paths or ():
        matcher = _PathPattern(pattern)
        for extracted_path, info in file_infos.items():
            if extracted_path in seen:
                continue
            form = match_form(info.source_path)
            folds = bool(roots) and form.lstrip('/').startswith(roots)
            if matcher.matches('root/' + form, folds):
                ordered.append(extracted_path)
                seen.add(extracted_path)
    ordered.extend(sorted(path for path in staged_files if path not in seen))
    return ordered


def stage_case_members(zip_ref, temp_dir, file_infos):
    """
    Extracts a case zip into temp_dir recording what FileSeekerZip.search records.

    For each file member, file_infos maps the extracted path to a FileInfo holding
    the member name and the times FileSeekerZip itself reads for it (_member_times):
    from the member's NTFS or extended timestamp field (None where it has neither),
    or, in a CLBX zip, from the member's record in the CLBX metadata. The
    extracted file's modification time is then set as the seeker sets it: that
    modification time, else the member's date and time read as local time. So an
    artifact sees the values a real run of the same zip gives it, not the time of
    the test. Each member is staged under the name the seeker gives it. A CLBX
    zip's version and metadata members are not staged: a run hands
    an artifact only the members its patterns match.

    Args:
        zip_ref (zipfile.ZipFile): The open case zip, opened from a path.
        temp_dir (Path): Folder to extract into.
        file_infos (dict): Filled in place, keyed by extracted path.
    """
    # pylint: disable=protected-access
    seeker = FileSeekerZip(zip_ref.filename, str(temp_dir))
    try:
        clbx_own = {_CLBX_VERSION_MEMBER, *seeker._clbx.values()} if seeker._clbx else set()
        for info in zip_ref.infolist():
            if info.filename in clbx_own:
                continue
            # Staged under the name a run gives it. The seeker replaces characters
            # Windows cannot hold on every platform; ZipFile.extract replaces fewer,
            # and only on Windows, so a case recorded on macOS or Linux saw names a
            # real run never produces.
            extracted_path = seeker._extract_member(info.filename, source=info)
            if info.is_dir():
                continue
            creation_date, modification_date, staged, times = seeker._member_times(info.filename, info)
            kind = 'link' if stat.S_ISLNK(info.external_attr >> 16) else 'file'
            file_infos[extracted_path] = FileInfo(info.filename, creation_date, modification_date, kind,
                                                  times=times)
            seeker._set_staged_time(extracted_path, staged, info)
    finally:
        seeker.cleanup()


def process_artifact(zip_path, module_name, artifact_name, _artifact_data, target_os_version=None):
    """
    Processes a specific artifact from a given zip file.

    Args:
        zip_path (Path): Path to the zip file containing test data.
        module_name (str): Name of the artifact module.
        artifact_name (str): Name of the artifact function to test.
        _artifact_data (dict): Metadata about the artifact from the test case (unused).
        target_os_version (str, optional): OS version to mock for the test.

    Returns:
        tuple: (data_headers, data_list, run_time, last_commit_info,
                check_in_media_call_count, check_in_media_embedded_call_count)
    """
    module = importlib.import_module(f'scripts.artifacts.{module_name}')

    # Get the function to test
    func_to_test = getattr(module, artifact_name)

    # Extract the original function from the decorated one
    original_func = func_to_test
    while hasattr(original_func, '__wrapped__'):
        original_func = original_func.__wrapped__

    # Prepare mock objects
    # mock_report_folder = 'mock_report_folder'
    mock_seeker = MagicMock()
    mock_wrap_text = MagicMock()
    timezone_offset = 'UTC'

    # <<< NEW COUNTERS >>>
    check_in_media_call_count = 0
    check_in_media_embedded_call_count = 0

    # Capture original functions before patching if we need to call them
    # original_check_in_media = ilapfuncs.check_in_media
    # original_check_in_media_embedded = ilapfuncs.check_in_embedded_media

    # A plain dict, as in the real seekers: stage_case_members fills it once the
    # case zip is extracted, and a path it does not hold is simply absent.
    mock_seeker.file_infos = {}

    all_files = []

    # Create the base temp directory if it doesn't exist. It is absolute because on
    # Windows get_sqlite_db_path puts \\?\ in front of a database path, and SQLite
    # cannot open a relative path with that prefix.
    base_temp_dir = Path('admin/test/temp').resolve()
    base_temp_dir.mkdir(parents=True, exist_ok=True)

    # Create a temporary directory no earlier case used. Two cases of one artifact
    # can start within the same second, and on Windows a file an artifact left open
    # survives the cleanup at the end, so a reused name hands one case's files to
    # the next.
    temp_dir = unused_temp_dir(base_temp_dir, module_name, artifact_name)
    # On Windows a run puts \\?\ in front of its output folder, so every path an
    # artifact is handed carries it. Stage under the same form, so a test sees the
    # paths a run gives.
    if os.name == 'nt':
        temp_dir = Path('\\\\?\\' + str(temp_dir))

    # Define mock_report_folder path within the temp_dir and create it
    mock_report_folder_path = temp_dir / 'mock_reports'
    mock_report_folder_path.mkdir(parents=True, exist_ok=True)

    # Get the module file path
    module_file_path = module.__file__

    last_commit_info = get_last_commit_info(module_file_path)

    try:
        # Extract all files from the zip
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            stage_case_members(zip_ref, temp_dir, mock_seeker.file_infos)

            # Recursively get all files
            staged_files = []
            for root, _, files in os.walk(temp_dir):
                for file in files:
                    staged_files.append(os.path.join(root, file))
            artifact_paths = getattr(module, '__artifacts_v2__', {}).get(artifact_name, {}).get('paths')
            roots = windows_volume_roots(name for name in zip_ref.namelist()
                                         if not name.startswith("__MACOSX"))
            all_files.extend(order_like_seeker(staged_files, mock_seeker.file_infos,
                                               artifact_paths, roots))

        # Mock for lava_db connection and cursor
        mock_lava_cursor_instance = MagicMock()
        mock_lava_cursor_instance.execute.return_value = mock_lava_cursor_instance
        mock_lava_cursor_instance.fetchone.return_value = None
        mock_lava_cursor_instance.fetchall.return_value = []

        mock_lava_db_instance = MagicMock()
        mock_lava_db_instance.cursor.return_value = mock_lava_cursor_instance
        mock_lava_db_instance.commit.return_value = None

        # <<< NEW MOCKS FOR CHECK_IN_MEDIA >>>
        def mocked_check_in_media(file_path, *_args, **_kwargs):
            nonlocal check_in_media_call_count
            check_in_media_call_count += 1
            # Simplified return for counter, avoiding deep side effects of original if problematic
            return f"mock_hash_for_{os.path.basename(str(file_path))}"


        def mocked_check_in_embedded_media(*_args, **_kwargs):
            nonlocal check_in_media_embedded_call_count
            check_in_media_embedded_call_count += 1
            # Similar to above, call original or return dummy
            return "mock_embedded_html_path"

        def mocked_lava_get_full_media_info(_media_ref_id):
            # Return a dictionary to support string indexing used in artifacts and ilapfuncs
            # The last element should be a Unix timestamp for the modification date.
            # Using Jan 24, 1984 - the day the first Mac went on sale.
            mac_bday_ts = 443750400
            return {
                'media_ref_id': 'mock_media_ref_id',
                'media_item_id': 'mock_media_item_id',
                'module_name': 'mock_module_name',
                'artifact_name': 'mock_artifact_name',
                'name': 'mock_name',
                'source_path': 'mock_source_path',
                'extraction_path': 'mock_extraction_path',
                'type': 'image/png',
                'metadata': 'mock_metadata',
                'created_at': mac_bday_ts,
                'updated_at': mac_bday_ts,
                'is_embedded': 0
            }

        patches = [
            patch('scripts.ilapfuncs.logdevinfo', mock_logdevinfo, create=True),
            patch(f'scripts.artifacts.{module_name}.logdevinfo', mock_logdevinfo, create=True),
            patch(f'scripts.artifacts.{module_name}.logfunc', mock_logfunc, create=True),
            patch('scripts.lavafuncs.lava_db', mock_lava_db_instance),
            # <<< ADD PATCHES FOR CHECK_IN_MEDIA FUNCTIONS >>>
            # Patch it in ilapfuncs (where it's defined)
            patch('scripts.ilapfuncs.check_in_media', mocked_check_in_media),
            patch('scripts.ilapfuncs.check_in_embedded_media', mocked_check_in_embedded_media),
            # Also patch it directly in the artifact module's namespace if it's imported there like:
            # from scripts.ilapfuncs import check_in_media
            patch(f'scripts.artifacts.{module_name}.check_in_media', mocked_check_in_media, create=True),
            patch(f'scripts.artifacts.{module_name}.check_in_embedded_media', mocked_check_in_embedded_media, create=True),
            patch(f'scripts.artifacts.{module_name}.lava_get_full_media_info', mocked_lava_get_full_media_info, create=True)

        ]

        # If a target OS version is provided, mock iOS.get_version() where the
        # core defines it (iLEAPP); other cores have no such class to mock.
        import scripts.ilapfuncs as _ilapfuncs
        if target_os_version and hasattr(_ilapfuncs, 'iOS'):
            mock_ios_get_version = MagicMock(return_value=target_os_version)
            patches.append(patch('scripts.ilapfuncs.iOS.get_version', mock_ios_get_version))

        with ExitStack() as stack:
            for p in patches:
                stack.enter_context(p)

            all_artifacts_info = getattr(module, '__artifacts_v2__', {})
            artifact_info = all_artifacts_info.get(artifact_name, {})

            # The case zip is extracted into temp_dir, so temp_dir is this run's
            # equivalent of the seeker's data folder. Without it get_relative_path
            # is a no-op here and a path column records the recorder's own
            # directory instead of the extraction-relative path.
            Context.set_data_folder(str(temp_dir))
            Context.set_report_folder(str(mock_report_folder_path))
            Context.set_seeker(mock_seeker)
            Context.set_files_found(all_files)
            Context.set_artifact_info(artifact_info)
            Context.set_module_name(module_name)
            Context.set_module_file_path(module_file_path)
            Context.set_artifact_name(artifact_name)

            start_time = time.time()
            try:
                sig = inspect.signature(original_func)
                if len(sig.parameters) == 1:
                    result = original_func(Context)
                else:
                    result = original_func(all_files,
                                           str(mock_report_folder_path),
                                           mock_seeker,
                                           mock_wrap_text,
                                           timezone_offset)
                if isinstance(result, ArtifactResult):
                    # No LAVA run is active here, so a writer-style module kept its rows in
                    # memory; read them back the way artifact_processor would iterate them.
                    data_headers, data_list = result.headers, list(result)
                else:
                    data_headers, data_list, _ = result
            finally:
                Context.clear()

            data_list = unwrap_data_list(data_list)

            end_time = time.time()

        return data_headers, data_list, end_time - start_time, last_commit_info, \
            check_in_media_call_count, check_in_media_embedded_call_count

    finally:
        if temp_dir.exists():
            shutil.rmtree(temp_dir, ignore_errors=True)


def calculate_data_size(data_list):
    """
    Calculates the total size of data in a list of rows.

    Args:
        data_list (list): A list of rows, where each row is a list or tuple of items.

    Returns:
        int: Total size in bytes when encoded as UTF-8.
    """
    return sum(len(str(item).encode('utf-8')) for row in data_list for item in row)


def load_test_cases(module_name):
    """
    Loads test cases for a module from its JSON metadata file.

    Args:
        module_name (str): Name of the module.

    Returns:
        dict: Test cases data.
    """
    cases_file = Path(f'admin/test/cases/testdata.{module_name}.json')
    with open(cases_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_artifact_names(_module_name, test_cases):
    """
    Retrieves all artifact names defined in the test cases for a module.

    Args:
        module_name (str): Name of the module.
        test_cases (dict): Test cases data.

    Returns:
        list: List of artifact names.
    """
    artifact_names = {}
    for case in test_cases.values():
        artifact_names.update(dict.fromkeys(case['artifacts'].keys()))
    return list(artifact_names)


def select_case(test_cases):
    """
    Prompts the user to select a test case from the available ones.

    Args:
        test_cases (dict): Test cases data.

    Returns:
        str: The selected case name, or 'all' for all cases.
    """
    sorted_cases = sorted(test_cases.keys())
    valid_cases = []
    invalid_cases = []

    for case_num in sorted_cases:
        case_data = test_cases[case_num]
        has_files = any(artifact.get('file_count', 0) > 0
                        for artifact in case_data['artifacts'].values())
        if has_files:
            valid_cases.append(case_num)
        else:
            invalid_cases.append(case_num)

    if not valid_cases:
        print("No valid test cases with responsive files found for this module.")
        return None

    if invalid_cases:
        print("Test cases with no responsive files:")
        for case_num in invalid_cases:
            print(f"- {case_num}")
        print()

    print("Available test cases:")
    for i, case_num in enumerate(valid_cases, 1):
        case_data = test_cases[case_num]
        input_path = case_data.get('make_data', {}).get('input_data_path', 'N/A')
        input_filename = os.path.basename(input_path)
        description = case_data.get('description', 'No description')
        print(f"{i}. {case_num}")
        print(f"   Input: {input_filename}")
        print(f"   Description: {description}")
        print()

    print("\nEnter case number, name, or press Enter for all cases (Ctrl+C to exit):")
    try:
        case_choice = input().strip().lower()
        if case_choice == '' or case_choice == 'all':
            return 'all'
        try:
            index = int(case_choice) - 1
            if 0 <= index < len(valid_cases):
                return valid_cases[index]
        except ValueError:
            if case_choice in valid_cases:
                return case_choice
        print("Invalid choice. Please try again.")
        return select_case(test_cases)
    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit(0)


def select_artifact(artifact_names, test_cases):
    """
    Prompts the user to select an artifact to test.

    Args:
        artifact_names (list): List of all artifact names in the module.
        test_cases (dict): Test cases data.

    Returns:
        str: The selected artifact name, or 'all' for all artifacts.
    """
    artifacts_with_data = []
    artifacts_without_data = []
    sorted_artifacts = sorted(artifact_names)

    for name in sorted_artifacts:
        has_data = False
        for case_data in test_cases.values():
            if name in case_data['artifacts'] and \
                    case_data['artifacts'][name].get('file_count', 0) > 0:
                has_data = True
                break
        if has_data:
            artifacts_with_data.append(name)
        else:
            artifacts_without_data.append(name)

    if artifacts_without_data:
        print("Artifacts with no test data available:")
        for name in artifacts_without_data:
            print(f"- {name}")
        print()

    if not artifacts_with_data:
        print("No test data found for any artifacts in this module. Exiting.")
        sys.exit(0)

    print("Available artifacts with test data:")
    for i, name in enumerate(artifacts_with_data, 1):
        print(f"{i}. {name}")

    print("\nEnter artifact number, name, or press Enter for all artifacts "
          "(Ctrl+C to exit):")
    try:
        artifact_choice = input().strip().lower()
        if artifact_choice == '' or artifact_choice == 'all':
            return 'all'
        try:
            index = int(artifact_choice) - 1
            if 0 <= index < len(artifacts_with_data):
                return artifacts_with_data[index]
        except ValueError:
            if artifact_choice in artifacts_with_data:
                return artifact_choice
        print("Invalid choice. Please try again.")
        return select_artifact(artifact_names, test_cases)
    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit(0)


def convert_to_unix_time(value):
    """
    Converts a datetime to a Unix timestamp, and a date to its ISO text.

    A naive datetime is read as UTC, as lavafuncs stores it. datetime.timestamp() reads a
    naive value as the host's local time, so a module that returns naive UTC datetimes (a
    decoded NSDate, for one) recorded a different snapshot on every host timezone, and
    could only be excluded from the comparison. A date has no timestamp() at all; it is
    stored as YYYY-MM-DD text, as lavafuncs stores it.

    Args:
        value: The object to convert.

    Returns:
        int, str or object: Unix timestamp for a datetime, ISO text for a date, otherwise
        the original value.
    """
    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return int(value.timestamp())
    if isinstance(value, date):
        return value.isoformat()
    return value


def previous_row_count(output_dir, module_name, artifact, case):
    """Rows in the newest existing snapshot for this unit, or None if there is none."""
    snapshots = sorted(Path(output_dir).glob(f"{module_name}.{artifact}.{case}.*.json"))
    if not snapshots:
        return None
    try:
        with open(snapshots[-1], encoding='utf-8') as handle:
            return len(json.load(handle).get("data") or [])
    except (OSError, ValueError):
        return None


def process_data(headers, data):
    """
    Processes artifact output data for comparison, handling datetime conversions.

    Args:
        headers (list): Artifact output headers.
        data (list): Artifact output data rows.

    Returns:
        tuple: (processed_headers, processed_data)
    """
    datetime_indices = [i for i, header in enumerate(headers) if isinstance(header, tuple)
                        and header[1].lower() in ['datetime', 'date']]

    processed_headers = [header[0] if isinstance(header, tuple) else header for header in headers]
    processed_data = []
    temp_prefixes = staged_temp_prefixes()

    for row in data:
        processed_row = []
        for i, value in enumerate(row):
            if i in datetime_indices:
                processed_row.append(convert_to_unix_time(value))
            elif isinstance(value, (datetime, date)):
                processed_row.append(convert_to_unix_time(value))
            elif isinstance(value, str):
                processed_row.append(relative_temp_path(value, temp_prefixes))
            else:
                processed_row.append(value)
        processed_data.append(processed_row)

    return processed_headers, processed_data


def unused_temp_dir(base_temp_dir, module_name, artifact_name):
    """A path under base_temp_dir, named extract_<module>_<artifact>_<n>, that does not exist."""
    stamp = time.time_ns()
    while True:
        candidate = base_temp_dir / f'extract_{module_name}_{artifact_name}_{stamp}'
        if not candidate.exists():
            return candidate
        stamp += 1


def staged_temp_prefixes():
    r"""(absolute, relative) spellings of admin/test/temp in the working directory.

    On Windows the harness stages under the \\?\ form, as a run does, and an
    artifact can hand that back as \\?\ or //?/. The longest spellings come first,
    because the bare ones are part of the prefixed ones.
    """
    root = Path('admin/test/temp').resolve().parents[2]
    bare = {str(root), root.as_posix()}
    spellings = (bare | {'\\\\?\\' + s.replace('/', '\\') for s in bare}
                 | {'//?/' + s.replace('\\', '/') for s in bare})
    pairs = [(f'{spelling}{sep}admin{sep}test{sep}temp{sep}', f'admin{sep}test{sep}temp{sep}')
             for spelling in spellings for sep in ('/', '\\')]
    return sorted(pairs, key=lambda pair: (-len(pair[0]), pair[0]))


def relative_temp_path(value, prefixes):
    """A string with the working directory taken off any staged path in it.

    process_artifact stages into an absolute admin/test/temp, so a path an artifact
    reports without get_relative_path carries this machine's folders. Snapshots
    record it from admin/test/temp on, as they did when the folder was relative,
    so they hold no local path and compare alike on every machine.
    """
    for absolute, relative in prefixes:
        value = value.replace(absolute, relative)
    return value


def main(module_name, artifact_name=None, case_number=None, allow_empty=False):
    """
    Main entry point for testing module artifacts.

    Args:
        module_name (str): Name of the module to test.
        artifact_name (str, optional): Name of the artifact to test.
        case_number (str, optional): Case number to test.
    """
    try:
        test_cases = load_test_cases(module_name)
        artifact_names = get_artifact_names(module_name, test_cases)

        if artifact_name is None:
            artifact_name = select_artifact(artifact_names, test_cases)
        elif artifact_name.lower() == 'all':
            artifact_name = 'all'

        if case_number is None:
            case_number = select_case(test_cases)
        elif case_number.lower() == 'all':
            case_number = 'all'

        if case_number is None:
            print("No valid test cases available. Exiting.")
            return

        cases_to_process = [case_number] if case_number != 'all' \
            else [case for case in test_cases.keys()
                  if any(artifact.get('file_count', 0) > 0
                         for artifact in test_cases[case]['artifacts'].values())]
        artifacts_to_process = [artifact_name] if artifact_name != 'all' else artifact_names

        module = importlib.import_module(f'scripts.artifacts.{module_name}')
        artifacts_info = getattr(module, '__artifacts_v2__', {})

        # Execute in production's order so cross-artifact state (module-level maps
        # populated by earlier artifacts) matches a real run, and so two recordings
        # of the same code and data cannot differ by iteration order.
        declaration_order = artifact_declaration_order(artifacts_info)
        artifacts_to_process = sorted(
            artifacts_to_process,
            key=lambda name: (declaration_order.get(name, len(declaration_order)), name))

        for case in cases_to_process:
            case_data = test_cases[case]
            for artifact in artifacts_to_process:
                if artifact in case_data['artifacts']:
                    artifact_data_for_function = case_data['artifacts'][artifact] # Renamed to avoid conflict

                    if artifact_data_for_function.get('file_count', 0) == 0:
                        print(f"\nSkipping artifact: {artifact} for case: {case} (no files found)")
                        continue

                    print(f"\nTesting artifact: {artifact} for case: {case}")
                    zip_path = Path('admin/test/cases/data') / module_name / f"testdata.{module_name}.{artifact}.{case}.zip"
                    artifact_info_v2 = artifacts_info.get(artifact, {}) # Renamed to avoid conflict
                    start_datetime = datetime.now(timezone.utc)

                    # Extract os_version from case_data
                    image_info = case_data.get("image_info", {})
                    current_os_version = image_info.get("os_version")
                    if current_os_version:
                        print(f"Using OS version from test case data for {case}: {current_os_version}")
                    else:
                        print(f"Warning: 'os_version' not found in image_info for {case}. "
                              "iOS.get_version() will not be specifically mocked.")

                    headers, data, run_time, last_commit_info, media_checkins_count, media_embedded_checkins_count = \
                        process_artifact(zip_path, module_name, artifact, artifact_data_for_function,
                                         target_os_version=current_os_version)

                    processed_headers, processed_data = process_data(headers, data)

                    end_datetime = datetime.now(timezone.utc)

                    result = {
                        "metadata": {
                            "module_name": module_name,
                            "artifact_name": artifact_info_v2.get('name', artifact),
                            "function_name": artifact,
                            "case_number": case,
                            "number_of_columns": len(processed_headers),
                            "number_of_rows": len(processed_data),
                            "total_data_size_bytes": calculate_data_size(processed_data),
                            "media_checkins": media_checkins_count,
                            "media_embedded_checkins": media_embedded_checkins_count,
                            "input_zip_path": str(zip_path),
                            "start_time": start_datetime.isoformat(),
                            "end_time": end_datetime.isoformat(),
                            "run_time_seconds": run_time,
                            "last_commit": last_commit_info
                        },
                        "headers": processed_headers,
                        "data": processed_data
                    }

                    output_dir = Path('admin/test/results') / module_name
                    output_dir.mkdir(parents=True, exist_ok=True)

                    # An artifact that needs an optional dependency disables itself and
                    # returns nothing when that dependency is absent, so a recording made
                    # on a machine without it replaces real rows with zero and the
                    # snapshot then asserts the absence as the correct answer. Refuse the
                    # overwrite rather than trust the recorder to notice: Threema goes
                    # from 33 messages to 0 without sqlcipher3, which has no wheel on
                    # every platform. Pass --allow-empty when the artifact genuinely
                    # stopped finding anything.
                    prior_rows = previous_row_count(output_dir, module_name, artifact, case)
                    if not processed_data and prior_rows and not allow_empty:
                        print(f"REFUSED to record {module_name} - {artifact} - Case {case}: "
                              f"this run produced 0 rows but the existing snapshot has "
                              f"{prior_rows}. Check the run log for a disabled capability "
                              f"(a missing optional dependency logs one line and carries on). "
                              f"Re-run with --allow-empty if the artifact really finds nothing now.")
                        continue

                    output_file = output_dir / f"{module_name}.{artifact}.{case}.{start_datetime.strftime('%Y%m%d%H%M%S')}.json"

                    with open(output_file, 'w', encoding='utf-8') as f:
                        json.dump(result, f, indent=2, default=str)

                    print(f"Test results for {module_name} - {artifact} - Case {case} saved to {output_file}")
                    print(f"Processed {len(processed_data)} rows in {run_time:.2f} seconds. "
                          f"Media Checkins: {media_checkins_count}. "
                          f"Media Embedded Checkins: {media_embedded_checkins_count}.")
                else:
                    print(f"\nSkipping artifact: {artifact} for case: {case} (not found in test data)")

        print("\nTesting completed.")

    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit(0)


def get_last_commit_info(file_path):
    """
    Retrieves the last git commit information for a given file.

    Args:
        file_path (str): Path to the file.

    Returns:
        dict: Dictionary containing commit hash, author, date, and message.
    """
    try:
        # Get the last commit hash
        git_log = subprocess.check_output(
            ['git', 'log', '-n', '1', '--pretty=format:%H%x00%an%x00%ae%x00%ad%x00%s', '--', file_path],
            # git writes UTF-8; the locale default (cp1252 on Windows) fails on a
            # name or subject outside it.
            encoding='utf-8', errors='replace').strip()
        if not git_log:
            # File is not yet in git history
            return {
                'hash': 'Uncommitted',
                'author_name': 'N/A',
                'author_email': 'N/A',
                'date': datetime.now().isoformat(),
                'message': 'File not yet committed to git'
            }
        # NUL separates the fields: a name or subject can hold '|', and GitHub's
        # merge commit for a pull request carries the author's display name.
        commit_hash, author_name, author_email, commit_date, commit_message = \
            git_log.split('\x00', 4)

        # Convert the commit date to ISO format
        commit_date = datetime.strptime(
            commit_date, '%a %b %d %H:%M:%S %Y %z').isoformat()

        return {
            'hash': commit_hash,
            'author_name': author_name,
            'author_email': author_email,
            'date': commit_date,
            'message': commit_message
        }
    except subprocess.CalledProcessError:
        return None
    except OSError:
        # git is not installed or not on PATH; the run itself does not need it.
        return {
            'hash': 'unknown',
            'author_name': 'unknown',
            'author_email': 'unknown',
            'date': 'unknown',
            'message': 'git not available'
        }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Test module artifacts")
    parser.add_argument("module_name", help="Name of the module to test")
    parser.add_argument("-a", "--artifact",
                        help="Name of the artifact to test (or 'all' for all artifacts)",
                        default=None)
    parser.add_argument("-c", "--case",
                        help="Case number to test (or 'all' for all cases)",
                        default=None)

    parser.add_argument("--allow-empty", action="store_true",
                        help="Record a snapshot even when this run produced 0 rows and the "
                             "existing one has rows. Without it that overwrite is refused, "
                             "because an artifact whose optional dependency is missing "
                             "returns nothing and the snapshot would assert that as correct.")

    args = parser.parse_args()

    main(args.module_name, args.artifact, args.case, args.allow_empty)
