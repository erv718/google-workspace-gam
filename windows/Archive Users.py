import csv
import subprocess
import os

# GAM path (Ensure this is correct)
GAM_PATH = r"C:\GAM\gam.exe"

# Input CSV file
input_csv = r"C:\Users\$env:USERNAME\Desktop\ArchiveUsers2.csv"
# Output CSV log
output_csv = r"C:\Users\$env:USERNAME\Desktop\ArchiveLog.csv"

# Organizational Unit for Archived Employees
ARCHIVE_OU = "/[Company]/Former Employees"

# License mapping
old_licenses = {"1010020030", "Google-Vault"}
new_license = "1010020026"

# Function to run a GAM command
def run_gam(command):
    """Executes a GAM command and returns the output."""
    try:
        result = subprocess.run(command, capture_output=True, text=True, shell=True)
        if result.returncode != 0:
            print(f"Command failed: {command}\nError: {result.stderr.strip()}")
            return None
        return result.stdout.strip()
    except Exception as e:
        print(f"Error running command {command}: {e}")
        return None

# Read emails from CSV
with open(input_csv, mode="r", encoding="utf-8-sig") as file:
    reader = csv.reader(file)
    emails = [row[0].strip() for row in reader if row and row[0].strip().lower() != "email"]  # Remove header

# Prepare output log
with open(output_csv, mode="w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["Email", "Old OU", "New OU", "Old Licenses", "New License Assigned", "Groups Removed", "Password Reset", "Final Archive Status"])

    for email in emails:
        print(f"Processing: {email}")

        # Get user info, including OU
        user_info_cmd = f'"{GAM_PATH}" info user {email}'
        user_info = run_gam(user_info_cmd)

        if not user_info:
            print(f"Skipping {email}, failed to retrieve user info.")
            writer.writerow([email, "Failed to retrieve user info", "N/A", "N/A", "N/A", "N/A", "N/A", "Failed"])
            continue

        # Extract user's current OU and licenses
        old_ou = "Unknown"
        licenses = []
        capturing_licenses = False

        for line in user_info.split("\n"):
            line = line.strip()
            if "Google Org Unit Path:" in line:
                old_ou = line.split(":")[-1].strip()
            elif "Licenses:" in line:
                capturing_licenses = True
                continue
            elif capturing_licenses:
                if line == "" or line.startswith("Groups:"):  # Stop capturing at next section
                    break
                licenses.append(line.strip())

        # Extract license information
        license_ids = []
        license_names = []
        for lic in licenses:
            parts = lic.split(" ", 1)
            if len(parts) == 2:
                license_ids.append(parts[0].strip())
                license_names.append(parts[1].strip())
            else:
                license_ids.append(parts[0].strip())
                license_names.append("Unknown")

        license_id_str = ", ".join(license_ids) if license_ids else "None"
        license_name_str = ", ".join(license_names) if license_names else "None"

        # Determine if license update is needed
        needs_update = any(lic in old_licenses for lic in license_ids)

        if needs_update:
            print(f"Updating license for {email} from {license_id_str} to {new_license}...")

            # Remove old licenses
            for lic in license_ids:
                if lic in old_licenses:
                    remove_license_cmd = f'"{GAM_PATH}" user {email} delete license {lic}'
                    run_gam(remove_license_cmd)

            # Assign new license
            assign_license_cmd = f'"{GAM_PATH}" user {email} add license {new_license}'
            run_gam(assign_license_cmd)

            new_license_assigned = new_license
            license_status = "License Updated"
        else:
            new_license_assigned = "No Change"
            license_status = "No License Update Needed"

        # Reset password using GAM’s built-in random generator
        print(f"Resetting password for {email}...")
        reset_password_cmd = f'"{GAM_PATH}" update user {email} password random 25'
        reset_password_result = run_gam(reset_password_cmd)
        password_status = "Reset" if reset_password_result else "Failed to Reset"

        # Remove user from all groups
        print(f"Removing {email} from all groups...")
        remove_groups_cmd = f'"{GAM_PATH}" user {email} delete groups'
        remove_groups_result = run_gam(remove_groups_cmd)
        groups_removed = "Removed" if remove_groups_result else "Failed to Remove"

        # Move user to the final Archived Employees OU
        print(f"Moving {email} to FINAL ARCHIVE OU ({ARCHIVE_OU})...")
        move_ou_archive_cmd = f'"{GAM_PATH}" update user {email} org "{ARCHIVE_OU}"'
        run_gam(move_ou_archive_cmd)

        # Archive the user
        print(f"Archiving user: {email}...")
        archive_cmd = f'"{GAM_PATH}" update user {email} archived on'
        archive_result = run_gam(archive_cmd)
        archive_status = "Archived" if archive_result else "Failed to Archive"

        print(f"{email}: Moved to {ARCHIVE_OU} | {license_id_str} -> {new_license_assigned} | Groups: {groups_removed} | Password: {password_status} | {archive_status}")

        # Write to CSV
        writer.writerow([email, old_ou, ARCHIVE_OU, license_id_str, new_license_assigned, groups_removed, password_status, archive_status])

print(f"Process completed. Log saved in {output_csv}")
