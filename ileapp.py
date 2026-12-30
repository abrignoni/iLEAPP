import hashlib
#!/usr/bin/env python3

import pathlib
import json
import argparse
import io
import pytz
import os.path
import typing
import scripts.report as report
import scripts.artifact_report as artifact_report
import traceback
import sys

import scripts.plugin_loader as plugin_loader
import leapp_functions.app.history as history
from leapp_functions.app import heic_check

from shutil import copy2
from scripts.search_files import *  # pylint: disable=wildcard-import,unused-wildcard-import
from scripts.raw_image import FileSeekerRaw, cli_raw_input, input_text, logical_among, logical_refusal
from scripts.ilapfuncs import *  # pylint: disable=wildcard-import,unused-wildcard-import
from scripts.html_safe import esc
from leapp_functions.app.input_type import cli_backup_keys, decrypt_itunes_backup, log_backup_password
from leapp_functions.app.output import validate_output_folder_available
from leapp_functions.app.platform import full_path, long_path, short_path
from scripts.version_info import check_runtime_dependencies
from leapp_functions import leapp
from time import process_time, gmtime, strftime, perf_counter
from scripts.lavafuncs import *  # pylint: disable=wildcard-import,unused-wildcard-import
from scripts.context import Context
from scripts.utf16_halves import HALVES
from scripts.ios_keychain import report_supplied_keychain
from scripts.lavafuncs import lava_json_name


# How many of the slowest artifacts to list at the end of a run. Enough to show a
# pattern, short enough that nobody has to scroll past it.
SLOWEST_ARTIFACTS_TO_REPORT = 10


def validate_args(args):
    if args.artifact_paths or args.create_profile_casedata:
        return  # Skip further validation if --artifact_paths is used

    # Ensure other arguments are provided
    mandatory_args = ['input_path', 'output_path', 't']
    for arg in mandatory_args:
        value = getattr(args, arg)
        if value is None:
            raise argparse.ArgumentError(None, f'No {arg.upper()} provided. Run the program again.')

    # Check existence of paths
    if not os.path.exists(args.input_path):
        raise argparse.ArgumentError(None, f'INPUT path \'{args.input_path}\' does not exist! Run the program again.')
    # Several images are read together only as a raw image set (the members of a RAID set)
    more_paths = getattr(args, 'input_paths', [args.input_path])[1:]
    if more_paths and args.t != 'raw':
        raise argparse.ArgumentError(None, 'Several INPUT paths are read together only with -t raw, as '
                                           'the member images of a RAID set. Run the program again.')
    for more_path in more_paths:
        if not os.path.exists(more_path):
            raise argparse.ArgumentError(None, f'INPUT path \'{more_path}\' does not exist! Run the program again.')
    logical = logical_among(getattr(args, 'input_paths', [args.input_path]))
    if logical is not None:
        raise argparse.ArgumentError(None, logical_refusal(logical))

    if not os.path.exists(args.output_path):
        raise argparse.ArgumentError(None, f'OUTPUT path \'{args.output_path}\' does not exist! Run the program again.')
    if not os.path.isdir(os.path.abspath(args.output_path)):
        raise argparse.ArgumentError(None, f'OUTPUT path \'{args.output_path}\' must be a directory! Run the program again.')

    # Validate new folder name for output path
    output_folder_valid, output_folder_error = validate_output_folder_available(
        os.path.abspath(args.output_path), args.custom_output_folder)
    if not output_folder_valid:
        raise argparse.ArgumentError(None, output_folder_error)

    # Validate input_path based on type
    abs_input_path = full_path(args.input_path)
    if args.t == 'fs': # Filesystem input type
        # Check if input path is a directory
        if not os.path.isdir(abs_input_path):
            raise argparse.ArgumentError(None, f'INPUT path \'{args.input_path}\' is not a directory. Type "fs" requires '
                                               f'a directory input. Run the program again.')
        # Check if directory is empty
        if not os.listdir(abs_input_path):
            raise argparse.ArgumentError(None, f'Input directory \'{args.input_path}\' is empty. Run the program again.')
    elif args.t == 'file': # Single file input type
        if not os.path.isfile(abs_input_path):
            raise argparse.ArgumentError(None, f'INPUT path \'{args.input_path}\' is not a file. Type "file" requires a '
                                               f'single file input. Run the program again.')

    if args.load_case_data and not os.path.exists(args.load_case_data):
        raise argparse.ArgumentError(None, 'LEAPP Case Data file not found! Run the program again.')

    if args.load_profile and not os.path.exists(args.load_profile):
        raise argparse.ArgumentError(None, f'{leapp.name} Profile file not found! Run the program again.')

    if args.keychain and not os.path.isfile(args.keychain):
        raise argparse.ArgumentError(None, 'Keychain file not found! Run the program again.')

    try:
        pytz.timezone(args.timezone)
    except pytz.UnknownTimeZoneError as ex:
        raise argparse.ArgumentError(
            None, 'Unknown timezone! Run the program again.') from ex


