#!/usr/bin/env python3
import json
import sys
from google.oauth2 import service_account
from googleapiclient.discovery import build

SHEET_ID = "1-YNDOL-fRjlVZvAIpr-eMn7LVK2QtkIEqE141avzMBc"
SHEET_NAME = "Sheet1"
CREDENTIALS_PATH = "/Users/sivam1mac/service_account_credentials.json"
PROGRESS_FILE = "/Users/sivam1mac/Projects/kog-bonds-poc/enrichment_progress.json"

def update_sheet(row_num, website, email, phone, address, city, state, zip_code, status):
    credentials = service_account.Credentials.from_service_account_file(
        CREDENTIALS_PATH,
        scopes=['https://www.googleapis.com/auth/spreadsheets']
    )
    service = build('sheets', 'v4', credentials=credentials)

    values = [[website, email, phone, address, city, state, zip_code, status]]
    range_name = f"{SHEET_NAME}!D{row_num}:K{row_num}"

    service.spreadsheets().values().update(
        spreadsheetId=SHEET_ID,
        range=range_name,
        valueInputOption='RAW',
        body={'values': values}
    ).execute()

    # Update progress
    try:
        with open(PROGRESS_FILE, 'r') as f:
            progress = json.load(f)
    except:
        progress = {"completed": 0, "failed": 0, "processed_rows": []}

    if status == "Enriched" or status == "Partially Enriched":
        progress['completed'] = progress.get('completed', 0) + 1
    elif status in ["No Website Found", "Scrape Failed", "Error"]:
        progress['failed'] = progress.get('failed', 0) + 1

    if row_num not in progress.get('processed_rows', []):
        progress['processed_rows'].append(row_num)

    with open(PROGRESS_FILE, 'w') as f:
        json.dump(progress, f, indent=2)

    return True

if __name__ == "__main__":
    if len(sys.argv) < 9:
        print("Usage: python3 enrichment_helper.py <row> <website> <email> <phone> <address> <city> <state> <zip> [status]")
        sys.exit(1)

    row = int(sys.argv[1])
    website = sys.argv[2]
    email = sys.argv[3]
    phone = sys.argv[4]
    address = sys.argv[5]
    city = sys.argv[6]
    state = sys.argv[7]
    zip_code = sys.argv[8]
    status = sys.argv[9] if len(sys.argv) > 9 else "Enriched"

    update_sheet(row, website, email, phone, address, city, state, zip_code, status)
    print(f"✅ Updated row {row}")
