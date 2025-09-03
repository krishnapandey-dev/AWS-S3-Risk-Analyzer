def public_access(row): return 40 if row["Public_Access"] == "Yes" else 0
def large_size(row): return 20 if row["Size_GB"] > 200 else 0
def unused_data(row): return 25 if row["Last_Access_Days"] > 180 else 0
def no_versioning(row): return 15 if row["Versioning"] == "Disabled" else 0
def no_encryption(row): return 20 if row["Encryption"] == "Disabled" else 0
def object_overload(row): return 10 if row["Object_Count"] > 50000 else 0