def create_profile(plugins, path):
    available_modules = [(module_data.category, module_data.name) for module_data in plugins]
    available_modules.sort()
    modules_in_profile = {}

    user_choice = ''
    print(f'--- {leapp.name} Profile file creation ---\n')
    instructions = 'You can type:\n'
    instructions += '   - \'a\' to add or remove modules in the profile file\n'
    instructions += '   - \'l\' to display the list of all available modules with their number\n'
    instructions += '   - \'p\' to display the modules added into the profile file\n'
    instructions += '   - \'q\' to quit and save\n'
    while not user_choice:
        print(instructions)
        user_choice = input('Please enter your choice: ').lower()
        print()
        if user_choice == "l":
            print('Available modules:')
            for number, available_module in enumerate(available_modules):
                print(number + 1, available_module)
            print()
            user_choice = ''
        elif user_choice == "p":
            if modules_in_profile:
                for number, module in modules_in_profile.items():
                    print(number, module)
                print()
            else:
                print('No module added to the profile file\n')
            user_choice = ''
        elif user_choice == 'a':
            modules_numbers = input('Enter the numbers of modules, seperated by a comma, to add or remove in the profile file: ')
            modules_numbers = modules_numbers.split(',')
            modules_numbers = [module_number.strip() for module_number in modules_numbers]
            for module_number in modules_numbers:
                if module_number.isdigit():
                    module_number = int(module_number)
                    if module_number > 0 and module_number <= len(available_modules):
                        if module_number not in modules_in_profile:
                            module_to_add = available_modules[module_number - 1]
                            modules_in_profile[module_number] = module_to_add
                            print(f'module number {module_number} {module_to_add} was added')
                        else:
                            module_to_remove = modules_in_profile[module_number]
                            print(f'module number {module_number} {module_to_remove} was removed')
                            del modules_in_profile[module_number]
                    else:
                        print('Please enter the number of a module!!!\n')
            print()
            user_choice = ''
        elif user_choice == "q":
            if modules_in_profile:
                modules = [module_info[1] for module_info in modules_in_profile.values()]
                profile_filename = ''
                while not profile_filename:
                    profile_filename = input('Enter the name of the profile: ')
                profile_filename += leapp.profile_extension
                filename = os.path.join(path, profile_filename)
                with open(filename, "wt", encoding="utf-8") as profile_file:
                    json.dump({"leapp": leapp.name.lower(), "format_version": 1, "plugins": modules}, profile_file)
                print('\nProfile saved:', filename)
                print()
            else:
                print('No module added. The profile file was not created.\n')
                print()
            return
        else:
            print('Please enter a valid choice!!!\n')
            user_choice = ''

def create_casedata(path):
    case_data_values = {}
    print('--- LEAPP Case Data file creation ---\n')
    print('Enter the following information:')
    case_data_values['Case Number'] = input("Case Number: ")
    case_data_values['Agency'] = input("Agency: ")
    case_data_values['Examiner'] = input("Examiner : ")
    print()
    case_data_filename = ''
    while not case_data_filename:
        case_data_filename = input('Enter the name of the Case Data file: ')
    case_data_filename += leapp.casedata_extension
    filename = os.path.join(path, case_data_filename)
    with open(filename, "wt", encoding="utf-8") as case_data_file:
        json.dump({"leapp": "case_data", "case_data_values": case_data_values}, case_data_file)
    print('\nCase Data file saved:', filename)
    print()
    return

def profile_plugins_not_found(profile_plugins, available_plugins):
    """Names a profile lists that match no available artifact, sorted.

    Profiles select artifacts by exact name. A name that was later changed, even only in
    case, selected nothing and said nothing, so a profile could run fewer artifacts than it
    lists without the examiner knowing.
    """
    available = {plugin.name for plugin in available_plugins}
    return sorted(name for name in profile_plugins if name not in available)


