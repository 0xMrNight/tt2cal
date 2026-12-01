import pandas as pd
import regex as re

def _norm_text(val):
    if pd.isna(val):
        return ""
    return " ".join(str(val).split())

def _parse_slot_venue(series: pd.Series) -> dict[str, str]:
    slot = ""
    venue = ""
    for raw in series:
        cleaned = _norm_text(raw)
        if not cleaned:
            continue
        if " - " in cleaned:
            s_part, v_part = cleaned.split(" - ", 1)
            slot = slot or s_part.strip()
            venue = venue or re.sub(r"\s+", "", v_part.strip())
        elif not slot:
            slot = cleaned
    return {"Slot": slot, "Venue": venue}

def clean_csv(raw="data/tt_raw.csv", out="data/tt_clean.csv"):
    df = pd.read_csv(raw)

    metadata_cols = [
        "Sl.No",
        "Class Id",
        "Faculty Details",
        "L T P J C",
    ]
    df[metadata_cols] = df[metadata_cols].ffill()

    # clean string columns before aggregation 
    df["Course"] = df["Course"].fillna("").apply(_norm_text)
    df["Slot/ Venue"] = df["Slot/ Venue"].apply(_norm_text)
    df["Faculty Details"] = df["Faculty Details"].apply(
        lambda v: re.sub(r"\s*-\s*$", "", _norm_text(v)).strip()
    )

    # collapse the multi-row blocks using groupby and custom aggregation
    df_clean = df.groupby("Class Id", as_index=False).agg({
        "Sl.No": "first",
        "Faculty Details": "first",
        "L T P J C": "first",
        "Course": lambda x: " ".join([i for i in x if i]),
        "Slot/ Venue": _parse_slot_venue
    })

    # expand slot/venue column
    slots_venues = pd.DataFrame(df_clean["Slot/ Venue"].tolist())
    df_clean[["Slot", "Venue"]] = slots_venues[["Slot", "Venue"]]

    # remove any whitespaces in venue
    # df_clean["Venue"] = df_clean["Venue"].str.replace(r"\s+", "", regex=True)

    # extract Course Code, Title, and Type 
    regex_pattern = r"(?P<Course_Code>[A-Z0-9]+)\s*-\s*(?P<Course_Title>.*?)\s*\(\s*(?P<Course_Type>.*?)\s*\)"
    df_clean[["Course_Code", "Course_Title", "Course_Type"]] = df_clean["Course"].str.extract(regex_pattern)

    # convert credits to integer
    df_clean["Credits"] = (
        df_clean["L T P J C"].astype(str).apply(lambda x: x.split()[-1]).astype(float).astype(int)
    )

    df_clean = df_clean.rename(columns={
        "Class Id": "Class_ID",
        "Faculty Details": "Faculty"
    })

    final_cols = [
        "Class_ID",
        "Course_Code",
        "Course_Title",
        "Course_Type",
        "Credits",
        "Slot",
        "Venue",
        "Faculty"
    ]

    df_clean = df_clean[final_cols]

    df_clean.to_csv(out, index=False)

    print("Timetable cleaned successfully")
    print(df_clean)

if __name__ == "__main__":
    clean_csv()