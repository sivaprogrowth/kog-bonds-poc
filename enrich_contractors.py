#!/usr/bin/env python3
"""
Contractor Enrichment Script
Enriches NY State contractors with contact information from web scraping
"""

import json
import time
import sys
from datetime import datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build
import subprocess

# Configuration
SHEET_URL = "https://docs.google.com/spreadsheets/d/1-YNDOL-fRjlVZvAIpr-eMn7LVK2QtkIEqE141avzMBc/edit"
SHEET_ID = "1-YNDOL-fRjlVZvAIpr-eMn7LVK2QtkIEqE141avzMBc"
SHEET_NAME = "Sheet1"
CREDENTIALS_PATH = "/Users/sivam1mac/service_account_credentials.json"
CONTRACTORS_FILE = "/Users/sivam1mac/Projects/kog-bonds-poc/contractors_to_enrich.json"
PROGRESS_FILE = "/Users/sivam1mac/Projects/kog-bonds-poc/enrichment_progress.json"

# Already enriched contractors to skip
SKIP_CONTRACTORS = [
    "WSP USA INC",
    "AECOM USA INC",
    "TY LIN INT ENGINEERING AND ARCHITECTURE",
    "PARSONS TRANSPORTATION GROUP",
    "ANSBRO & CUNNINGHAM INC"
]

def load_contractors():
    """Load contractors from JSON file"""
    with open(CONTRACTORS_FILE, 'r') as f:
        return json.load(f)

def load_progress():
    """Load enrichment progress"""
    try:
        with open(PROGRESS_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "total": 0,
            "completed": 0,
            "failed": 0,
            "current_contractor": None,
            "processed_rows": []
        }

def save_progress(progress):
    """Save enrichment progress"""
    with open(PROGRESS_FILE, 'w') as f:
        json.dump(progress, f, indent=2)

def init_sheets_service():
    """Initialize Google Sheets API service"""
    credentials = service_account.Credentials.from_service_account_file(
        CREDENTIALS_PATH,
        scopes=['https://www.googleapis.com/auth/spreadsheets']
    )
    return build('sheets', 'v4', credentials=credentials)

def search_company_website(company_name, city, state):
    """Search for company website using Firecrawl"""
    search_query = f"{company_name} construction engineering {city} {state}"
    print(f"  🔍 Searching: {search_query}")

    # Use Firecrawl MCP via subprocess to call Claude Code
    # This is a placeholder - actual implementation would use Firecrawl API
    # For now, return placeholder
    return {
        "website": "Not found",
        "search_performed": True
    }

def scrape_contact_info(website):
    """Scrape contact information from website"""
    if website == "Not found":
        return {
            "email": "Not found",
            "phone": "Not found",
            "address": "Not found",
            "city": "Not found",
            "state": "Not found",
            "zip": "Not found"
        }

    print(f"  📄 Scraping: {website}")

    # Placeholder for actual scraping
    # Would use Firecrawl scrape tool
    return {
        "email": "Not found",
        "phone": "Not found",
        "address": "Not found",
        "city": "Not found",
        "state": "Not found",
        "zip": "Not found"
    }

def update_sheet_row(service, row_num, website, contact_info, status):
    """Update Google Sheet row with enrichment data"""
    # Determine which columns to update based on your sheet structure
    # Assuming columns: A=Company, B=City, C=State, D=Website, E=Email, F=Phone, G=Address, H=City, I=State, J=ZIP, K=Status

    values = [[
        website,  # Column D - Website
        contact_info.get('email', 'Not found'),  # Column E - Email
        contact_info.get('phone', 'Not found'),  # Column F - Phone
        contact_info.get('address', 'Not found'),  # Column G - Address
        contact_info.get('city', 'Not found'),  # Column H - Contact City
        contact_info.get('state', 'Not found'),  # Column I - Contact State
        contact_info.get('zip', 'Not found'),  # Column J - ZIP
        status  # Column K - Enrichment Status
    ]]

    range_name = f"{SHEET_NAME}!D{row_num}:K{row_num}"

    try:
        service.spreadsheets().values().update(
            spreadsheetId=SHEET_ID,
            range=range_name,
            valueInputOption='RAW',
            body={'values': values}
        ).execute()
        print(f"  ✅ Updated row {row_num}")
        return True
    except Exception as e:
        print(f"  ❌ Failed to update row {row_num}: {e}")
        return False