def main():
    check_runtime_dependencies()
    parser = argparse.ArgumentParser(description=f'{leapp.name} v{leapp.version}: {leapp.description}.')
    parser.add_argument('-t', choices=['fs', 'tar', 'zip', 'gz', 'itunes', 'file', 'raw'], required=False, action="store",
                        help=("Specify the input type. "
                              "'fs' for a folder containing extracted files with normal paths and names, "
                              "'tar', 'zip', or 'gz' for compressed packages containing files with normal names, "
                              "'itunes' for a folder containing a raw iTunes backup with hashed paths and names, "
                              "'raw' for a disk image (.img, .dd, .bin, or any numbered .001 segment of a split "
                              "set) or an acquisition (EnCase/EWF .E01, SMART .s01, EWF2 .Ex01, AFF .aff, AFM "
                              ".afm, or any .aff in an AFD folder, AFF4 .aff4, an Apple .dmg, with any "
                              ".dmgpart files beside it, .sparseimage, or .sparsebundle folder, or a virtual "
                              "machine disk, .vhd, .vhdx, .vmdk or .qcow2), read in "
                              "place without mounting (logical evidence, an EnCase .L01 or .Lx01 or FTK Imager "
                              ".ad1, is read as the files it holds): its "
                              "NTFS, FAT32, FAT16, FAT12, exFAT, ext2/3/4, F2FS, HFS+, APFS, QNX6, QNX4, "
                              "ETFS, EFS, SquashFS, JFFS2, UBI/UBIFS, YAFFS and QNX IFS volumes "
                              "are searched directly, "
                              "'file' for a single file input."))
    parser.add_argument('-o', '--output_path', required=False, action="store",
                        help='Path to base output folder (this must exist)')
    parser.add_argument('-i', '--input_path', required=False, action="store", nargs='+',
                        help='Path to input file/folder. With -t raw, several disk images can be given, '
                             'the member images of a RAID set (Linux md, or LVM2 across disks), and they '
                             'are read together')
    parser.add_argument('--no-find-members', dest='no_find_members', required=False, action='store_true',
                        help='With -t raw and one image that holds a RAID member: read only that image. '
                             'Without this, the other members are looked for in its folder, by what each '
                             'file records about itself, listed with what was left out and why, and read '
                             'with it')
    parser.add_argument('--image_password_file', required=False, action="store",
                        help='For an encrypted image (-t raw; an Apple disk image, an encrypted '
                             'AFF or an FTK Imager AD-encrypted set), or a BitLocker, encrypted '
                             'APFS or LUKS volume in an image: read its password (for BitLocker, a '
                             'password or recovery password; for APFS, a password or personal '
                             'recovery key; for LUKS, a passphrase) from the first line of this '
                             'file')
    parser.add_argument('--image_password_env', required=False, action="store",
                        help='For an encrypted image, or a BitLocker, encrypted APFS or LUKS '
                             'volume in one (-t raw): take its password from this environment '
                             'variable. Without either, it is asked for at a terminal')
    parser.add_argument('--image_private_key', required=False, action="store",
                        help='For an image sealed to a certificate (-t raw; an Apple disk image, '
                             'an AFF or an FTK Imager AD-encrypted set): the certificate\'s RSA '
                             'private key file, unencrypted, as PEM or DER')
    parser.add_argument('--bitlocker_key', required=False, action="append", default=[],
                        help='For a BitLocker volume in an image (-t raw): its startup key '
                             '(.BEK) file. Repeatable')
    parser.add_argument('-tz', '--timezone', required=False, action="store", default='UTC', type=str, help="Timezone name (e.g., 'America/New_York')")
    parser.add_argument('-w', '--wrap_text', required=False, action="store_false", default=True,
                        help='Do not wrap text for output of data files')
    parser.add_argument('-m', '--load_profile', required=False, action="store", help=f"Path to {leapp.name} Profile file ({leapp.profile_extension}).")
    parser.add_argument('-d', '--load_case_data', required=False, action="store", help=f"Path to LEAPP Case Data file ({leapp.casedata_extension}).")
    parser.add_argument('-c', '--create_profile_casedata', required=False, action="store",
                        help=(f"Generate an {leapp.name} Profile file ({leapp.profile_extension}) or LEAPP Case Data file ({leapp.casedata_extension}) into the specified path. "
                              "This argument is meant to be used alone, without any other arguments."))
    parser.add_argument('-p', '--artifact_paths', required=False, action="store_true",
                        help=("Generate a text file list of artifact paths. "
                              "This argument is meant to be used alone, without any other arguments."))
    parser.add_argument('--custom_output_folder', required=False, action="store", help="Custom name for the output folder")
    parser.add_argument('--html_row_limit', required=False, action="store", type=int,
                        default=artifact_report.HTML_TABLE_ROW_LIMIT,
                        help="Rows above which an artifact's table is left off its HTML page, which then points at "
                             "the LAVA database and the TSV export instead (default %(default)s). 0 writes every table.")
    parser.add_argument('--hash', required=False, action='store_true',
                        help="Hash each staged file (SHA-256) after it is staged and before any "
                             "artifact opens it, and record the times its archive or image records "
                             "for it (UTC; a zip member's DOS date and time and a FAT or exFAT "
                             "entry's times are kept as text with no zone, and exFAT's UTC offsets "
                             "as stored, not applied) and where they came from, into LAVA's "
                             "_file_path_list and "
                             "'_TSV Exports/_Staged files SHA-256.tsv'. A folder or single-file input "
                             "records no times. Off by default; links and folders are recorded by "
                             "kind without a digest.")
    parser.add_argument('--custom_artifacts_path', required=False, action="store", help="Additional path to load artifacts from (e.g., scripts/alternate_artifacts)")
    parser.add_argument('--itunes_password', required=False, action="store", help="Password used for encrypted iTunes backup")
    parser.add_argument('--keychain', required=False, action="store",
                        help=("Path to a keychain file captured from the device. Some apps keep "
                              "their database key in the keychain, which is collected separately "
                              "from the file system extraction."))
    parser.add_argument('--version', action='version', version=f'{leapp.name} {leapp.version}')

    # Check if no arguments were provided
    if len(sys.argv) == 1:
        parser.print_help(sys.stderr)
        sys.exit()

    args = parser.parse_args()
    # -i takes one path, or with -t raw the several images of a RAID set
    args.input_paths = [full_path(path) for path in args.input_path or []]
    args.input_path = args.input_paths[0] if args.input_paths else None
    if args.html_row_limit < 0:
        parser.error('--html_row_limit must be 0 or a positive number of rows')
    artifact_report.set_html_row_limit(args.html_row_limit)

    available_plugins = []
    loader_paths = [plugin_loader.PLUGINPATH]
    if args.custom_artifacts_path:
        loader_paths.append(pathlib.Path(args.custom_artifacts_path))
    loader = plugin_loader.PluginLoader(plugin_paths=loader_paths)
    for plugin in sorted(loader.plugins, key=lambda p: p.category):
        if (plugin.module_name == 'iTunesBackupInfo'
                or plugin.name == 'last_build'
                or plugin.name == CRASH_REPORT_VERSION
                or plugin.module_name == 'logarchive' and plugin.name != 'logarchive'):
            continue
        else:
            available_plugins.append(plugin)
    selected_plugins = available_plugins.copy()
    profile_filename = None
    casedata = {}

    extracttype = args.t

    try:
        validate_args(args)
    except argparse.ArgumentError as e:
        parser.error(str(e))

    if args.artifact_paths:
        print('Artifact path list generation started.')
        print('')
        path_list = set()
        for plugin in loader.plugins:
            if plugin.module_name == 'logarchive':
                continue
            if isinstance(plugin.search, tuple):
                for x in plugin.search:
                    path_list.add(x)
            elif isinstance(plugin.search, str):
                path_list.add(plugin.search)
            else:
                continue
        with open('path_list.txt', 'w', encoding='utf-8') as paths:
            for path in sorted(path_list):
                paths.write(f'{path}\n')
                print(path)
        print('')
        print('Artifact path list generation completed')
        return

    if args.create_profile_casedata:
        if os.path.isdir(args.create_profile_casedata):
            create_choice = ''
            print('-' * 55)
            print(f'Welcome to {leapp.name} Profile or Case Data file creation\n')
            instructions = 'You can type:\n'
            instructions += f"   - '1' to create an {leapp.name} Profile file ({leapp.profile_extension})\n"
            instructions += f"   - '2' to create a LEAPP Case Data file ({leapp.casedata_extension})\n"
            instructions += '   - \'q\' to quit\n'
            while not create_choice:
                print(instructions)
                create_choice = input('Please enter your choice: ').lower()
                print()
                if create_choice == '1':
                    create_profile(available_plugins, args.create_profile_casedata)
                    create_choice = ''
                elif create_choice == '2':
                    create_casedata(args.create_profile_casedata)
                    create_choice = ''
                elif create_choice == 'q':
                    return
                else:
                    print('Please enter a valid choice!!!\n')
                    create_choice = ''
        else:
            print(f'OUTPUT folder for storing {leapp.name} Profile file does not exist!\nRun the program again.')
            sys.exit(1)

    if args.load_case_data:
        case_data_filename = args.load_case_data
        case_data_load_error = None
        with open(case_data_filename, "rt", encoding="utf-8") as case_data_file:
            try:
                case_data = json.load(case_data_file)
            except (ValueError, TypeError):
                case_data_load_error = "File was not a valid case data file: invalid format"
                print(case_data_load_error)
                sys.exit(1)

        if not case_data_load_error:
            if isinstance(case_data, dict):
                if case_data.get("leapp") != "case_data":
                    case_data_load_error = "File was not a valid case data file"
                    print(case_data_load_error)
                    sys.exit(1)
                else:
                    print(f'Case Data loaded: {case_data_filename}')
                    casedata = case_data.get('case_data_values', {})
            else:
                case_data_load_error = "File was not a valid case data file: invalid format"
                print(case_data_load_error)
                sys.exit(1)

    if args.load_profile:
        profile_filename = args.load_profile
        profile_load_error = None
        with open(profile_filename, "rt", encoding="utf-8") as profile_file:
            try:
                profile = json.load(profile_file)
            except (ValueError, TypeError):
                profile_load_error = "File was not a valid case data file: invalid format"
                print(profile_load_error)
                sys.exit(1)

        if not profile_load_error:
            if isinstance(profile, dict):
                if profile.get("leapp") != leapp.name.lower() or profile.get("format_version") != 1:
                    profile_load_error = "File was not a valid profile file: incorrect LEAPP or version"
                    print(profile_load_error)
                    sys.exit(1)
                else:
                    profile_plugins = set(profile.get("plugins", []))
                    selected_plugins = [selected_plugin for selected_plugin in available_plugins
                                        if selected_plugin.name in profile_plugins]
                    unknown = profile_plugins_not_found(profile_plugins, available_plugins)
                    if unknown:
                        print(f"Warning: the profile names {len(unknown)} artifact(s) this version "
                              f"does not have, which will not run: {', '.join(unknown)}")
            else:
                profile_load_error = "File was not a valid profile file: invalid format"
                print(profile_load_error)
                sys.exit(1)

    input_path = args.input_path
    wrap_text = args.wrap_text
    output_path = os.path.abspath(args.output_path)
    time_offset = args.timezone
    custom_output_folder = args.custom_output_folder
    itunes_backup_password = args.itunes_password
    Context.set_keychain_path(args.keychain)

    # ios file system extractions contain paths > 260 char, which causes problems
    # This fixes the problem by prefixing \\?\ (\\?\UNC\ for a network share) on each windows path.
    if is_platform_windows():
        if extracttype == 'fs':
            input_path = long_path(input_path)
        output_path = long_path(output_path)

    # An encrypted image opens only with what locked it, and a BitLocker, APFS or LUKS
    # volume in an image with its own key: from a file, an environment variable or the options
    # naming key files, or asked for at a terminal, and checked before the run.
    # One image that holds a RAID member has the other members looked for beside it,
    # unless --no-find-members, and what was found and left out is printed first.
    image_password = None
    found_members = None
    if extracttype == 'raw':
        try:
            raw_input = cli_raw_input(args.input_paths, args.image_password_file,
                                      args.image_password_env, args.image_private_key,
                                      args.bitlocker_key, look_beside=not args.no_find_members)
        except ValueError as exc:
            print(exc)
            sys.exit(1)
        image_password = raw_input.keys
        input_path = raw_input.input_path
        # what was found beside the image given, and any image given twice
        found_members = raw_input

    # An encrypted iTunes backup is opened here, as the window opens it before its run: with
    # --itunes_password, or a password asked for at a terminal. Refused before anything is written.
    decryption_keys = None
    if extracttype == 'itunes':
        try:
            opened = cli_backup_keys(input_path, itunes_backup_password,
                                     at_terminal=sys.stdin is not None and sys.stdin.isatty())
        except ValueError as exc:
            print(exc)
            sys.exit(1)
        if opened:
            decryption_keys, itunes_backup_password = opened

    heic_check.start(heic_check.print_steps)

    out_params = OutputParameters(output_path, custom_output_folder)
    Context.set_output_params(out_params)

    initialize_lava(input_text(input_path, found_members),
                    out_params.output_folder_base, extracttype, profile_filename, casedata)

    # Record history if enabled
    if isinstance(input_path, list):
        history.record_input_set(input_path, getattr(found_members, 'found', found_members))
    else:
        history.record_input_path(input_path)
    history.record_output_path(output_path)

    crunch_successful = crunch_artifacts(selected_plugins, extracttype, input_path, out_params, wrap_text, loader, casedata, time_offset,
        profile_filename, itunes_backup_password, decryption_keys=decryption_keys, image_password=image_password,
        found_members=found_members, hash_files=args.hash)

    lava_finalize_output(out_params.output_folder_base)
    if crunch_successful:
        # _lava_data.lava exists only after finalize; recording earlier is a no-op.
        lava_project_path = os.path.join(out_params.output_folder_base, lava_json_name)
        history.record_recent_run(leapp.name.lower(), leapp.version, lava_project_path)
    else:
        sys.exit(1)

