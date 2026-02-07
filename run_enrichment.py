#!/usr/bin/env python3
"""
Run contractor enrichment with Google Sheets updates
"""

import json
import time
from google.oauth2 import service_account
from googleapiclient.discovery import build

# Configuration
SHEET_ID = "1-YNDOL-fRjlVZvAIpr-eMn7LVK2QtkIEqE141avzMBc"
SHEET_NAME = "Sheet1"
CREDENTIALS_PATH = "/Users/sivam1mac/service_account_credentials.json"
PROGRESS_FILE = "/Users/sivam1mac/Projects/kog-bonds-poc/enrichment_progress.json"

def init_sheets_service():
    """Initialize Google Sheets API service"""
    credentials = service_account.Credentials.from_service_account_file(
        CREDENTIALS_PATH,
        scopes=['https://www.googleapis.com/auth/spreadsheets']
    )
    return build('sheets', 'v4', credentials=credentials)

def update_contractor(service, row_num, website, email, phone, address, city, state, zip_code, status):
    """Update a single contractor row"""
    values = [[
        website,
        email,
        phone,
        address,
        city,
        state,
        zip_code,
        status
    ]]

    range_name = f"{SHEET_NAME}!D{row_num}:K{row_num}"

    try:
        result = service.spreadsheets().values().update(
            spreadsheetId=SHEET_ID,
            range=range_name,
            valueInputOption='RAW',
            body={'values': values}
        ).execute()
        print(f"✅ Updated row {row_num}: {result.get('updatedCells', 0)} cells updated")
        return True
    except Exception as e:
        print(f"❌ Failed to update row {row_num}: {e}")
        return False

def load_progress():
    """Load progress file"""
    try:
        with open(PROGRESS_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {"completed": 0, "failed": 0, "processed_rows": []}

def save_progress(progress):
    """Save progress file"""
    with open(PROGRESS_FILE, 'w') as f:
        json.dump(progress, f, indent=2)

# Test the update function
if __name__ == "__main__":
    print("Initializing Google Sheets API...")
    service = init_sheets_service()

    # Test update for row 16 (JACOBS E AND K LIRO JV)
    print("\nUpdating Row 16: JACOBS E AND K LIRO JV")

    success = update_contractor(
        service=service,
        row_num=16,
        website="https://www.liro.com",
        email="info@liro.com",
        phone="516-938-5476",
        address="3 Aerial Way",
        city="Syosset",
        state="NY",
        zip_code="11791",
        status="Enriched"
    )

    if success:
        progress = load_progress()
        progress['completed'] = progress.get('completed', 0) + 1
        progress['processed_rows'] = progress.get('processed_rows', [])
        progress['processed_rows'].append(16)
        save_progress(progress)
        print("\n✅ First contractor enriched successfully!")
    else:
        print("\n❌ Failed to enrich first contractor")