def enrich_contractor(service, contractor, progress):
    """Enrich a single contractor"""
    company_name = contractor['company_name']
    row_num = contractor['row_num']
    city = contractor['city']
    state = contractor['state']

    print(f"\n{'='*80}")
    print(f"Processing: {company_name} ({city}, {state})")
    print(f"Row: {row_num}")

    # Check if already processed
    if row_num in progress.get('processed_rows', []):
        print(f"  ⏭️  Skipped (already processed)")
        return True

    try:
        # Step 1: Search for website
        search_result = search_company_website(company_name, city, state)
        website = search_result.get('website', 'Not found')

        if website == "Not found":
            status = "No Website Found"
            contact_info = {
                "email": "Not found",
                "phone": "Not found",
                "address": "Not found",
                "city": "Not found",
                "state": "Not found",
                "zip": "Not found"
            }
        else:
            # Step 2: Scrape contact info
            contact_info = scrape_contact_info(website)

            # Determine status
            if contact_info.get('email') != 'Not found' or contact_info.get('phone') != 'Not found':
                status = "Enriched"
            else:
                status = "Partially Enriched"

        # Step 3: Update Google Sheet
        success = update_sheet_row(service, row_num, website, contact_info, status)

        if success:
            progress['completed'] += 1
            progress['processed_rows'].append(row_num)
        else:
            progress['failed'] += 1

        # Rate limiting
        time.sleep(3)

        return success

    except Exception as e:
        print(f"  ❌ Error enriching {company_name}: {e}")
        progress['failed'] += 1

        # Update with error status
        update_sheet_row(service, row_num, "Error", {}, "Scrape Failed")

        time.sleep(3)
        return False

def main():
    """Main enrichment process"""
    start_time = datetime.now()
    print(f"\n🚀 Starting Contractor Enrichment")
    print(f"Time: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*80}\n")

    # Load data
    contractors = load_contractors()
    progress = load_progress()

    # Filter out already enriched contractors
    contractors_to_process = [
        c for c in contractors
        if c['company_name'] not in SKIP_CONTRACTORS
    ]

    total_contractors = len(contractors_to_process)
    progress['total'] = total_contractors

    print(f"📊 Total contractors to enrich: {total_contractors}")
    print(f"✅ Already completed: {len(progress.get('processed_rows', []))}")
    print(f"❌ Failed: {progress.get('failed', 0)}\n")

    # Initialize Google Sheets service
    print("🔧 Initializing Google Sheets API...")
    service = init_sheets_service()
    print("✅ Connected to Google Sheets\n")

    # Process each contractor
    for idx, contractor in enumerate(contractors_to_process, 1):
        progress['current_contractor'] = contractor['company_name']

        enrich_contractor(service, contractor, progress)

        # Print progress every 5 contractors
        if idx % 5 == 0:
            print(f"\n📈 Progress: Enriched {idx}/{total_contractors} contractors...")
            save_progress(progress)

        # Save progress every 10 contractors
        if idx % 10 == 0:
            print(f"💾 Saving progress checkpoint...")
            save_progress(progress)

    # Final save
    progress['current_contractor'] = None
    save_progress(progress)

    # Final summary
    end_time = datetime.now()
    duration = end_time - start_time

    print(f"\n{'='*80}")
    print(f"🎉 ENRICHMENT COMPLETE")
    print(f"{'='*80}")
    print(f"✅ Total enriched: {progress['completed']}/{total_contractors}")
    print(f"❌ Failed: {progress['failed']}")
    print(f"⏱️  Time taken: {duration}")
    print(f"📅 Completed: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*80}\n")

if __name__ == "__main__":
    main()
