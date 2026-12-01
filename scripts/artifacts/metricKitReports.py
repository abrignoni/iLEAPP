__artifacts_v2__ = {
    "metricKitAppDailyMetrics": {
        "name": "MetricKit - App Daily Metrics",
        "description": "Per-app MetricKit daily metric reports: the reporting period, app and OS versions, foreground "
                       "and background time, location activity, network transfers, launch and resume histogram "
                       "sample counts, and exit counts by reason",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": (
            "Read from MetricKit report files. On the iOS 16 to 26 corpora in sample_data they sit in a system container "
            "under Library/Caches/MetricKit/Reports/<folder>/; that container's metadata plist names com.apple.metrickitd "
            "on the 8 images where it was read (abe_ios16, dexter_ios18, felix_ios17, hill_iphone15pro_ios26, "
            "iphone11_ios17, iphone12_ios18, otto_ios17, wilkerson_iphone16_ios26). On hickman_ios13, hickman_ios14 and "
            "jess_ios15 they sit directly under Library/Caches/MetricKit/Reports/ in the app's own data container. Bundle "
            "ID is the folder name, which has the form of a bundle identifier, or for the second layout the "
            "MCMMetadataIdentifier in that container's .com.apple.mobile_container_manager.metadata.plist; the report's "
            "own bundleIdentifier was empty or absent on every report. Each file is an NSKeyedArchiver of an "
            "MXMetricPayload. Stored keys are matched by name to the properties in Apple's MetricKit documentation "
            "(developer.apple.com/documentation/metrickit, read 2026-12-01). The report time stored as timeStampEnd "
            "equalled the time in the file name, to the second, on every report of the corpora. App Version is the stored "
            "appVersion (Apple's latestApplicationVersion, the version on the device at the end of the reporting period) "
            "and App Build Version is metaData appBuildVersion. OS Version is the report's own and can differ from the "
            "image's: fsfull002_ios17 holds a report naming iPhone OS 16.3.1, the reports on wilkerson_iphone16_ios26 "
            "name three iOS versions, and those on hill_iphone15pro_ios26 carry build 23D771330a while that image's "
            "SystemVersion.plist names 23D8133. Measurements are stored with a unit and converted here to seconds and "
            "bytes with the unit's stored converter. One row per report holding applicationTimeMetrics. Apple calls the "
            "payload a daily metrics report; Period Start and Period End are timeStampBegin and timeStampEnd, the start "
            "and end of the reporting period. On the corpora in sample_data, periods were 24 hours, and 23 hours 59 "
            "minutes on hickman_ios13 and hickman_ios14. The four time columns are Apple's cumulativeForegroundTime, "
            "cumulativeBackgroundTime, cumulativeBackgroundAudioTime and cumulativeBackgroundLocationTime: the total time "
            "the app was in the foreground, active in the background, in the background playing audio, and in the "
            "background using location services. Location Activity lists each nonzero locationActivityMetrics time by "
            "accuracy. The four transfer columns are networkTransferMetrics, stored in kB on every report. Launches "
            "Measured and Resumes Measured are the summed bucket counts of the stored histogrammedTimeToFirstDrawKey and "
            "histogrammedResumeTime histograms, which Apple describes as histograms of the time taken to launch the app "
            "and to resume it from the background; each figure is the number of samples in that histogram. Prewarmed "
            "launches are in a separate optimized histogram, which is not reported, so 0 does not show the app was not "
            "launched; one report on the corpora had samples only there. Both are blank when the report held no launch "
            "metrics. Foreground Exits and Background Exits list each nonzero exit count from applicationExitMetrics by "
            "reason; they are blank when every count was 0 or none was stored. Three stored exit counts are not on "
            "Apple's pages and are labelled from their key names: the foreground CPU limit count and the background URL "
            "session and background fetch timeout counts; all three were 0 on every report. Low Power Mode is metaData "
            "lowPowerModeEnabled; it is blank on every report naming iOS 16 or earlier, which lack the key. Reports "
            "holding only disk space metrics are in MetricKit - App Disk Usage. Also not reported: the CPU, GPU, memory, "
            "disk I/O, display, cellular condition, animation, responsiveness and signpost metrics, the optimized and "
            "extended launch histograms, and multipleAppVersions (False on every report). Not reported: metaData pid (-1 "
            "or absent on every report), bundleIdentifier, isTestFlightApp (False or absent), regionFormat and deviceType "
            "(one value per image), platformArchitecture, and the Diagnostics folder beside Reports (crash reports, 3 "
            "files across the corpora)."
        ),
        "paths": (
            '*/Library/Caches/MetricKit/Reports/*report_*',
            '*/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist',
        ),
        "output_types": "standard",
        "multiline_columns": ('Location Activity (Seconds by Accuracy)', 'Foreground Exits', 'Background Exits'),
        "artifact_icon": "activity",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 71 rows",
            "dexter_ios18": "iOS 18.3.2 | 47 rows",
            "felix_ios17": "iOS 17.6.1 | 4 rows",
            "fsfull002_ios17": "iOS 17.1 | 1 rows",
            "hc_ios18_7": "iOS 18.7.8 | 3 rows",
            "hc_ios26": "iOS 26.5.2 | 2 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 3 rows",
            "hickman_ios13": "iOS 13.3.1 | 7 rows",
            "hickman_ios14": "iOS 14.3 | 12 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 10 rows",
            "iphone11_ios17": "iOS 17.3 | 76 rows",
            "iphone12_ios18": "iOS 18.7 | 8 rows",
            "iphone14plus_ios18": "iOS 18.0 | 4 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 1 rows",
            "jess_ios15": "iOS 15.0.2 | 6 rows",
            "magnet_ios16": "iOS 16.1.1 | 16 rows",
            "otto_ios17": "iOS 17.5.1 | 56 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 45 rows",
        },
    },
    "metricKitAppDiskUsage": {
        "name": "MetricKit - App Disk Usage",
        "description": "Per-app MetricKit disk space reports: the report time, app and OS versions, the app's binary "
                       "and data file counts and sizes, its cache folder and clone sizes, and the device's used "
                       "storage",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": (
            "Read from MetricKit report files. On the iOS 16 to 26 corpora in sample_data they sit in a system container "
            "under Library/Caches/MetricKit/Reports/<folder>/; that container's metadata plist names com.apple.metrickitd "
            "on the 8 images where it was read (abe_ios16, dexter_ios18, felix_ios17, hill_iphone15pro_ios26, "
            "iphone11_ios17, iphone12_ios18, otto_ios17, wilkerson_iphone16_ios26). On hickman_ios13, hickman_ios14 and "
            "jess_ios15 they sit directly under Library/Caches/MetricKit/Reports/ in the app's own data container. Bundle "
            "ID is the folder name, which has the form of a bundle identifier, or for the second layout the "
            "MCMMetadataIdentifier in that container's .com.apple.mobile_container_manager.metadata.plist; the report's "
            "own bundleIdentifier was empty or absent on every report. Each file is an NSKeyedArchiver of an "
            "MXMetricPayload. Stored keys are matched by name to the properties in Apple's MetricKit documentation "
            "(developer.apple.com/documentation/metrickit, read 2026-12-01). The report time stored as timeStampEnd "
            "equalled the time in the file name, to the second, on every report of the corpora. App Version is the stored "
            "appVersion (Apple's latestApplicationVersion, the version on the device at the end of the reporting period) "
            "and App Build Version is metaData appBuildVersion. OS Version is the report's own and can differ from the "
            "image's: fsfull002_ios17 holds a report naming iPhone OS 16.3.1, the reports on wilkerson_iphone16_ios26 "
            "name three iOS versions, and those on hill_iphone15pro_ios26 carry build 23D771330a while that image's "
            "SystemVersion.plist names 23D8133. Measurements are stored with a unit and converted here to seconds and "
            "bytes with the unit's stored converter. One row per report holding diskSpaceUsageMetrics. Apple's "
            "MXDiskSpaceUsageMetric page says MetricKit reports it on iOS 26 or later, and on the corpora these reports "
            "appear only on hc_ios26, hill_iphone15pro_ios26 and wilkerson_iphone16_ios26. Report Time is timeStampEnd, "
            "cut to the whole second; timeStampBegin equalled it or fell one microsecond earlier on every report. The "
            "columns are Apple's totalBinaryFileCount, totalBinaryFileSize, totalDataFileCount, totalDataFileSize, "
            "totalCacheFolderSize, totalCloneSize and totalDiskSpaceUsedSize: the app's binary and data file counts and "
            "sizes, its cache folder size, the size of clone files attributed to it, and the device's used storage. Sizes "
            "were stored in bytes on every report. Also not reported: totalDiskSpaceCapacity (one value per image). Not "
            "reported: metaData pid (-1 or absent on every report), bundleIdentifier, isTestFlightApp (False or absent), "
            "regionFormat and deviceType (one value per image), platformArchitecture, and the Diagnostics folder beside "
            "Reports (crash reports, 3 files across the corpora)."
        ),
        "paths": (
            '*/Library/Caches/MetricKit/Reports/*report_*',
            '*/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist',
        ),
        "output_types": "standard",
        "artifact_icon": "hard-drive",
        "sample_data": {
            "hc_ios26": "iOS 26.5.2 | 17 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 52 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 425 rows",
            "abe_ios16": "iOS 16.5 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
        },
    },
}

