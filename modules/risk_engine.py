from modules.rules import *

def calculate_risk(row):
    score = 0
    reasons = []

    checks = [
        ("Public Access", public_access(row)),
        ("Large Size", large_size(row)),
        ("Unused Data", unused_data(row)),
        ("No Versioning", no_versioning(row)),
        ("No Encryption", no_encryption(row)),
        ("Too Many Objects", object_overload(row))
    ]

    for name, val in checks:
        if val > 0:
            score += val
            reasons.append(name)

    return min(score, 100), ", ".join(reasons)


def classify(score):
    if score >= 75:
        return "Critical"
    elif score >= 50:
        return "High"
    elif score >= 25:
        return "Medium"
    else:
        return "Low"