# Artifacts that read the iOS version from the input, in the order they run. last_build and
# the iTunes backup Info.plist are handled in crunch_artifacts.
VERSION_READERS = ('system_version_plist', 'Ph087UFEDdevcievaluesplist')

# The iOS version from the .ips diagnostic reports. crunch_artifacts adds it after the version readers,
# like last_build, and runs it only when none of them gave a version.
CRASH_REPORT_VERSION = 'ios_version_diagnostic_reports'


def add_crash_report_version(plugins, fallback):
    """Return the plugins with the diagnostic report version fallback placed after the version readers.

    last_build, when present, is first; the readers chosen follow it, then the fallback."""
    index = 0
    while index < len(plugins) and (plugins[index].name == 'last_build'
                                    or plugins[index].name in VERSION_READERS):
        index += 1
    return plugins[:index] + [fallback] + plugins[index:]


def chosen_count(plugins):
    """How many of the plugins were chosen to run, leaving out the two crunch_artifacts adds."""
    return sum(1 for plugin in plugins if plugin.name not in ('last_build', CRASH_REPORT_VERSION))


def version_readers_first(plugins):
    """Return the plugins with the version readers among them moved to the front.

    Artifacts that choose a query by iOS version then find it set. Nothing is added,
    and the rest keep their order."""
    readers = [plugin for name in VERSION_READERS for plugin in plugins if plugin.name == name]
    return readers + [plugin for plugin in plugins if plugin.name not in VERSION_READERS]


