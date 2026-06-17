import argparse, os, json
from copy import deepcopy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SETTINGS_PATH = os.path.join(SCRIPT_DIR, "settings.json")

default_settings_data = {
    "chunk_size" : 8
}

settings_data = {}

extension = "sf_part_"

if os.path.isfile(SETTINGS_PATH):
    with open(SETTINGS_PATH) as f:
        settings_data = json.load(f)

    update_settings_flag = False

    for setting in default_settings_data:
        if setting not in settings_data:
            settings_data[setting] = default_settings_data[setting]
            update_settings_flag = True

    if update_settings_flag:
        with open(SETTINGS_PATH, "w") as f:
            json.dump(settings_data, f, indent=4, sort_keys=True)

else:
    with open(SETTINGS_PATH, "w") as f:
        json.dump(default_settings_data, f, indent=4, sort_keys=True)

    settings_data = deepcopy(default_settings_data)

def split_files(input_file, chunk_size):
    pass