__artifacts_v2__ = {
    "deviceActivator": {
        "name": "iOS Device Activator Data",
        "description": ("Properties from the ActivationInfoXML part of a request logged by mobileactivationd "
                 "(ucrt_oob_request.txt), including device, baseband and SIM identifiers"),
        "author": "@abrignoni, Claude",
        "creation_date": "2024-10-29",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Information",
        "notes": ("One row per property. Values are the text stored in the decoded ActivationInfoXML, with "
                 "leading and trailing spaces and line breaks removed. Binary properties are the stored "
                 "Base64 text, not decoded: on hickman_ios14 these are BasebandSerialNumber, SIMGID1 and "
                 "UIKCertification. Properties stored as true or false are shown as True or False. The "
                 "request lines, the RKCertification and RKSignature values and the section each property "
                 "belongs to are not reported. The values are those in the request when it was logged and "
                 "may not be current. The artifact reports no time for the request. Of the 26 corpus "
                 "images in the sample data, iOS 12.4 to 26.5.2, only hickman_ios14 (iOS 14.3) has this "
                 "file."),
        "paths": ('*/mobile/Library/Logs/mobileactivationd/ucrt_oob_request.txt',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "circle-check",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | no matching file",
            "hickman_ios13": "iOS 13.3.1 | no matching file",
            "hickman_ios14": "iOS 14.3 | 39 rows",
            "jess_ios15": "iOS 15.0.2 | no matching file",
            "hickman_ios15": "iOS 15.3.1 | no matching file",
            "magnet_ios16": "iOS 16.1.1 | no matching file",
            "belkactf6_tar": "iOS 16.3 | no matching file",
            "abe_ios16": "iOS 16.5 | no matching file",
            "felix23_ios16": "iOS 16.5 | no matching file",
            "hexordia_ios1651": "iOS 16.5.1 | no matching file",
            "fsfull002_ios17": "iOS 17.1 | no matching file",
            "adams_iphone12mini": "iOS 17.1.1 | no matching file",
            "hc_ios17_2": "iOS 17.2.1 | no matching file",
            "iphone11_ios17": "iOS 17.3 | no matching file",
            "cookbook_ios1751": "iOS 17.5.1 | no matching file",
            "otto_ios17": "iOS 17.5.1 | no matching file",
            "felix_ios17": "iOS 17.6.1 | no matching file",
            "iphone14plus_ios18": "iOS 18.0 | no matching file",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | no matching file",
            "dexter_ios18": "iOS 18.3.2 | no matching file",
            "iphone12_ios18": "iOS 18.7 | no matching file",
            "hc_ios18_7": "iOS 18.7.8 | no matching file",
            "falken_ios26": "iOS 26.2.1 | no matching file",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | no matching file",
            "hc_ios26": "iOS 26.5.2 | no matching file",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | no matching file",
        }
    }
}

import re
import base64
import os
import xml.etree.ElementTree as ET
from scripts.ilapfuncs import device_info, artifact_processor

@artifact_processor
def deviceActivator(context):
    data_list = []
    files_found = context.get_files_found()
    file_found = str(files_found[0])
    report_folder = context.get_report_folder()
    alllines = ''
    
    with open(file_found, 'r', encoding='utf-8') as f_in:
        for line in f_in:
            line = line.strip()
            alllines = alllines + line

    found = re.findall('<key>ActivationInfoXML</key><data>(.*)</data><key>RKCertification</key><data>', alllines)
    base64_message= found[0]

    data = base64.b64decode(base64_message)
    
    outpath = os.path.join(report_folder, "results.xml")
    with open(outpath, 'wb') as f_out:
        f_out.write(data)
    
    xmlfile = outpath
    tree = ET.parse(xmlfile)
    root = tree.getroot()

    for elem in root:
        for elemx in elem:
            for elemz in elemx:
                if elemz.tag in ('true', 'false'):
                    data_list.append(elemz.tag.capitalize())
                else:
                    data_list.append((elemz.text or '').strip())

    it = iter(data_list)     
    results = list(zip(it, it))
    
    for x in results:
        if x[0] == 'EthernetMacAddress':
            device_info("Network", "Ethernet MAC Address", x[1], file_found)
        if x[0] == 'BluetoothAddress':
            device_info("Network", "Bluetooth Address", x[1], file_found)
        if x[0] == 'WifiAddress':
            device_info("Network", "WiFi Address", x[1], file_found)
        if x[0] == 'ModelNumber':
            device_info("Device Information", "Model Number", x[1], file_found)
    
    data_headers = ('Property', 'Property Value')
    return data_headers, results, file_found
