import pandas as pd

def extract_emails_from_files(file_paths, output_path):
    all_extracted_data = []

    for file_path in file_paths:
        sheets = pd.ExcelFile(file_path)
        sheet_names = sheets.sheet_names
        
        for sheet_name in sheet_names:
            df = sheets.parse(sheet_name=sheet_name)
            # Extract Group Email from A1
            group_email_raw = df.columns[0]
            group_email = group_email_raw.split(":")[-1].strip() if "@" in group_email_raw else None
            
            # Extract emails from "Email Address" column (C2 to C289)
            if "Unnamed: 2" in df.columns:  # Check if the expected column exists
                emails = df["Unnamed: 2"].iloc[1:289].dropna().tolist()
            else:
                emails = []

            # Append extracted data to the list
            for email in emails:
                all_extracted_data.append({
                    "File": file_path,
                    "Sheet": sheet_name,
                    "Group Email": group_email,
                    "Member Email": email
                })

    # Convert the collected data into a DataFrame
    combined_df = pd.DataFrame(all_extracted_data)
    
    # Save to an Excel file
    with pd.ExcelWriter(output_path) as writer:
        combined_df.to_excel(writer, index=False, sheet_name="All Data")

# Specify the input files and output file path
file_paths = [
    "Outer Market Distros - November 2024.xlsx",
    "NY Distros - November 2024 V3.xlsx",
    "NJ Distros - November 2024.xlsx"
]
output_path = "Combined_Distros_Data.xlsx"

# Run the extraction function
extract_emails_from_files(file_paths, output_path)
print(f"Data extracted and saved to {output_path}")
