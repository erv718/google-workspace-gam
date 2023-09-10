# Define the CSV file path
$CsvFilePath = "groups.csv"

# Function to create groups and set access settings
function CreateGroupsAndSetAccess {
    param (
        [string]$CsvFilePath
    )

    # Import the CSV
    $Groups = Import-Csv -Path $CsvFilePath

    # Iterate through each group in the CSV
    foreach ($Group in $Groups) {
        $GroupName = $Group."Group Name".Trim()
        $GroupEmail = $Group."Group Email".Trim()
        $Description = $Group."Group Description".Trim()
        $OwnerEmail = $Group."Owner".Trim()

        if (-not $GroupName -or -not $GroupEmail -or -not $OwnerEmail) {
            Write-Host "Error: Missing required information for group. Skipping entry."
            continue
        }

        Write-Host "Processing group: $GroupName ($GroupEmail)"

        # Check if the group already exists
        $groupExists = (gam info group $GroupEmail | Select-String "Email:" -Quiet)

        if ($groupExists) {
            Write-Host "Group already exists: $GroupEmail. Skipping creation step."
        } else {
            # Create the group if it doesn't exist
            gam create group $GroupEmail name "$GroupName" description "$Description"
            Write-Host "Group created: $GroupEmail"
        }

        # Set access settings for the group
        Write-Host "Setting access settings for: $GroupEmail"
        
        gam update group $GroupEmail who_can_contact_owner ALL_OWNERS_CAN_CONTACT
        gam update group $GroupEmail who_can_view_group ALL_OWNERS_CAN_VIEW
        gam update group $GroupEmail who_can_post_message ALL_OWNERS_CAN_POST
        gam update group $GroupEmail who_can_join INVITED_CAN_JOIN
        gam update group $GroupEmail allow_external_members true

        # Sub-settings for member management
        gam update group $GroupEmail who_can_add ALL_MANAGERS_CAN_ADD
        gam update group $GroupEmail who_can_approve_members ALL_MANAGERS_CAN_APPROVE
        gam update group $GroupEmail who_can_invite ALL_MANAGERS_CAN_INVITE

        # Last step for viewing membership
        gam update group $GroupEmail who_can_view_membership all_managers_can_view

        # Check if the owner is already in the group
        $ownerExists = (gam info group $GroupEmail | Select-String "Owner: $OwnerEmail" -Quiet)

        if ($ownerExists) {
            Write-Host "Owner already exists in group: $OwnerEmail. Skipping addition."
        } else {
            # Add the owner if they are not already assigned
            Write-Host "Adding owner: $OwnerEmail to group: $GroupEmail"
            gam update group $GroupEmail add owner $OwnerEmail
        }

        Write-Host "Group setup completed for: $GroupEmail"
    }
}

# Execute the function
CreateGroupsAndSetAccess -CsvFilePath $CsvFilePath
Write-Host "All groups processed successfully."
