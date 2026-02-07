#!/usr/bin/env python3
"""
Master Enrichment Coordinator
This script coordinates the enrichment process and updates Google Sheets
"""

import json
import sys
from datetime import datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build

# Configuration
SHEET_ID = "1-YNDOL-fRjlVZvAIpr-eMn7LVK2QtkIEqE141avzMBc"
SHEET_NAME = "Sheet1"
CREDENTIALS_PATH = "/Users/sivam1mac/service_account_credentials.json"
CONTRACTORS_FILE = "/Users/sivam1mac/Projects/kog-bonds-poc/contractors_to_enrich.json"
PROGRESS_FILE = "/Users/sivam1mac/Projects/kog-bonds-poc/enrichment_progress.json"

SKIP_CONTRACTORS = [
    "WSP USA INC",
    "AECOM USA INC",
    "TY LIN INT ENGINEERING AND ARCHITECTURE",
    "PARSONS TRANSPORTATION GROUP",
    "ANSBRO & CUNNINGHAM INC"
]

class EnrichmentCoordinator:
    def __init__(self):
        self.service = self.init_sheets_service()
        self.contractors = self.load_contractors()
        self.progress = self.load_progress()
        self.start_time = datetime.now()

    def init_sheets_service(self):
        credentials = service_account.Credentials.from_service_account_file(
            CREDENTIALS_PATH,
            scopes=['https://www.googleapis.com/auth/spreadsheets']
        )
        return build('sheets', 'v4', credentials=credentials)

    def load_contractors(self):
        with open(CONTRACTORS_FILE, 'r') as f:
            all_contractors = json.load(f)
        return [c for c in all_contractors if c['company_name'] not in SKIP_CONTRACTORS]

    def load_progress(self):
        try:
            with open(PROGRESS_FILE, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {
                "total": len(self.contractors) if hasattr(self, 'contractors') else 0,
                "completed": 0,
                "failed": 0,
                "processed_rows": [],
                "enrichments": {},
                "last_updated": None
            }

    def save_progress(self):
        self.progress['last_updated'] = datetime.now().isoformat()
        with open(PROGRESS_FILE, 'w') as f:
            json.dump(self.progress, f, indent=2)

    def update_sheet(self, row_num, website, email, phone, address, city, state, zip_code, status):
        values = [[website, email, phone, address, city, state, zip_code, status]]
        range_name = f"{SHEET_NAME}!D{row_num}:K{row_num}"

        try:
            self.service.spreadsheets().values().update(
                spreadsheetId=SHEET_ID,
                range=range_name,
                valueInputOption='RAW',
                body={'values': values}
            ).execute()
            return True
        except Exception as e:
            print(f"❌ Sheet update failed for row {row_num}: {e}")
            return False

    def enrich_contractor(self, row_num, website, email, phone, address, city, state, zip_code):
        """Update contractor with enrichment data"""
        # Determine status
        if website == "Not found":
            status = "No Website Found"
        elif email != "Not found" or phone != "Not found":
            status = "Enriched"
        else:
            status = "Partially Enriched"

        # Update sheet
        success = self.update_sheet(row_num, website, email, phone, address, city, state, zip_code, status)

        if success:
            self.progress['completed'] += 1
            if row_num not in self.progress['processed_rows']:
                self.progress['processed_rows'].append(row_num)
            self.progress['enrichments'][str(row_num)] = {
                "website": website,
                "email": email,
                "phone": phone,
                "status": status,
                "timestamp": datetime.now().isoformat()
            }
            print(f"✅ Row {row_num} enriched: {status}")
        else:
            self.progress['failed'] += 1
            print(f"❌ Row {row_num} failed to update")

        self.save_progress()
        return success

    def mark_failed(self, row_num, reason="Scrape Failed"):
        """Mark contractor as failed"""
        success = self.update_sheet(row_num, "Error", "Not found", "Not found", "Not found", "Not found", "Not found", "Not found", reason)
        if success:
            self.progress['failed'] += 1
            if row_num not in self.progress['processed_rows']:
                self.progress['processed_rows'].append(row_num)
        self.save_progress()

    def get_next_contractor(self):
        """Get next contractor to process"""
        for contractor in self.contractors:
            if contractor['row_num'] not in self.progress['processed_rows']:
                return contractor
        return None

    def print_status(self):
        """Print current status"""
        total = len(self.contractors)
        completed = self.progress['completed']
        failed = self.progress['failed']
        remaining = total - completed - failed

        print(f"\n{'='*80}")
        print(f"ENRICHMENT STATUS")
        print(f"{'='*80}")
        print(f"Total contractors: {total}")
        print(f"✅ Completed: {completed}")
        print(f"❌ Failed: {failed}")
        print(f"⏳ Remaining: {remaining}")
        print(f"📊 Progress: {((completed + failed) / total * 100):.1f}%")
        print(f"{'='*80}\n")

    def get_contractor_by_row(self, row_num):
        """Get contractor by row number"""
        for contractor in self.contractors:
            if contractor['row_num'] == row_num:
                return contractor
        return None

if __name__ == "__main__":
    coordinator = Enrichment Coordinator()

    if len(sys.argv) > 1:
        if sys.argv[1] == "status":
            coordinator.print_status()
        elif sys.argv[1] == "next":
            next_contractor = coordinator.get_next_contractor()
            if next_contractor:
                print(f"\nNext contractor to process:")
                print(f"  Company: {next_contractor['company_name']}")
                print(f"  Location: {next_contractor['city']}, {next_contractor['state']}")
                print(f"  Row: {next_contractor['row_num']}")
            else:
                print("\n✅ All contractors processed!")
    else:
        coordinator.print_status()
        next_contractor = coordinator.get_next_contractor()
        if next_contractor:
            print(f"Next to process: {next_contractor['company_name']} (Row {next_contractor['row_num']})")
