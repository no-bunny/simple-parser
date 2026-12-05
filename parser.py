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
ap.add_argument("log", help="Name of the log(s) to read") # Todo: Setup searching for files ending in .jsonl in the given folder when left blank, as well as searching for multiple logs.
ap.add_argument("profile", help="Profile name in the profiles/ folder. Example profile given in the folder.")
args = ap.parse_args()

folder_path = Path(args.folder)
log_path = folder_path / args.log
profile_name = args.profile
if not profile_name.endswith(".json"):
    profile_name += ".json"
profile_path = PROFILES_DIR / profile_name

if not folder_path.is_dir():
    print(f"Folder not found: {args.folder}. Exiting.")
    sys.exit(1) # Gracefully exit the script when an invalid folder path is given
    
if not log_path.is_file():
    print(f"Log file not found: {args.log}. Exiting.")
    sys.exit(1) # Gracefully exit the script when an invalid path to a .jsonl log is given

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
with open(log_path, "r", encoding="utf-8") as f:
    for line in f:
        event = normalize(json.loads(line), profile["fields"])
        print(profile["line_format"].format(**event))