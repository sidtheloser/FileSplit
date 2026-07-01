import argparse, json
from pathlib import Path
from copy import deepcopy
import sys

# TODO: add gui

DATA_DIR = Path.home() / "AppData/Roaming/filesplit-windows/"

if not DATA_DIR.exists():
    DATA_DIR.mkdir()

SETTINGS_PATH = DATA_DIR / "settings.json"
VERSION = "1.0.1"

default_settings_data = {
    "chunk_size" : 8, # in MB
    "file_extension" : "sf_part" 
}

settings_data = {}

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

help_examples =\
f"""
Example 1: Splitting

There is a file named: "hello.pdf" in the current directory your terminal is in (CWD). 
You can run the command: `filesplit hello.pdf` to split the file into 8 MB chunks with the file extension `<chunk-number>_{settings_data['file_extension']}`
That would generate files like: `hello.pdf.1_{settings_data['file_extension']}`, `hello.pdf.2_{settings_data['file_extension']}`, `hello.pdf.3_{settings_data['file_extension']}`, etc.

---
Example 2: Custom Temporary Splitting Chunk Size

There is a file named: "hello.pdf" in the current directory your terminal is in (CWD). 
You can run the command: `filesplit --chunk 10 hello.pdf` to split the file into 10 MB chunks with the file extension `<chunk-number>_{settings_data['file_extension']}`
That would generate files like: `hello.pdf.1_{settings_data['file_extension']}`, `hello.pdf.2_{settings_data['file_extension']}`, `hello.pdf.3_{settings_data['file_extension']}`, etc.

---
Example 3: Concatenation

There is a couple of files with the name `hello.pdf.<chunk-number>_{settings_data['file_extension']}` in the current directory your terminal is in (CWD).
You can run the command:  `filesplit -c help.pdf` to concatenate the chunk files with the file extension `<chunk-number>_{settings_data['file_extension']}` to one file called `hello.pdf`.

### THE END ###
""".split("---")

class PrintExamples(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        for i in help_examples:
            print(i)
            input("Press enter to read another example (or Ctrl + C to quit)...")
        print("Thats all!")
        sys.exit()
    

parser = argparse.ArgumentParser(
    prog="FileSplit",
    description="Splits files so you can sneak them past file size limits on some certain chatting apps (YKYK)",
    epilog=f"You can change the command settings at: {SETTINGS_PATH}"
    )

parser.add_argument("input", type=str, nargs="?", help="filename of the file(s) you wish to split or concatenate")
parser.add_argument("-v", "--version", action="version", version=VERSION)
parser.add_argument("--examples", action=PrintExamples, nargs=0, help="shows examples regarding how to use this command")
parser.add_argument("--chunk", type=int, default=settings_data["chunk_size"], help=f"temporary changes the chunk size (in MB) the app splits a file with (default: {settings_data['chunk_size']})")
parser.add_argument("-c", "--concatenate", action="store_true", help="enables concatenate mode")

args = parser.parse_args()

if args.input is not None:
    input_value = Path(args.input)
else:
    print("Lol") # TODO: add gui flags and get gui implemented
    quit()
settings_data["chunk_size"] = args.chunk
concat_flag = args.concatenate

def split_files(input_filename: Path):
    chunk_size_in_bytes = settings_data["chunk_size"] * 1024 * 1024

    part_number = 1

    with open(input_filename, "rb") as f:
        while True:
            data = f.read(chunk_size_in_bytes)
            
            if not data:
                break
            
            output_filename = Path(f"{input_filename}.{part_number}_{settings_data['file_extension']}")

            with open(output_filename, "wb") as of:
                of.write(data)
                print(f"Created: {output_filename} ({len(data)} bytes)")
                print(output_filename)

            part_number += 1

        print(f"\nSplit complete. Created {part_number - 1} parts. Saved to `{input_filename.resolve().parent}`")

def concatenate_files(input_filename: Path):
    part_number = 1

    test = Path(str(input_value) + f".{part_number}_{settings_data['file_extension']}")

    if not test.exists():
        print(f"File not found '{test}'! Please use the initial file name of the chunks without '.<chunk-number>_{settings_data['file_extension']}'")
        sys.exit()

    open(input_filename, "wb").close() # makes the file empty

    with open(input_filename, "ab") as combined_file:
        while True:
            chunked_filename = Path(str(input_value) + f".{part_number}_{settings_data['file_extension']}")

            if not chunked_filename.exists():
                print(f"\nAll parts ({part_number-1} parts) combined to '{input_filename.resolve()}'")
                break

            with open(chunked_filename, "rb") as chunked_file:
                combined_file.write(chunked_file.read())
                print(f"Added: {chunked_filename} to {input_filename}")

            part_number += 1

if concat_flag:
    concatenate_files(input_value)

else:
    split_files(input_value)