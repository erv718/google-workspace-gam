# PowerShell Script to Remove Non-Owner/Manager Members from a Google Group
# Define the group email manually
$GroupEmail = "your-group@example.com"

# Option to use a CSV file for group emails (uncomment the following line to enable)
# $GroupEmails = Import-Csv -Path "group_emails.csv"

# Function to process a single group
function ProcessGroup($GroupEmail) {
    Write-Host "Processing group: $GroupEmail"

    # Get all members of the group
    $Members = gam print group-members group $GroupEmail | ForEach-Object {
        $_ -split ','
    } | Where-Object { $_[1] -match "MEMBER" }

    # Loop through the members and delete them
    foreach ($Member in $Members) {
        $Email = $Member[0].Trim()
        Write-Host "Checking member: $Email"
        # Skip owners and managers
        if ($Member[2] -notmatch "OWNER|MANAGER") {
            Write-Host "Deleting member: $Email"
            gam update group $GroupEmail delete member $Email
        } else {
            Write-Host "Skipping: $Email (Role: $Member[2])"
        }
    }
}

# Uncomment this section to process multiple groups from a CSV file
# foreach ($Group in $GroupEmails) {
#     ProcessGroup $Group.GroupEmail
# }

# Process the manually defined group
ProcessGroup $GroupEmail

Write-Host "All non-owner/manager members have been removed from the specified groups."