from scripts.ilapfuncs import artifact_processor, convert_plist_date_to_utc, get_plist_file_content, logfunc

LOCATION_KEYS = (
    ('cumulativeBestAccuracyForNavigationTime', 'Best for navigation'),
    ('cumulativeBestAccuracyTime', 'Best'),
    ('cumulativeNearestTenMetersAccuracyTime', '10 m'),
    ('cumulativeHundredMetersAccuracyTime', '100 m'),
    ('cumulativeKilometerAccuracyTime', '1 km'),
    ('cumulativeThreeKilometersAccuracyTime', '3 km'),
)

EXIT_KEYS = (
    ('cumulativeNormalAppExitCount', 'Normal'),
    ('cumulativeAbnormalExitCount', 'Abnormal'),
    ('cumulativeAppWatchdogExitCount', 'Watchdog'),
    ('cumulativeCPUResourceLimitExitCount', 'CPU limit'),
    ('cumulativeMemoryResourceLimitExitCount', 'Memory limit'),
    ('cumulativeMemoryPressureExitCount', 'Memory pressure'),
    ('cumulativeSuspendedWithLockedFileExitCount', 'Suspended with locked file'),
    ('cumulativeBadAccessExitCount', 'Bad access'),
    ('cumulativeIllegalInstructionExitCount', 'Illegal instruction'),
    ('cumulativeBackgroundTaskAssertionTimeoutExitCount', 'Background task timeout'),
    ('cumulativeBackgroundURLSessionCompletionTimeoutExitCount', 'Background URL session timeout'),
    ('cumulativeBackgroundFetchCompletionTimeoutExitCount', 'Background fetch timeout'),
)


