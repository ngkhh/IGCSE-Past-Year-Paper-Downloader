import requests
import time
import os

MAX_RETRIES = 2 
SUBJECT_MAP = {
    "0610": "Biology-0610",
    "0620": "Chemistry-0620",
    "0625": "Physics-0625",
    "0606": "Mathematics-Additional-0606",
    "0580": "Mathematics-0580",
    "0500": "English-First-Language-0500"
}
SERIES_MAP = {"m": "Feb-March", "s": "May-June", "w": "Oct-Nov"}

# Input Validation  
def get_numeric_only(prompt, expected_length=None):
    while True:
        val = input(prompt).strip()
        if val.isdigit() and (not expected_length or len(val) == expected_length):
            return val
        print(f"  [!] Please enter {expected_length if expected_length else ''} digits.")

def get_validated_input(prompt, options=None, default=None):
    while True:
        val = input(prompt).strip().lower()
        if not val and default: return default
        if options and val not in options:
            print(f"  [!] Choose from: {', '.join(options)}")
            continue
        return val

def get_numeric_list(prompt):
    while True:
        val = input(prompt).strip()
        nums = [n.strip() for n in val.split(',')]
        if all(n.isdigit() for n in nums): return nums
        print("  [!] Numbers only (e.g., 4 or 2,4).")

def attempt_download(filename, sub, series, year):
    # URL buffer
    papacam_url = f"https://pastpapers.papacambridge.com/download_file.php?files=https://pastpapers.papacambridge.com/directories/CAIE/CAIE-pastpapers/upload/{filename}"
    
    sub_long = SUBJECT_MAP.get(sub, f"Subject-{sub}")
    series_long = SERIES_MAP.get(series, "Series")
    pastpapers_co_url = f"https://pastpapers.co/api/file/caie/IGCSE/{sub_long}/20{year}-{series_long}/{filename}?download=true"

    sources = [("PapaCambridge", papacam_url), ("PastPapers.co", pastpapers_co_url)]

    for retry in range(MAX_RETRIES + 1):
        for name, url in sources:
            try:
                # Lower timeout for faster switching between sources
                response = requests.get(url, stream=True, timeout=10)
                if response.status_code == 200:
                    os.makedirs("downloads", exist_ok=True)
                    with open(f"downloads/{filename}", 'wb') as f:
                        f.write(response.content)
                    return True, name
            except:
                continue
        
        # Both sources failed
        if retry < MAX_RETRIES:
            wait_time = (retry + 1) * 3
            print(f"  [!] Both sources failed. Retrying in {wait_time}s... (Attempt {retry+1}/{MAX_RETRIES})", end="\r")
            time.sleep(wait_time)
            
    return False, None

def main():
    print("past paper downloader")
    
    scope = get_validated_input("\nScope:\n1. Specific\n2. Series\n3. Year\nSelect: ", ["1", "2", "3"])
    sub = get_numeric_only("Subject Code: ", 4)
    year = get_numeric_only("Year (e.g., 24): ", 2)
    p_type = get_validated_input("Type (qp/ms/er) [qp]: ", ["qp", "ms", "er", "gt"], "qp")
    p_nums = get_numeric_list("Paper Number(s): ")

    targets = []
    if scope == "3":
        for s in ["m", "s", "w"]:
            for v in (["2"] if s == "m" else ["1", "2", "3"]): targets.append((s, v))
    elif scope == "2":
        s = get_validated_input("Series (m/s/w): ", ["m", "s", "w"])
        for v in (["2"] if s == "m" else ["1", "2", "3"]): targets.append((s, v))
    else:
        s = get_validated_input("Series (m/s/w): ", ["m", "s", "w"])
        v_list = ["2"] if s == "m" else get_numeric_list("Variant(s): ")
        for v in v_list: targets.append((s, v))

    stats = {"PapaCambridge": 0, "PastPapers.co": 0, "Failed": 0}
    
    print(f"\n--- Starting ts batch ({len(p_nums) * len(targets)} files) ---")
    for s_code, variant in targets:
        for p_num in p_nums:
            fname = f"{sub}_{s_code}{year}_{p_type}_{p_num}{variant}.pdf"
            print(f"Processing {fname}...", end="\r")
            
            success, source = attempt_download(fname, sub, s_code, year)
            if success:
                print(f"[Completed] Found on {source}: {fname}                    ")
                stats[source] += 1
            else:
                print(f"[Failed] kenot find leh: {fname}                     ")
                stats["Failed"] += 1
            time.sleep(1) # Base delay

    print("\n" + "="*35 + "\n           FINAL SUMMARY\n" + "="*35)
    for k, v in stats.items(): print(f" {k:<15} : {v}")
    print("="*35)
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()