def staged_file_record(seeker, staged, file_info, hash_files):
    """(SHA-256 or None, kind) for one staged path, as _file_path_list records it.

    Only the kinds whose staged copy holds what the evidence holds under that name
    are hashed (HASHED_KINDS); a link or a folder is recorded by kind alone. A file a
    raw image read with zeros where its acquisition's data ran out is hashed and its
    kind says so, so the digest is not read as the evidence's."""
    base = getattr(file_info, 'kind', 'file')
    kind = base
    if staged in getattr(seeker, 'padded_files', {}):
        kind += "; read with zeros where the acquisition's data ran out"
    if not hash_files or base not in HASHED_KINDS:
        return None, kind
    if getattr(file_info, 'sha256', None) is None:
        digest = hashlib.sha256()
        try:
            with open(staged, 'rb') as handle:
                for chunk in iter(lambda: handle.read(1 << 20), b''):
                    digest.update(chunk)
        except OSError as ex:
            logfunc(f'Could not hash {file_info.source_path}: {ex}')
            return None, kind
        file_info.sha256 = digest.hexdigest()
    return file_info.sha256, kind


class FilesFoundLog:
    """Records what each search staged, for the artifact it was made for: in ProcessedFilesLog,
    in LAVA's file list and, when files are hashed, in the list of hashes.

    An artifact can also search for files itself while it runs. follow_artifact_searches()
    has those recorded as they are staged, before the artifact gets them to open. Only the
    ones that find something are: an artifact may look for many names and expect few."""

    def __init__(self, seeker, log, hashes, hash_files):
        self.seeker = seeker
        self.search = seeker.search
        self.log = log
        self.hashes = hashes
        self.hash_files = hash_files
        self.hash_counts = {}
        self.plugin = None              # the artifact running; None records no search
        self.pattern_id = 0
        self.recorded = {}              # id: FileInfo, kept so that no id is used twice
        self.listed = {}                # {pattern: paths listed} of the artifact running

    def follow_artifact_searches(self):
        self.seeker.search = self._artifact_search

    def artifact_starts(self, plugin):
        self.plugin = plugin
        self.listed = {}

    def artifacts_done(self):
        self.plugin = None

    def _artifact_search(self, filepattern, *args, **kwargs):
        found = self.search(filepattern, *args, **kwargs)
        if found and self.plugin is not None:
            # one path with return_on_first_hit, or else a list of them
            paths = [found] if isinstance(found, str) else found
            listed = self.listed.setdefault(filepattern, set())
            new = [path for path in paths if path not in listed]
            if new:
                listed.update(new)
                self.add(self.plugin, filepattern, new, "found by the artifact's own search for")
        return found

    def add(self, plugin, pattern, found, how='for regex'):
        """ Records one search of an artifact and the files it found, if any. """
        self.pattern_id += 1
        lava_insert_sqlite_artifact_search_pattern(
            self.pattern_id, plugin.module_name, plugin.name, pattern)
        if not found:
            self.log.write(f'<ul><li>No file found for regex <i>{esc(pattern)}</i></li></ul>')
            return
        self.log.write(f'<ul><li>{len(found)} {"files" if len(found) > 1 else "file"} {how} '
                       f'<i>{esc(pattern)}</i> located at:')
        for path in found:
            # Strip \\?\ only for log display; file_infos is keyed with the
            # original long-path form on Windows.
            display_path = short_path(path)
            self.log.write(f'<ul><li>{esc(Context.get_relative_path(display_path))}</li></ul>')
            file_info = self.seeker.file_infos.get(path)
            if file_info:
                self._add_file(path, file_info)
                lava_insert_sqlite_artifact_link_pattern_to_file(self.pattern_id, id(file_info))
        self.log.write('</li></ul>')

    def _add_file(self, path, file_info):
        if id(file_info) in self.recorded:
            return
        digest, kind = staged_file_record(self.seeker, path, file_info, self.hash_files)
        lava_insert_sqlite_file_path(id(file_info), file_info.source_path, digest, kind,
                                     staged_time_values(file_info) if self.hash_files else None)
        if self.hashes is not None:
            self.hashes.write(staged_files_tsv_line(file_info, kind, digest))
            self.hash_counts[digest is not None] = self.hash_counts.get(digest is not None, 0) + 1
        self.recorded[id(file_info)] = file_info


