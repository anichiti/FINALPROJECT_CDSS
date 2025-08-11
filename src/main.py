import json
from pathlib import Path

BASE_URL = "http://hapi.fhir.org/baseR4"
data_dir = Path("data")
data_dir.mkdir(exist_ok=True)

def extract_codes_and_severity():
    file_path = data_dir / "conditions.json"
    recommendations_file = data_dir / "recommendations.txt"

    # start fresh each run
    recommendations_file.write_text("", encoding="utf-8")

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

        recommendation_text = None

        if diagnosis_code == "69896004" and severity_display == "mild":
            recommendation_text = (
                "Recommendation: Start a csDMARD; hydroxychloroquine preferred.\n"
                "Sulfasalazine over methotrexate; methotrexate over leflunomide.\n"
                "Avoid longer-term glucocorticoids; reassess in ~3 months.\n"
                "Reason:\n"
                f"Diagnosis Code: {diagnosis_code} ({diagnosis_display}) | "
                f"Severity: {severity_code} ({severity_display})\n"
                + "-" * 60 + "\n"
            )

        elif diagnosis_code == "69896004" and severity_display == "mild to moderate":
            recommendation_text = (
                "Recommendation: Start methotrexate OR hydroxychloroquine (if closer to low).\n"
                "Use treat-to-target; escalate if not at target in 3–6 months.\n"
                "Reason:\n"
                f"Diagnosis Code: {diagnosis_code} ({diagnosis_display}) | "
                f"Severity: {severity_code} ({severity_display})\n"
                + "-" * 60 + "\n"
            )

        elif diagnosis_code == "69896004" and severity_display == "moderate":
            recommendation_text = (
                "Recommendation: Start methotrexate monotherapy; titrate to >=15 mg/week within 4–6 weeks if tolerated.\n"
                "Avoid longer-term glucocorticoids. If not at target on max MTX, add a bDMARD or tsDMARD.\n"
                "Reason:\n"
                f"Diagnosis Code: {diagnosis_code} ({diagnosis_display}) | "
                f"Severity: {severity_code} ({severity_display})\n"
                + "-" * 60 + "\n"
            )

        elif diagnosis_code == "69896004" and severity_display == "moderate to severe":
            recommendation_text = (
                "Recommendation: Start methotrexate promptly (treat-to-target).\n"
                "If not at target on max MTX, add a bDMARD or tsDMARD rather than triple therapy.\n"
                "Reason:\n"
                f"Diagnosis Code: {diagnosis_code} ({diagnosis_display}) | "
                f"Severity: {severity_code} ({severity_display})\n"
                + "-" * 60 + "\n"
            )

        elif diagnosis_code == "69896004" and severity_display == "severe":
            recommendation_text = (
                "Recommendation: Start methotrexate promptly (treat-to-target).\n"
                "Consider early escalation. If not at target on max MTX, add a bDMARD or tsDMARD.\n"
                "Reason:\n"
                f"Diagnosis Code: {diagnosis_code} ({diagnosis_display}) | "
                f"Severity: {severity_code} ({severity_display})\n"
                + "-" * 60 + "\n"
            )

        # append to file if we built a recommendation
        if recommendation_text:
            print(recommendation_text, end="")
            with open(recommendations_file, "a", encoding="utf-8") as rf:
                rf.write(recommendation_text)

if __name__ == "__main__":
    extract_codes_and_severity()
