#!/bin/bash
# Shell Script to Remove Non-Owner/Manager Members from a Google Group

# Define the group email manually
GROUP_EMAIL="your-group@example.com"

# Option to use a CSV file for group emails (uncomment the following line to enable)
# CSV_FILE="group_emails.csv"

# Function to process a single group
process_group() {
    local group_email=$1
    echo "Processing group: $group_email"

    # Get all members of the group
    MEMBERS=$(gam print group-members group "$group_email" | awk -F',' '{print $1 "," $3}')

    # Loop through the members and delete them
    while IFS=, read -r EMAIL ROLE; do
        echo "Checking member: $EMAIL"
        # Skip owners and managers
        if [[ "$ROLE" != "OWNER" && "$ROLE" != "MANAGER" ]]; then
            echo "Deleting member: $EMAIL"
            gam update group "$group_email" delete member "$EMAIL"
        else
            echo "Skipping: $EMAIL (Role: $ROLE)"
        fi
    done <<< "$MEMBERS"
}

# Uncomment this section to process multiple groups from a CSV file
# while IFS=, read -r GROUP_EMAIL; do
#     process_group "$GROUP_EMAIL"
# done < "$CSV_FILE"

# Process the manually defined group
process_group "$GROUP_EMAIL"

echo "All non-owner/manager members have been removed from the specified groups."