def _norm(path):
    return str(path).replace('\\', '/')


CONTAINER_METADATA = '.com.apple.mobile_container_manager.metadata.plist'
REPORTS_DIR = '/Library/Caches/MetricKit/Reports/'


def _container_ids(files_found):
    ids = {}
    for path in files_found:
        norm = _norm(path)
        if norm.endswith('/' + CONTAINER_METADATA):
            meta = get_plist_file_content(path)
            ident = meta.get('MCMMetadataIdentifier') if isinstance(meta, dict) else None
            if ident:
                ids[norm[:-len(CONTAINER_METADATA) - 1]] = ident
    return ids


def _bundle_id(path, container_ids):
    """The app a report belongs to: its folder under Reports, or the app container that holds it."""
    norm = _norm(path)
    root, _, rest = norm.partition(REPORTS_DIR)
    if '/' in rest:
        return rest.split('/', 1)[0]
    return container_ids.get(root, '')


def _measure(value):
    """A stored NSMeasurement as a number in its unit's base unit (seconds, bytes), or None."""
    if not isinstance(value, dict) or 'NS.value' not in value:
        return None
    unit = value.get('NS.unit')
    converter = unit.get('NS.converter') if isinstance(unit, dict) else None
    coefficient = converter.get('NS.coefficient', 1.0) if isinstance(converter, dict) else 1.0
    constant = converter.get('NS.constant', 0.0) if isinstance(converter, dict) else 0.0
    try:
        result = value['NS.value'] * coefficient + constant
    except TypeError:
        return None
    return int(result) if float(result).is_integer() else result


def _section(payload, key):
    section = payload.get(key)
    return section if isinstance(section, dict) else None


def _histogram_count(histogram):
    if not isinstance(histogram, dict):
        return None
    buckets = histogram.get('histogramValue')
    if not isinstance(buckets, list):
        return 0 if histogram.get('histogramNumBuckets') == 0 else None
    return sum(b.get('bucketCount', 0) or 0 for b in buckets if isinstance(b, dict))


def _labelled(section, keys, convert):
    if not section:
        return ''
    parts = []
    for key, label in keys:
        value = convert(section.get(key))
        if value:
            parts.append(f'{label}: {value}')
    return '\n'.join(parts)


