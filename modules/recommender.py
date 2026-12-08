def recommend(row):
    actions = []

    if row["Public_Access"] == "Yes":
        actions.append("Make Private")

    if row["Size_GB"] > 200 and row["Last_Access_Days"] > 180:
        actions.append("Archive Data")

    if row["Versioning"] == "Disabled":
        actions.append("Enable Versioning")

    if row["Encryption"] == "Disabled":
        actions.append("Enable Encryption")

    if row["Object_Count"] > 50000:
        actions.append("Optimize Objects")

    return ", ".join(actions) if actions else "No Action"