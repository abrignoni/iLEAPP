"""Context class"""

import json
import os
import re
from os.path import basename
from pathlib import Path, PurePosixPath

from leapp_functions.app.artifact_result import ArtifactResult
from leapp_functions.app.platform import sanitize_file_path


class Context:
    """
    Context class provides a static context for managing and accessing global
    state and configuration used during artifact processing in the LEAPPs
    framework. It stores information such as report folder, artifact details,
    files found, device IDs, and OS build mappings, and provides utility
    methods for retrieving and manipulating this data.
    """

    _output_params = None
    _report_folder = None
    _seeker = None
    _artifact_info = None
    _module_name = None
    _module_file_path = None
    _artifact_name = None
    _artifact_func_name = None
    _artifact_result = None
    _files_found = []
    _filename_lookup_map = {}
    _evidence_lookup_map = None
    _data_folder = None
    _output_folder_base = None
    _metadata = {}
    _installed_os_version = ""
    # Run-level, like the output parameters: set once from the CLI or GUI and
    # deliberately not reset by clear() between artifacts
    _keychain_path = None

    @staticmethod
    def set_output_params(output_params):
        """
        Sets the OutputParameters instance in the Context. This should only be
        called once at the start of a run.

        Args:
            output_params: The initialized OutputParameters object.
        """
        Context._output_params = output_params
        Context._data_folder = getattr(output_params, 'data_folder', None)
        Context._output_folder_base = getattr(
            output_params, 'output_folder_base', None)

    @staticmethod
    def set_data_folder(data_folder):
        """
        Sets the folder the seeker stages evidence into, without the rest of the
        output parameters.

        A normal run gets this from set_output_params. The test harness has no
        OutputParameters: it extracts a case zip into its own temporary directory
        and runs artifacts against that. Without this, _data_folder stays None and
        get_relative_path returns every path unchanged, so an artifact that leaks
        an absolute path and one that reports a relative path record identical
        output and no fixture can tell them apart.

        Args:
            data_folder (str): The folder evidence is staged into.
        """
        Context._data_folder = data_folder

    @staticmethod
    def set_report_folder(report_folder):
        """
        Sets the report folder path in the Context.

        Args:
            report_folder (str): The path to the folder where reports will be
            stored.
        """

        Context._report_folder = report_folder

    @staticmethod
    def set_seeker(seeker):
        """
        Sets the seeker object in the Context class.

        Args:
            seeker: The seeker object to be set as the current context seeker.
        """

        Context._seeker = seeker
        Context._evidence_lookup_map = None

    @staticmethod
    def set_artifact_info(artifact_info):
        """
        Sets the artifact information in the Context.

        Args:
            artifact_info: The artifact information to be stored.
        """

        Context._artifact_info = artifact_info

    @staticmethod
    def set_module_name(module_name):
        """
        Sets the module name in the Context class.

        Args:
            module_name (str): The name of the module to set.
        """

        Context._module_name = module_name

    @staticmethod
    def set_module_file_path(module_file_path):
        """
        Sets the file path for the current module in the Context.

        Args:
            module_file_path (str): The file path to be set for the module.
        """

        Context._module_file_path = module_file_path

    @staticmethod
    def set_artifact_name(artifact_name):
        """
        Sets the artifact name in the Context.

        Args:
            artifact_name (str): The name of the artifact to set.
        """

        Context._artifact_name = artifact_name

    @staticmethod
    def set_artifact_func_name(artifact_func_name):
        """
        Sets the function name for the current artifact in the Context.

        Args:
            artifact_func_name (str): The artifact processor function name.
        """

        Context._artifact_func_name = artifact_func_name

    @staticmethod
    def set_files_found(files_found):
        """
        Sets the list of files found in the current context.

        Args:
            files_found (list): A list of file paths that have been found
            using the paths regex of __artifact_v2__ and that are to be stored
            in the context.
        """

        Context._files_found = files_found
        Context._filename_lookup_map = {}
        Context._evidence_lookup_map = None

    @staticmethod
    def get_metadata(collection):
        """
        Lazily loads and caches metadata from a JSON file in the scripts/data/
        directory.

        Args:
            collection (str): The name of the collection (filename without .json).

        Returns:
            dict: The decoded JSON collection, or {} if the file does not exist.
        """
        if collection not in Context._metadata:
            metadata_path = Path(__file__).parent.absolute().joinpath(
                'data', f'{collection}.json')
            if metadata_path.exists():
                with open(metadata_path, 'rt', encoding='utf-8') as json_file:
                    Context._metadata[collection] = json.load(json_file)
            else:
                Context._metadata[collection] = {}
        return Context._metadata[collection]

    @staticmethod
    def lookup_metadata(collection, key, group=None):
        """
        Retrieves a value from a metadata collection.

        Args:
            collection (str): The name of the collection.
            key (str): The key to look up.
            group (str, optional): The group within the collection to search.

        Returns:
            str: The matching value, or '' if not found.
        """
        data = Context.get_metadata(collection)
        if not data:
            return ''

        if group:
            return data.get(group, {}).get(key, '')

        key = str(key)
        # Check if it's a flat collection
        if key in data and not isinstance(data[key], dict):
            return data[key]

        # Check if it's a grouped collection and search all groups
        matches = []
        for group_data in data.values():
            if isinstance(group_data, dict) and key in group_data:
                matches.append(group_data[key])

        if matches:
            return " or ".join(matches)

        return ''

    @staticmethod
    def set_installed_os_version(os_version):
        """
        Sets the OS version of the analyzed device only once.
        """
        if not Context._installed_os_version:
            Context._installed_os_version = os_version

    @staticmethod
    def set_keychain_path(keychain_path):
        """
        Records the path to a keychain file supplied by the examiner.

        iOS keychains are captured separately from the file system extraction,
        so apps that keep their database key in the keychain cannot find it in
        the extraction itself.
        """
        Context._keychain_path = keychain_path

    @staticmethod
    def get_keychain_path():
        """
        Returns the examiner-supplied keychain path, or None when none was given.

        Artifacts must treat None as "no keychain available" and degrade rather
        than fail, since supplying one is optional.
        """
        return Context._keychain_path

    @staticmethod
    def _build_lookup_map():
        """Builds and returns a dictionary mapping filenames to a list
        of full paths."""

        if not Context._files_found:
            raise ValueError(
                "Cannot build lookup map: _files_found is not set.")

        filename_lookup = {}
        for full_path in Context._files_found:
            filename = basename(full_path)
            if filename not in filename_lookup:
                filename_lookup[filename] = []
            filename_lookup[filename].append(full_path)
        return filename_lookup

    @staticmethod
    def get_output_params():
        """
        Retrieves the current OutputParameters instance from the Context.

        Raises:
            ValueError: If the output parameters are not set.

        Returns:
            OutputParameters: The OutputParameters instance.
        """
        if not Context._output_params:
            raise ValueError("Context not set. OutputParameters not available.")
        return Context._output_params

    @staticmethod
    def get_report_folder():
        """
        Retrieves the current report folder path from the Context.

        Raises:
            ValueError: If the report folder is not set, indicating that the
            function is called outside of an artifact context.

        Returns:
            str: The path to the report folder.
        """

        if not Context._report_folder:
            raise ValueError("Context not set. This function should be" +
                             " called from within an artifact.")
        return Context._report_folder

    @staticmethod
    def get_seeker():
        """
        Retrieve the current seeker object from the Context.

        Raises:
            ValueError: If the Context has not been set, indicating that this
            function should only be called from within an artifact.

        Returns:
            The seeker object associated with the current Context.
        """

        if not Context._seeker:
            raise ValueError("Context not set. This function should be" +
                             " called from within an artifact.")
        return Context._seeker

    @staticmethod
    def get_artifact_info():
        """
        Retrieve the current artifact information (__artifact_v2__) from the
        Context.

        Raises:
            ValueError: If the Context's artifact information is not set,
            indicating that this function was called outside of an artifact
            context.

        Returns:
            dict: The artifact information stored in the Context.
        """

        if not Context._artifact_info:
            raise ValueError("Context not set. This function should be" +
                             " called from within an artifact.")
        return Context._artifact_info

    @staticmethod
    def get_module_name():
        """
        Retrieves the current module name from the Context.

        Raises:
            ValueError: If the Context has not been set, indicating that this
            function should only be called from within an artifact.

        Returns:
            str: The name of the current module.
        """

        if not Context._module_name:
            raise ValueError("Context not set. This function should be" +
                             " called from within an artifact.")
        return Context._module_name

    @staticmethod
    def get_module_file_path():
        """
        Returns the file path of the current module set in the Context.

        Raises:
            ValueError: If the module file path is not set in the Context,
            indicating that this function was called outside of an artifact
            context.

        Returns:
            str: The file path of the current module.
        """

        if not Context._module_file_path:
            raise ValueError("Context not set. This function should be" +
                             " called from within an artifact.")
        return Context._module_file_path

    @staticmethod
    def get_artifact_name():
        """
        Retrieves the current artifact name from the Context.

        Raises:
            ValueError: If the artifact name has not been set in the Context,
            indicating that this function was called outside of an artifact
            context.

        Returns:
            str: The name of the current artifact.
        """

        if not Context._artifact_name:
            raise ValueError("Context not set. This function should be" +
                             " called from within an artifact.")
        return Context._artifact_name

    @staticmethod
    def get_artifact_func_name():
        """
        Retrieves the current artifact processor function name from the Context.

        Raises:
            ValueError: If the function name has not been set in the Context.

        Returns:
            str: The function name of the current artifact.
        """

        if not Context._artifact_func_name:
            raise ValueError("Context not set. This function should be" +
                             " called from within an artifact.")
        return Context._artifact_func_name

    @staticmethod
    def get_files_found():
        """
        Retrieves the list of files found in the current context.

        Raises:
            ValueError: If the context has not been set, indicating that this
            function should only be called from within an artifact.

        Returns:
            list: The list of files found in the current context.
        """

        if not Context._files_found:
            raise ValueError("Context not set. This function should be" +
                             " called from within an artifact.")
        return Context._files_found

    @staticmethod
    def get_filename_lookup_map():
        """
        Retrieves the filename lookup map, initializing it if necessary.

        Returns:
            dict: A mapping of filenames to their corresponding lookup values.
        """

        if not Context._filename_lookup_map:
            Context._filename_lookup_map = Context._build_lookup_map()
        return Context._filename_lookup_map

    @staticmethod
    def get_source_file_path(partial_path):
        """
        Finds the full source path for a given partial or relative path.
        This function uses a pre-computed lookup map for high-speed searching.
        It first finds candidate paths based on the filename and then verifies
        the match using the full partial path provided.

        A partial path that starts with a slash, such as '/private/var/...', is
        compared as a suffix of the staged path without its leading slashes.
        A single staged name can still hide another file with the same
        original name. Check the recorded paths on a miss or when the
        staged hit's original path does not match the requested suffix.
        Prefer a matching folder and filename (recorded, then staged)
        before falling back to a unique name in the same order.

        Args:
            partial_path (str): The partial or relative path of the file
                                 to find.

        Returns:
            str: The full path of the matching source file, or None
                  if not found.
        """
        lookup_map = Context.get_filename_lookup_map()

        # Defensive check to satisfy the linter.
        # This state should not be possible in practice.
        if lookup_map is None:
            return None

        # A module can supply Windows separators even on a POSIX host.
        # Leave the original spelling intact for literal archive names.
        request = os.fspath(partial_path).replace('\\', '/')
        candidates = lookup_map.get(basename(request), ())
        single = candidates[0] if len(candidates) == 1 else None
        staged = single or Context._match_staged_path(request, candidates)

        # Avoid indexing all the recorded names for an ordinary suffix hit.
        if staged is not None:
            info = Context._staged_file_info(staged)
            source = getattr(info, 'source_path', None)
            if source:
                path = os.fspath(source)
                suffix = os.fspath(partial_path).lstrip('/').removeprefix('*/')
                if path == suffix or path.endswith('/' + suffix):
                    return staged

        recorded, unique_name = Context._match_evidence_path(partial_path)
        if recorded is not None:
            return recorded
        # A lone staged file may match only by name. Check its folder before
        # choosing between it and a unique recorded name in another folder.
        if single is not None and unique_name is not None:
            staged = Context._match_staged_path(request, candidates)
        return staged or unique_name or single or Context._match_staged_folder(request)

    @staticmethod
    def _match_staged_folder(request):
        """A module can combine a staged directory with the original filename."""
        folder, _, name = request.lstrip('/').removeprefix('*/').rpartition('/')
        if not folder or name not in Context._evidence_lookup_map:
            return None
        staged_name = sanitize_file_path(name)
        if staged_name == name:
            return None

        # Only consider files recorded with this name. Sanitizing the whole
        # request could select an unrelated file in a different directory.
        suffix = folder + '/' + staged_name
        match = None
        for _, staged in Context._evidence_lookup_map[name]:
            path = staged.replace('\\', '/')
            if path == suffix or path.endswith('/' + suffix):
                if match is not None:
                    return None
                match = staged
        return match

    @staticmethod
    def _match_evidence_path(partial_path):
        """Return the matching recorded path and a name-only fallback."""
        if Context._evidence_lookup_map is None:
            # A collision can put the file in a different staged-name bucket.
            by_name = {}
            for staged in Context._files_found:
                info = Context._staged_file_info(staged)
                source = getattr(info, 'source_path', None)
                if source:
                    # In archive names a backslash can be part of the name.
                    path = os.fspath(source)
                    by_name.setdefault(path.rsplit('/', 1)[-1], []).append((path, staged))
            Context._evidence_lookup_map = by_name

        unique_name = None
        # Try the request as written before interpreting Windows separators.
        request = os.fspath(partial_path)
        for spelling in dict.fromkeys((request, request.replace('\\', '/'))):
            given = spelling.lstrip('/').removeprefix('*/')
            candidates = Context._evidence_lookup_map.get(given.rsplit('/', 1)[-1], ())
            if len(candidates) == 1 and unique_name is None:
                unique_name = candidates[0][1]
            # Only '*' is a wildcard. '?' and brackets are evidence characters.
            pattern = given.replace('[', '[[]').replace('?', '[?]')
            for source, staged in candidates:
                if PurePosixPath(source).match(pattern):
                    return staged, unique_name
        return None, unique_name

    @staticmethod
    def _match_staged_path(partial_path, candidate_paths):
        """Match the requested path without falling back to the name alone."""
        if not candidate_paths:
            return None
        # Check literal suffixes first. Otherwise a staged folder called
        # '[1]' can match a different folder called '1' through Path.match.
        norm = os.fspath(partial_path).replace('\\', '/').lstrip('/').removeprefix('*/')
        for candidate in candidate_paths:
            cand_norm = candidate.replace('\\', '/')
            if cand_norm == norm or cand_norm.endswith('/' + norm):
                return candidate
        # Keep glob support for callers that pass patterns.
        for candidate in candidate_paths:
            if Path(candidate).match(partial_path):
                return candidate
        return None

    @staticmethod
    def get_data_folder():
        """
        Returns the global extraction folder path.
        """
        return Context._data_folder

    @staticmethod
    def create_artifact_result(
        headers=None,
        source_path=None,
        estimated_row_count=None,
        async_write=False,
        queue_size=5000,
        batch_size=10000,
        rows=None,
    ):
        """
        Create an artifact result wrapper for modules with large row sets.

        Headers, source_path, and estimated_row_count are optional and can be
        set later by the module before returning the result.
        """
        artifact_info = Context._artifact_info or {}
        source_path_formatter = Context._normalize_source_path
        writer_metadata = {
            "category": artifact_info.get("category", ""),
            "module_name": Context._module_name or "",
            "artifact_name": Context._artifact_name or Context._module_name or "",
            "func_name": Context._artifact_func_name,
            "data_views": artifact_info.get("data_views"),
            "artifact_icon": artifact_info.get("artifact_icon"),
        }
        result = ArtifactResult(
            headers=headers,
            source_path=source_path,
            estimated_row_count=estimated_row_count,
            async_write=async_write,
            queue_size=queue_size,
            batch_size=batch_size,
            rows=rows,
            writer_metadata=writer_metadata,
            source_path_formatter=source_path_formatter,
        )
        # Kept so the core can discard a result whose module raised before returning it.
        Context._artifact_result = result
        return result

    @staticmethod
    def get_artifact_result():
        """Return the ArtifactResult the current artifact created, or None."""
        return Context._artifact_result

    @staticmethod
    def _normalize_source_path(source_path):
        """Return extraction-relative source path metadata for reports and LAVA."""
        return '\n'.join(
            Context.get_relative_path(p) for p in str(source_path).split('\n'))

    @staticmethod
    def get_relative_path(full_path):
        """
        Converts a full on-disk path into one that carries none of the
        examiner's own filesystem layout, and that names a staged file as the
        evidence names it.

        Two prefixes are stripped, in this order:

          1. the data folder, where the seeker stages evidence, so a staged
             file is reported by its path inside the extraction;
          2. the report folder, so a file the run itself writes is reported by
             its path inside the report.

        The second case exists for artifacts that declare no search paths. The
        main script hands those '<report folder>/_lava_artifacts.db' as their
        source file, because they read the rows a previous artifact wrote
        rather than any file in the extraction. That path is outside the data
        folder, so before this it was reported unchanged and the examiner's own
        report directory reached both the "located at" line and the LAVA
        manifest's source_path.

        The data folder is tried first because it sits inside the report
        folder: stripping the report folder first would leave every staged
        evidence path prefixed with 'data/'.

        Each prefix is matched as the run spells it, with its backslashes
        turned into '/', and without the Windows long-path prefix '\\\\?\\'. An
        artifact that rewrites a seeker path to forward slashes, or drops that
        prefix, before reporting it would otherwise, on Windows, publish the
        examiner's own folders, because those spellings never matched.

        The seeker stages a file whose evidence name holds a character Windows
        cannot write (':', '|', '?', a control character) under that name with
        the character replaced, and on every platform. For a staged file the
        seeker recorded, the evidence name is reported instead of the staged
        one, so an examiner can find the file in the extraction by the path the
        report gives. Only the replaced characters change. A path the artifact
        built from a staged one (its folder, a joined list) is not a staged file
        and keeps the staged spelling, and so does a copy staged under another
        name because its name differs only in case from one already staged, and
        a file whose evidence name holds a line break.

        Args:
            full_path (str): The full path to the file.

        Returns:
            str: The relative path, or the original path if neither prefix is
                 known or present.
        """
        if not full_path:
            return full_path

        relative = Context._strip_run_folders(full_path)
        evidence_name = Context._evidence_name(full_path, relative)
        return relative if evidence_name is None else evidence_name

    @staticmethod
    def _staged_file_info(full_path):
        """The FileInfo the seeker recorded for a staged path, in any spelling a run uses."""
        seeker = Context._seeker
        infos = getattr(seeker, 'file_infos', None) if seeker is not None else None
        if not isinstance(infos, dict) or not infos:
            return None
        windows = full_path.replace('/', '\\')
        bare = windows.removeprefix('\\\\?\\')
        for spelling in dict.fromkeys((full_path, windows, bare, '\\\\?\\' + bare)):
            info = infos.get(spelling)
            if info is not None:
                return info
        return None

    @staticmethod
    def _evidence_name(full_path, relative):
        """
        The evidence name of a staged file, spelled with relative's separators, when
        relative is that name with only the seeker's replacements made; otherwise None.
        """
        if not isinstance(full_path, str) or not isinstance(relative, str):
            return None
        info = Context._staged_file_info(full_path)
        source = getattr(info, 'source_path', None)
        if not isinstance(source, str):
            return None
        source = source.lstrip('/\\')
        if source == relative:
            return None
        # A report separates several source files with a line break, so a name
        # holding one would read as two files.
        if '\n' in source or '\r' in source:
            return None
        relative_parts = re.split(r'([\\/])', relative)
        source_parts = source.split('/')
        names = relative_parts[0::2]
        if len(names) != len(source_parts):
            return None
        for staged, evidence in zip(names, source_parts):
            if sanitize_file_path(evidence) != staged:
                return None
        relative_parts[0::2] = source_parts
        return ''.join(relative_parts)

    @staticmethod
    def _strip_run_folders(full_path):
        """full_path without the data folder or report folder in it, in any spelling a run uses."""
        for base in (Context._data_folder, Context._output_folder_base):
            if not base:
                continue
            # On Windows the base is spelled with backslashes and usually carries the
            # long-path prefix. An artifact that rewrote a seeker path to '/', or
            # dropped the prefix, hands back the same path spelled differently, so
            # every spelling is stripped, the prefixed ones first because the bare
            # ones are part of them.
            bare = base.removeprefix('\\\\?\\')
            spellings = [s for s in dict.fromkeys((base, base.replace('\\', '/'),
                                                   bare, bare.replace('\\', '/')))
                         if s in full_path]
            if spellings:
                # Strip the base path everywhere it appears, including inside path
                # strings concatenated with arbitrary separators (', ', '; ', ...)
                for spelling in spellings:
                    full_path = (full_path.replace(spelling + '/', '')
                                          .replace(spelling + '\\', '')
                                          .replace(spelling, ''))
                return full_path.lstrip('/\\')

        return full_path

    @staticmethod
    def get_apple_os_version(build, device_family=''):
        """
        Returns the Apple operating system version corresponding to a given
        build number and device family.

        Args:
            build (str): The build number to look up.
            device_family (str, optional): The device family (e.g., 'iPhone',
            'iPad', 'Mac', 'RealityDevice', 'Watch', 'AppleTV').
            Defaults to ''.

        Returns:
            str: The OS version string associated with the build and device
            family. If not found, returns an empty string.
        """
        group = None
        if 'iPhone' in device_family:
            group = 'iOS'
        elif 'iPad' in device_family:
            group = 'iPadOS'
        elif 'Mac' in device_family:
            group = 'macOS'
        elif 'RealityDevice' in device_family:
            group = 'visionOS'
        elif 'Watch' in device_family:
            group = 'watchOS'
        elif 'AppleTV' in device_family:
            group = 'tvOS'

        resolved = Context.lookup_metadata(
            'apple_build_id_to_os_version', build, group)

        if not resolved and group == 'iPadOS':
            resolved = Context.lookup_metadata(
                'apple_build_id_to_os_version', build, 'iOS')
            # Builds 17x and later found only in the iOS group are iPadOS 13+.
            try:
                build_major = int(re.match(r'^(\d+)', build).group(1))
                if build_major >= 17 and resolved.startswith('iOS '):
                    resolved = 'iPadOS' + resolved[len('iOS'):]
            except (TypeError, ValueError, AttributeError):
                pass

        return resolved or ''

    @staticmethod
    def get_installed_os_version():
        """
        Retrieves the OS version of the installed device.
        """

        return Context._installed_os_version

    @staticmethod
    def clear():
        """
        Resets all context-related class variables to None, effectively
        clearing any stored state or references, except for the metadata
        cache and output parameters which are retained for efficiency.
        """
        Context._report_folder = None
        Context._seeker = None
        Context._artifact_info = None
        Context._module_name = None
        Context._module_file_path = None
        Context._artifact_name = None
        Context._artifact_func_name = None
        Context._artifact_result = None
        Context._files_found = []
        Context._filename_lookup_map = {}
        Context._evidence_lookup_map = None