def run_logarchive_artifacts(loader, lava_db_path, category_folder, seeker, wrap_text, time_offset):
    """Run the artifacts that read the logarchive table, each recorded with its own status.

    logarchive_artifacts selects rows of that table into its own, and the others read only that one.
    One that raises is named in the log with its error, and the next one runs. When it is
    logarchive_artifacts, the others have nothing to read and are recorded as not run."""
    def run(name):
        artifact = loader[name]
        started = perf_counter()
        try:
            artifact.method([lava_db_path], category_folder, seeker, wrap_text, time_offset)
            lava_commit()
        except Exception as ex:  # pylint: disable=broad-exception-caught
            logfunc(f'Reading {name} artifact had errors!')
            logfunc(f'Error was {ex}')
            logfunc(f'Exception Traceback: {traceback.format_exc()}')
            logfunc(f'{name} [{artifact.module_name}] artifact failed after {perf_counter() - started:.1f}s')
            lava_add_module(artifact.module_name, "Error", 1, name)
            # rows written before the error must not keep the database locked for the next artifact
            lava_commit()
            return False
        lava_add_module(artifact.module_name, "Complete", 1, name)
        return True

    if not does_table_exist_in_db(lava_db_path, 'logarchive'):
        return
    selected = run('logarchive_artifacts')
    if selected and not does_table_exist_in_db(lava_db_path, 'logarchive_artifacts'):
        return
    others = [plugin for plugin in loader.plugins
              if plugin.module_name == 'logarchive' and plugin.name not in ('logarchive', 'logarchive_artifacts')]
    if selected:
        for plugin in others:
            run(plugin.name)
        return
    logfunc(f'{len(others)} artifacts read what logarchive_artifacts selects, so they were not run.')
    for plugin in others:
        lava_add_module(plugin.module_name, "Not run", 0, plugin.name)


