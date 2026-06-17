import argparse, json
from pathlib import Path
from copy import deepcopy

SCRIPT_DIR = Path(__file__).resolve().parent
SETTINGS_PATH = SCRIPT_DIR / "settings.json"
VERSION = "1.0.0"

default_settings_data = {
    "chunk_size" : 8 # in MB
}

settings_data = {}

extension = "sf_part"

if SETTINGS_PATH.is_file():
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

parser = argparse.ArgumentParser(
    prog="FileSplit",
    description="Splits files so you can sneak them past file size limits on some certain chatting apps (YKYK)"
    )

parser.add_argument("input", type=str, help="filename of the file you wish to split.")
parser.add_argument("-v", "--version", action="version", version=VERSION)
parser.add_argument("--chunk", type=int, default=settings_data["chunk_size"], help=f"temporary changes the chunk size (in MB) the app splits a file with. (default: {settings_data['chunk_size']})")
parser.add_argument("-c", "--concatenate", action="store_true", help="enables concatenate mode.")

args = parser.parse_args()

input_value = args.input
settings_data["chunk_size"] = args.chunk
concat_flag = args.concatenate

print(input_value, settings_data["chunk_size"])

def split_files(input_filename: Path):
    chunk_size_in_bytes = settings_data["chunk_size"] * 1024 * 1024

    part_number = 1

    with open(input_filename, "rb") as f:
        while True:
            data = f.read(chunk_size_in_bytes)
            
            if not data:
                break
            
            output_filename = Path(f"{input_filename}.{extension}_{part_number}")

            with open(output_filename, "wb") as of:
                of.write(data)
                print(f"Created: {output_filename} ({len(data)} bytes)")
                print(output_filename)

            part_number += 1

        print(f"\nSplit complete. Created {part_number - 1} parts.")

if concat_flag:
    pass

else:
    split_files(input_value)