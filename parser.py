import argparse
from pathlib import Path
import sys
import json

PROFILES_DIR = Path(__file__).resolve().parent / "profiles"

MISSING = "-"

def first_present(record, names):
    for name in names:
        if name in record:
            return record[name]
    return MISSING

def normalize(record, fields):
    result = {}
    for internal_name, candidates in fields.items():
        result[internal_name] = first_present(record, candidates)
    return result

ap = argparse.ArgumentParser(description="Parse JSONL logs")
ap.add_argument("folder", help="Folder containing the log file(s)")
ap.add_argument("profile", help="Profile name in the profiles/ folder. Example profile given in the folder.")
ap.add_argument("-l", "--logs", nargs="+", metavar="FILE",
                help ="Specific log file(s) in the folder. Leaving blank results in every log being parsed.")
args = ap.parse_args()

folder_path = Path(args.folder)
if args.logs:
    log_paths = []
    for name in args.logs:
        log_paths.append(folder_path / name)
else:
    log_paths = sorted(folder_path.rglob("*.jsonl")) # look recursiverly for .jsonl files

profile_name = args.profile
if not profile_name.endswith(".json"):
    profile_name += ".json"
profile_path = PROFILES_DIR / profile_name

if not folder_path.is_dir():
    print(f"Folder not found: {args.folder}. Exiting.")
    sys.exit(1) # Gracefully exit the script when an invalid folder path is given
    
if not log_paths:
    print(f"No .jsonl files found in {folder_path}. Exiting.")
    sys.exit(1)

for log_path in log_paths:
    if not log_path.is_file():
        print(f"Log file not found: {log_path}. Exiting.")
        sys.exit(1)

if not profile_path.is_file():
    print(f"Profile not found: {profile_name} (looked in {PROFILES_DIR}). Exiting.")
    sys.exit(1) # Gracefully exit the script when an invalid profile is given.

# Load profile
try:
    with open(profile_path, "r", encoding="utf-8") as pf:
        profile = json.load(pf)
except json.JSONDecodeError as err:
    print(f"Profile is not valid JSON: {err}. Exiting.")
    sys.exit(1) # Gracefully exit the script on an invalid JSON

if "fields" not in profile:
    print(f"Profile {profile_name} has no 'fields' section. Exiting.") # Gracefully exit the script on an invalid profile format.
    sys.exit(1)
# Output
for log_path in log_paths:
    print(f"==== BEGIN {log_path} ====")
    count = 0
    with open(log_path, "r", encoding="utf-8") as f:
        for line in f:
            event = normalize(json.loads(line), profile["fields"])
            print(profile["line_format"].format(**event))
            count +=1
    print(f"==== END {log_path} ({count} events) ====")