def _count(value):
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def _read_reports(files_found):
    reports = []
    for path in sorted({f for f in files_found if REPORTS_DIR in _norm(f)
                        and _norm(f).rsplit('/', 1)[-1].startswith('report_')}):
        payload = get_plist_file_content(path)
        if not isinstance(payload, dict) or 'timeStampEnd' not in payload:
            logfunc(f'metricKitReports: not a MetricKit report: {path}')
            continue
        reports.append((path, payload))
    return reports


def _meta(payload):
    meta = payload.get('metaData')
    return meta if isinstance(meta, dict) else {}


def _utc(value):
    return convert_plist_date_to_utc(value) if hasattr(value, 'replace') else ''


@artifact_processor
def metricKitAppDailyMetrics(context):
    data_list = []
    sources = []
    files_found = context.get_files_found()
    container_ids = _container_ids(files_found)
    for path, payload in _read_reports(files_found):
        times = _section(payload, 'applicationTimeMetrics')
        if times is None:
            continue
        sources.append(path)
        meta = _meta(payload)
        network = _section(payload, 'networkTransferMetrics') or {}
        launch = _section(payload, 'applicationLaunchMetrics') or {}
        exits = _section(payload, 'applicationExitMetrics') or {}
        data_list.append((
            _utc(payload.get('timeStampBegin')), _utc(payload.get('timeStampEnd')),
            _bundle_id(path, container_ids),
            payload.get('appVersion', ''), meta.get('appBuildVersion', ''), meta.get('osVersion', ''),
            _measure(times.get('cumulativeForegroundTime')), _measure(times.get('cumulativeBackgroundTime')),
            _measure(times.get('cumulativeBackgroundAudioTime')),
            _measure(times.get('cumulativeBackgroundLocationTime')),
            _labelled(_section(payload, 'locationActivityMetrics'), LOCATION_KEYS, _measure),
            _measure(network.get('cumulativeCellularDownload')), _measure(network.get('cumulativeCellularUpload')),
            _measure(network.get('cumulativeWifiDownload')), _measure(network.get('cumulativeWifiUpload')),
            _histogram_count(launch.get('histogrammedTimeToFirstDrawKey')),
            _histogram_count(launch.get('histogrammedResumeTime')),
            _labelled(_section(exits, 'foregroundExitData'), EXIT_KEYS, _count),
            _labelled(_section(exits, 'backgroundExitData'), EXIT_KEYS, _count),
            meta.get('lowPowerModeEnabled')))

    data_headers = (
        ('Period Start', 'datetime'), ('Period End', 'datetime'), 'Bundle ID', 'App Version', 'App Build Version',
        'OS Version', ('Foreground Time (Seconds)', 'number'),
        ('Background Time (Seconds)', 'number'), ('Background Audio Time (Seconds)', 'number'),
        ('Background Location Time (Seconds)', 'number'), 'Location Activity (Seconds by Accuracy)',
        ('Cellular Download (Bytes)', 'number'), ('Cellular Upload (Bytes)', 'number'),
        ('Wi-Fi Download (Bytes)', 'number'), ('Wi-Fi Upload (Bytes)', 'number'),
        ('Launches Measured', 'number'), ('Resumes Measured', 'number'), 'Foreground Exits', 'Background Exits',
        'Low Power Mode')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def metricKitAppDiskUsage(context):
    data_list = []
    sources = []
    files_found = context.get_files_found()
    container_ids = _container_ids(files_found)
    for path, payload in _read_reports(files_found):
        disk = _section(payload, 'diskSpaceUsageMetrics')
        if disk is None:
            continue
        sources.append(path)
        meta = _meta(payload)
        data_list.append((
            _utc(payload.get('timeStampEnd')), _bundle_id(path, container_ids), payload.get('appVersion', ''),
            meta.get('appBuildVersion', ''), meta.get('osVersion', ''),
            _count(disk.get('totalBinaryFileCount')), _measure(disk.get('totalBinaryFileSize')),
            _count(disk.get('totalDataFileCount')), _measure(disk.get('totalDataFileSize')),
            _measure(disk.get('totalCacheFolderSize')), _measure(disk.get('totalCloneSize')),
            _measure(disk.get('totalDiskSpaceUsedSize'))))

    data_headers = (
        ('Report Time', 'datetime'), 'Bundle ID', 'App Version', 'App Build Version', 'OS Version',
        ('Binary File Count', 'number'), ('Binary Size (Bytes)', 'number'), ('Data File Count', 'number'),
        ('Data Size (Bytes)', 'number'), ('Cache Folder Size (Bytes)', 'number'), ('Clone Size (Bytes)', 'number'),
        ('Device Used Storage (Bytes)', 'number'))
    return data_headers, data_list, '\n'.join(sources)
