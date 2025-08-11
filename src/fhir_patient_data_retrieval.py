import random
import requests
import json
from pathlib import Path
import datetime


BASE_URL = "http://hapi.fhir.org/baseR4"
# Directory to store files
data_dir = Path("data")
data_dir.mkdir(exist_ok=True)

# Extract patients records with Rheumatoid Arthritis
def fetch_patient():
    url = f"{BASE_URL}/Patient"
    f"?_has:Condition:subject:code=http://snomed.info/sct|69896004"
    f"&_sort=-_lastUpdated&_count=5"
    response = requests.get(url)
    data = response.json()
    file_path = data_dir / "patients.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(data.get('entry', []))} patient records to {file_path}")

# Extract condition records of patients with Rheumatoid arthritis
def get_condition_with_details():
    url = f"{BASE_URL}/Condition?code=http://snomed.info/sct|69896004&_sort=-_lastUpdated&_count=10"
    response = requests.get(url)
    data = response.json()
    file_path = data_dir / "conditions.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(data.get('entry', []))} patient records to {file_path}")

# Load the conditions bundle
# Extract diagnosis code and severity from saved file
def extract_codes_and_severity():
    file_path = data_dir / "conditions.json"  # ✅ Fixed path
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    for entry in data.get("entry", []):
        resource = entry["resource"]

        # Diagnosis
        diagnosis_code = resource["code"]["coding"][0]["code"]
        diagnosis_display = resource["code"]["coding"][0]["display"]

        # Severity
        severity_code = resource["severity"]["coding"][0]["code"]
        severity_display = resource["severity"]["coding"][0]["display"].lower()

        print(f"Diagnosis Code: {diagnosis_code} ({diagnosis_display}) | "
              f"Severity: {severity_code} ({severity_display})")



if __name__ == "__main__":
    # fetch_patient()
    # get_condition_with_details()
    extract_codes_and_severity()