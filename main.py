import os, json
from cal_generator import generate_ical_file

SEM_START = "2026-12-02"
LAB_END = "2027-04-09"
SEM_END = "2027-04-16"

SLOTS_PATH = "data/slots.json"
CLEAN_TT = "data/tt_clean.csv"

ICS_OUT = "data/tt.ical"

def prompt_date(label: str, default: str) -> str:
    raw = input(f"{label}: ({default}) ").strip()
    if not raw:
        return default
    try:
        datetime.strptime(raw, "%Y-%m-%d")
        return raw
    except ValueError:
        print(f"Invalid date '{raw}'. Using default ({default}).")
        return default


def load_slots():
    if not os.path.exists(SLOTS_PATH):
        from generate_slots import generate
        print(f"{SLOTS_PATH} not found. Generating...")
        generate()
    
    with open(SLOTS_PATH, 'r') as f:
        return json.load(f)

def run():
    global SEM_START, LAB_END, SEM_END

    SEM_START = prompt_date("Semester Start", SEM_START)
    LAB_END = prompt_date("Lab End", LAB_END)
    SEM_END = prompt_date("Semester End", SEM_END)

    if not os.path.exists(CLEAN_TT):
        from cleaner import clean_csv
        clean_csv(out=CLEAN_TT)
    
    slots = load_slots()

    generate_ical_file(CLEAN_TT, slots, SEM_START, SEM_END, ICS_OUT, LAB_END)

if __name__ == "__main__":
    run()
