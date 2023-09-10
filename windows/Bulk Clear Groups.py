import os
import pandas as pd

# Path to the CSV file
csv_file = "ClearGroups.csv"  # Replace with the actual path to your CSV file

def clear_group_members(csv_file):
    """
    Reads a list of group emails from a CSV file and clears all members using GAM commands.
    
    Args:
        csv_file (str): Path to the CSV file containing group email addresses.
    """
    try:
        # Load the CSV file
        group_emails_df = pd.read_csv(csv_file)
        
        # Extract the email column (assuming the column is labeled "Email")
        if 'Email' not in group_emails_df.columns:
            raise ValueError("The CSV file must have a column labeled 'Email'.")
        
        group_emails = group_emails_df['Email'].dropna().tolist()
        
        # Loop through the emails and execute the GAM command
        for group_email in group_emails:
            # Construct the GAM command
            command = f"gam update group {group_email} clear member"
            
            # Execute the command
            print(f"Executing: {command}")  # For visibility
            os.system(command)
    except Exception as e:
        print(f"Error: {e}")

# Call the function to clear members for each group
clear_group_members(csv_file)
