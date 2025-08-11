# src/main2.py
# Read FHIR bundles, match Rheumatoid Arthritis (SNOMED 69896004),
# extract severity (prefer coding.display), and print one line per patient
# WITH a short ACR-guideline-based recommendation.

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
PATIENTS = BASE / "patients.json"
CONDITIONS = BASE / "conditions.json"

RA_SNOMED = "69896004"  # Rheumatoid arthritis

# Allowed severities (print only these); compare case-insensitively, print original text.
ALLOWED = {
    "low", "mild", "moderate", "high", "severe",
    "low to moderate", "mild to moderate",
    "moderate to high", "moderate to severe"
}
ALLOWED_LOWER = {s.lower() for s in ALLOWED}

# Simple severity -> treatment text (concise, from ACR 2021; no normalization of severity text)
REC_MAP = {
    "low": (
        "Start a csDMARD; hydroxychloroquine preferred. "
        "Sulfasalazine over methotrexate; methotrexate over leflunomide. "
        "Avoid longer-term glucocorticoids; reassess in ~3 months."
    ),
    "mild": (
        "Start a csDMARD; hydroxychloroquine preferred. "
        "Consider sulfasalazine; reassess in ~3 months."
    ),
    "low to moderate": (
        "Start methotrexate OR hydroxychloroquine (if closer to low). "
        "Use treat-to-target; escalate if not at target in 3–6 months."
    ),
    "mild to moderate": (
        "Start methotrexate OR hydroxychloroquine (if closer to low). "
        "Use treat-to-target; escalate if not at target in 3–6 months."
    ),
    "moderate": (
        "Start methotrexate monotherapy; titrate to ≥15 mg/week within 4–6 weeks if tolerated. "
        "Avoid longer-term glucocorticoids. If not at target on max MTX, add a bDMARD or tsDMARD."
    ),
    "moderate to high": (
        "Start methotrexate promptly (treat-to-target). "
        "If not at target on max MTX, add a bDMARD or tsDMARD rather than triple therapy."
    ),
    "moderate to severe": (
        "Start methotrexate promptly (treat-to-target). "
        "If not at target on max MTX, add a bDMARD or tsDMARD rather than triple therapy."
    ),
    "high": (
        "Start methotrexate promptly (treat-to-target). "
        "Consider early escalation. If not at target on max MTX, add a bDMARD or tsDMARD."
    ),
    "severe": (
        "Start methotrexate promptly (treat-to-target). "
        "Consider early addition of a bDMARD or tsDMARD if rapid control needed."
    ),
}

def read_json(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def iter_bundle(bundle: dict, rtype: str):
    """Yield .entry[].resource of the given type from a FHIR Bundle."""
    if not isinstance(bundle, dict) or bundle.get("resourceType") != "Bundle":
        return
    for entry in bundle.get("entry", []):
        res = (entry or {}).get("resource") or {}
        if res.get("resourceType") == rtype:
            yield res

def patient_index(patients_bundle: dict):
    """Return {patient_id: display_name}."""
    idx = {}
    for p in iter_bundle(patients_bundle, "Patient"):
        pid = str(p.get("id") or "").strip()
        if not pid:
            continue
        nm = (p.get("name") or [{}])[0]
        name = ""
        if isinstance(nm, dict):
            name = nm.get("text") or " ".join(
                (nm.get("given") or []) + ([nm.get("family")] if nm.get("family") else [])
            )
        idx[pid] = name or f"Patient/{pid}"
    return idx

def condition_patient_id(cond_res: dict) -> str:
    """Get patient id from Condition.subject.reference (e.g., 'Patient/123')."""
    ref = (cond_res.get("subject") or {}).get("reference", "")
    return ref.split("/")[-1] if isinstance(ref, str) and ref else ""

def is_ra_condition(cond_res: dict) -> bool:
    """Check if Condition.code contains SNOMED RA (69896004)."""
    for c in (cond_res.get("code") or {}).get("coding", []):
        if c.get("system") == "http://snomed.info/sct" and c.get("code") == RA_SNOMED:
            return True
    return False

def extract_severity_raw(cond_res: dict) -> str:
    """
    Return severity exactly as in JSON, preferring coding.display/code over text.
    (Some servers put 'Diagnosis' in text, which is not a severity.)
    """
    sev = cond_res.get("severity")
    if isinstance(sev, dict):
        coding = sev.get("coding")
        if isinstance(coding, list) and coding:
            c0 = coding[0] or {}
            for key in ("display", "code"):
                val = c0.get(key)
                if isinstance(val, str) and val.strip():
                    return val  # keep original text/case
        txt = sev.get("text")
        if isinstance(txt, str):
            return txt
    if isinstance(sev, str):
        return sev
    return ""

def recommendation_for(severity_text: str) -> str | None:
    key = (severity_text or "").strip().lower()
    return REC_MAP.get(key)

def main():
    patients_bundle = read_json(PATIENTS)
    conditions_bundle = read_json(CONDITIONS)

    patients = patient_index(patients_bundle)
    printed = set()  # print only first allowed severity per patient

    for cond in iter_bundle(conditions_bundle, "Condition"):
        if not is_ra_condition(cond):
            continue
        pid = condition_patient_id(cond)
        if not pid or pid not in patients or pid in printed:
            continue

        sev = extract_severity_raw(cond)  # EXACT text from JSON
        sev_lower = sev.strip().lower() if isinstance(sev, str) else ""
        if not sev_lower or sev_lower not in ALLOWED_LOWER:
            continue  # skip junk like "Diagnosis"

        rec = recommendation_for(sev)
        if not rec:
            rec = "No guideline text mapped for this severity."
        print(f"{patients[pid]} (ID {pid}) -> RA severity: {sev} | Recommendation: {rec}")
        printed.add(pid)

if __name__ == "__main__":
    main()