@screen_log_session
def crunch_artifacts(
        plugins: typing.Sequence[plugin_loader.PluginSpec], extracttype, input_path, out_params, wrap_text,
        loader: plugin_loader.PluginLoader, casedata, time_offset, profile_filename, itunes_backup_password=None, decryption_keys=None,
        image_password=None,
        found_members=None, hash_files=False):
    # input_path is one path, or for -t raw the list of images read together; then
    # found_members says what was found beside the image given (a RawInput, a MemberSearch, or paths)
    start = process_time()
    start_wall = perf_counter()

    logfunc('Processing started. Please wait. This may take a few minutes...')

    logfunc('\n--------------------------------------------------------------------------------------')
    logfunc(f'{leapp.name} v{leapp.version}: {leapp.description}')
    logfunc(f'Objective: {leapp.objective}')
    logfunc('By: Alexis Brignoni | @AlexisBrignoni | abrignoni.com')
    logfunc('By: Yogesh Khatri   | @SwiftForensics | swiftforensics.com')
    logfunc('--------------------------------------------------------------------------------------')
    report_supplied_keychain()
    seeker = None
    password = itunes_backup_password
    try:
        if extracttype == 'fs':
            seeker = FileSeekerDir(input_path, out_params.data_folder)

        elif extracttype == 'file':
            seeker = FileSeekerFile(input_path, out_params.data_folder)

        elif extracttype in ('tar', 'gz'):
            seeker = FileSeekerTar(input_path, out_params.data_folder)

        elif extracttype == 'zip':
            seeker = FileSeekerZip(input_path, out_params.data_folder)

        elif extracttype == 'raw':
            seeker = FileSeekerRaw(input_path, out_params.data_folder, password=image_password,
                                   found=found_members)

        elif extracttype == 'itunes':
            itunes_backup_type = get_itunes_backup_type(input_path)
            if itunes_backup_type:
                supported, encrypted, message = check_itunes_backup_status(
                    input_path, itunes_backup_type)
                if not supported:
                    logfunc(message)
                    return False
                else:
                    if encrypted:
                        if decryption_keys and password:
                            # Opened before the run, by the window or main(): its log records it as here
                            log_backup_password(password)
                        elif password:
                            decryption_keys, _ = decrypt_itunes_backup(input_path, password)
                        if not decryption_keys:
                            if not password:
                                logfunc('The iTunes backup is encrypted and no password was given.')
                            return False
            else:
                logfunc('Input folder is not a valid iTunes backup!')
                return False
            seeker = FileSeekerItunes(input_path, out_params.data_folder,
                                    itunes_backup_type, decryption_keys)

        else:
            logfunc('Error on argument -o (input type)')
            return False
    except Exception:  # pylint: disable=broad-exception-caught
        logfunc('Had an exception in Seeker - see details below. Terminating Program!')
        temp_file = io.StringIO()
        traceback.print_exc(file=temp_file)
        logfunc(temp_file.getvalue())
        temp_file.close()
        return False

    try:
        # Now ready to run
        plugins[:] = version_readers_first(plugins)
        selected_count = len(plugins)
        # add last_build at the start except for iTunes backups
        if extracttype != 'itunes':
            plugins.insert(0, loader["last_build"])
        plugins[:] = add_crash_report_version(plugins, loader[CRASH_REPORT_VERSION])

        # excluding last_build, iTunesBackupInfo and the diagnostic report version fallback
        logfunc('--------------------------------------------------------------------------------------')
        logfunc('Run')
        logfunc(f'  Modules loaded: {len(loader) - 3:,}')
        if profile_filename:
            logfunc(f'  Profile: {profile_filename}')
        logfunc(f'  Artifacts to parse: {selected_count:,}')
        input_path = input_text(input_path, found_members)
        shown_input = short_path(input_path)
        logfunc(f'  Input: {shown_input}')
        hashes = None
        if hash_files:
            # opt in (--hash): each staged file is hashed once, after it is staged and
            # before any artifact opens it, so the digest is of the bytes staged
            logfunc("Staged files are hashed (SHA-256) as they are staged, and their recorded "
                    "times kept: in LAVA's _file_path_list and _TSV Exports/_Staged files SHA-256.tsv")
            tsv_folder = os.path.join(out_params.output_folder_base, '_TSV Exports')
            os.makedirs(tsv_folder, exist_ok=True)
            hashes = open(os.path.join(tsv_folder, '_Staged files SHA-256.tsv'), 'w',
                          encoding='utf8', errors=HALVES, newline='')
            hashes.write(STAGED_FILES_TSV_HEADER)
            lava_add_file_path_columns(STAGED_TIME_SQL_COLUMNS)
        logfunc('\n--------------------------------------------------------------------------------------')

        log = open(os.path.join(out_params.output_folder_base, '_HTML', '_Script_Logs', 'ProcessedFilesLog.html'), 'w+', encoding='utf8', errors=HALVES)
        log.write(f'Extraction/Path selected: {esc(shown_input)}<br><br>')
        log.write(f'Timezone selected: {esc(time_offset)}<br><br>')

        # Special processing for iTunesBackup Info.plist as it is a seperate entity, not part of the Manifest.db. Seeker won't find it
        if extracttype == 'itunes':
            info_plist_path = os.path.join(input_path, 'Info.plist')
            if os.path.exists(info_plist_path):
                # process_artifact([info_plist_path], 'iTunesBackupInfo', 'Device Info', seeker, out_params.output_folder_base)
                #plugin.method([info_plist_path], out_params.output_folder_base, seeker, wrap_text)
                report_folder = os.path.join(out_params.output_folder_base, '_HTML',
                                             sanitize_report_name(loader["itunes_backup_info"].category, 'category'))
                if not os.path.exists(report_folder):
                    try:
                        os.makedirs(report_folder)
                    except (FileExistsError, FileNotFoundError) as ex:
                        logfunc('Error creating report directory at path {}'.format(report_folder))
                        logfunc('Error was {}'.format(str(ex)))
                loader["itunes_backup_info"].method([info_plist_path], report_folder, seeker, wrap_text, time_offset)
                report_folder = os.path.join(out_params.output_folder_base, '_HTML',
                                             sanitize_report_name(loader["itunes_backup_installed_applications"].category, 'category'))
                if not os.path.exists(report_folder):
                    try:
                        os.makedirs(report_folder)
                    except (FileExistsError, FileNotFoundError) as ex:
                        logfunc('Error creating report directory at path {}'.format(report_folder))
                        logfunc('Error was {}'.format(str(ex)))
                loader["itunes_backup_installed_applications"].method([info_plist_path], report_folder, seeker, wrap_text, time_offset)
                #del search_list['last_build'] # removing last_build as this takes its place
                print([short_path(info_plist_path)])  # Future: remove special consideration for itunes? Merge into main search
            else:
                logfunc('Info.plist not found for iTunes Backup!')
                log.write('Info.plist not found for iTunes Backup!')

        # Search for the files per the arguments
        plugin_run_times = []
        stopped_note = ''
        lava_only = False
        files_log = FilesFoundLog(seeker, log, hashes, hash_files)
        files_log.follow_artifact_searches()
        # last_build and the diagnostic report version fallback are added to the artifacts chosen, which
        # alone are numbered; both are hidden from the window's list
        position = 0

        for plugin_number, plugin in enumerate(plugins, start=1):
            GuiWindow.SetProgressBar(plugin_number - 1, len(plugins))
            if GuiWindow.stop_requested:
                GuiWindow.stopped = True
                not_run = plugins[plugin_number - 1:]
                stopped_note = (f'Stopped by the user: {chosen_count(not_run)} of '
                                f'{selected_count} artifacts were not run.')
                logfunc(f'\n{stopped_note}')
                for left in not_run:
                    lava_add_module(left.module_name, "Not run", 0, left.name)
                break
            # Timed from here, before the file search, because the search runs after the
            # "artifact started" line is printed and is itself a place a run can sit.
            plugin_start = perf_counter()
            logfunc()
            if plugin.name == CRASH_REPORT_VERSION and iOS.get_version():
                logfunc()
                logfunc(f'[-] {plugin.name}: the iOS version was already read ({iOS.get_version()}), '
                        'so the diagnostic reports were not read for it')
                continue
            numbered = plugin.name not in ('last_build', CRASH_REPORT_VERSION)
            position += 1 if numbered else 0
            counter = f'[{position}/{selected_count}]' if numbered else '[-]'
            logfunc(f'{counter} {plugin.name} [{plugin.module_name}] artifact started at '
                    f'{strftime("%H:%M:%S", gmtime())} UTC')
            output_types = plugin.artifact_info.get('output_types', '')
            if isinstance(plugin.search, list) or isinstance(plugin.search, tuple):
                search_regexes = plugin.search
            elif plugin.search is None:
                search_regexes = plugin.search
            else:
                search_regexes = [plugin.search]
            files_found = []
            found_already = set()
            log.write(f'<b>For {esc(plugin.name)} artifact</b>')
            if search_regexes is None:
                log.write(f'<ul><li>No search regexes provided for {esc(plugin.name)} artifact.')
                log.write("<ul><li><i>'_lava_artifacts.db'</i> used as source file.</li></ul></li></ul>")
                files_found = [os.path.join(out_params.output_folder_base, '_lava_artifacts.db')]
            else:
                for artifact_search_regex in search_regexes:
                    found = files_log.search(artifact_search_regex)
                    files_log.add(plugin, artifact_search_regex, found)
                    if not found:
                        if plugin.name == 'logarchive' and extracttype != 'fs' and extracttype != 'file':
                            # beside the image given (the first of several read together)
                            src = os.path.join(os.path.dirname(getattr(seeker, 'image_path', input_path)),
                                               "logarchive.json")
                            dst = os.path.join(out_params.data_folder, "logarchive.json")
                            # The artifact declares several search patterns, so this branch is
                            # reached once per pattern that misses; only pick the export up once.
                            if os.path.exists(src) and dst not in files_found:
                                copy2(src, dst)
                                files_found.append(dst)
                    else:
                        # a file two of the artifact's patterns match is handed to it once
                        files_found.extend(path for path in found if path not in found_already)
                        found_already.update(found)
            if files_found:
                if not lava_only and 'lava_only' in output_types:
                    lava_only = True
                category_folder = os.path.join(out_params.output_folder_base, '_HTML',
                                               sanitize_report_name(plugin.category, 'category'))
                if not os.path.exists(category_folder):
                    try:
                        os.makedirs(category_folder)
                    except (FileExistsError, FileNotFoundError) as ex:
                        logfunc('Error creating {} report directory at path {}'.format(plugin.name, category_folder))
                        logfunc('Error was {}'.format(str(ex)))
                        lava_add_module(plugin.module_name, "Error", len(files_found), plugin.name)
                        continue  # cannot do work
                try:
                    files_log.artifact_starts(plugin)
                    plugin.method(files_found, category_folder, seeker, wrap_text, time_offset)
                    lava_commit()
                except Exception as ex:  # pylint: disable=broad-exception-caught
                    logfunc('Reading {} artifact had errors!'.format(plugin.name))
                    logfunc('Error was {}'.format(str(ex)))
                    logfunc('Exception Traceback: {}'.format(traceback.format_exc()))
                    plugin_elapsed = perf_counter() - plugin_start
                    plugin_run_times.append((plugin.name, plugin_elapsed))
                    logfunc('{} [{}] artifact failed after {:.1f}s'.format(
                        plugin.name, plugin.module_name, plugin_elapsed))
                    lava_add_module(plugin.module_name, "Error", len(files_found), plugin.name)
                    lava_commit()
                    continue  # nope
                lava_add_module(plugin.module_name, "Complete", len(files_found), plugin.name)
                if plugin.name == 'logarchive':
                    run_logarchive_artifacts(
                        loader, os.path.join(out_params.output_folder_base, '_lava_artifacts.db'),
                        category_folder, seeker, wrap_text, time_offset)
            else:
                lava_add_module(plugin.module_name, "No files found", 0, plugin.name)
                logfunc("No file found")
            plugin_elapsed = perf_counter() - plugin_start
            plugin_run_times.append((plugin.name, plugin_elapsed))
            logfunc('{} [{}] artifact completed in {:.1f}s'.format(
                plugin.name, plugin.module_name, plugin_elapsed))
            log.flush()
        if not GuiWindow.stopped:
            GuiWindow.SetProgressBar(len(plugins), len(plugins))
        files_log.artifacts_done()
        log.close()
        if hashes is not None:
            hashes.close()
            logfunc(f'Staged files hashed: {files_log.hash_counts.get(True, 0):,}; recorded without a '
                    f'digest (folders, links): {files_log.hash_counts.get(False, 0):,}')

        write_device_info()
        if lava_only:
            write_lava_only_log()
        logfunc('')
        logfunc('Processes stopped.' if GuiWindow.stopped else 'Processes completed.')
        end = process_time()
        end_wall = perf_counter()
        run_time_secs =  end - start
        run_time_HMS = strftime('%H:%M:%S', gmtime(run_time_secs))
        logfunc("Processing time (CPU) = {}".format(run_time_HMS))
        run_time_secs =  end_wall - start_wall
        run_time_HMS = strftime('%H:%M:%S', gmtime(run_time_secs))
        logfunc("Run time (wall clock) = {}".format(run_time_HMS))
        GuiWindow.run_time = run_time_HMS
        GuiWindow.losses = seeker.losses

        # Filtered on the rounded value so the list holds exactly what the per-artifact
        # lines showed as 1.0s or more, with no artifact visible above the cut but missing here.
        slowest = sorted((entry for entry in plugin_run_times if round(entry[1], 1) >= 1.0),
                         key=lambda item: item[1], reverse=True)[:SLOWEST_ARTIFACTS_TO_REPORT]
        if slowest:
            logfunc('')
            logfunc('Slowest artifacts:')
            for artifact_name, elapsed in slowest:
                logfunc('  {:>8.1f}s  {}'.format(elapsed, artifact_name))

        logfunc('')
        logfunc('Report generation started.')
        # The output folder keeps the \\?\ prefix to the end of the run: on Windows its files can
        # pass 260 characters, which only the prefix opens. What is shown goes without it.
        report.generate_report(out_params.output_folder_base, run_time_secs, run_time_HMS, extracttype, shown_input, casedata, profile_filename, icons, lava_only, stopped_note, seeker.losses)
        logfunc('Report generation Completed.')

        logfunc('')
        report_location = short_path(out_params.output_folder_base)
        logfunc(f'Report location: {report_location}')
        for loss in seeker.losses:
            logfunc(f'{loss} The lines above name them.')
        if GuiWindow.heic_in_part:
            logfunc(f'HEIC photos shown only in part: {GuiWindow.heic_in_part:,}. '
                    'The missing parts are striped.')
        if GuiWindow.heic_not_converted:
            logfunc('HEIC photos that could not be converted: '
                    f'{GuiWindow.heic_not_converted:,}. The report links the originals.')

        return True
    finally:
        # A raw image seeker holds the image open and the other seekers hold an
        # archive handle; cleanup() releases whatever the seeker holds. Nothing
        # else does, so run it on every exit path, not just the success return.
        seeker.cleanup()

if __name__ == '__main__':
    main()
