#!/usr/bin/env python3
"""
Contractor Enrichment Script with Firecrawl Integration
Uses Firecrawl MCP to search and scrape contractor contact information
"""

import json
import time
import re
from datetime import datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build

# Configuration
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

class ContractorEnricher:
    def __init__(self):
        self.service = self.init_sheets_service()
        self.progress = self.load_progress()
        self.start_time = datetime.now()

    def init_sheets_service(self):
        """Initialize Google Sheets API service"""
        credentials = service_account.Credentials.from_service_account_file(
            CREDENTIALS_PATH,
            scopes=['https://www.googleapis.com/auth/spreadsheets']
        )
        return build('sheets', 'v4', credentials=credentials)

    def load_progress(self):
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
                "processed_rows": [],
                "enrichment_data": {}
            }

    def save_progress(self):
        """Save enrichment progress"""
        with open(PROGRESS_FILE, 'w') as f:
            json.dump(self.progress, f, indent=2)

    def extract_email(self, text):
        """Extract email from text"""
        if not text:
            return "Not found"

        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, text)

        # Filter out common non-contact emails
        excluded = ['example@', 'test@', 'noreply@', 'no-reply@']
        valid_emails = [e for e in matches if not any(ex in e.lower() for ex in excluded)]

        return valid_emails[0] if valid_emails else "Not found"

    def extract_phone(self, text):
        """Extract phone number from text"""
        if not text:
            return "Not found"

        phone_patterns = [
            r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',  # (123) 456-7890
            r'\d{3}[-.\s]\d{3}[-.\s]\d{4}',  # 123-456-7890
            r'\d{10}',  # 1234567890
        ]

        for pattern in phone_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0]

        return "Not found"

    def extract_address(self, text):
        """Extract address from text"""
        if not text:
            return {"address": "Not found", "city": "Not found", "state": "Not found", "zip": "Not found"}

        # Simple address extraction
        address_pattern = r'\d+\s+[\w\s]+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Drive|Dr|Lane|Ln|Way|Court|Ct)'
        matches = re.findall(address_pattern, text, re.IGNORECASE)

        if matches:
            return {
                "address": matches[0],
                "city": "Not found",
                "state": "Not found",
                "zip": "Not found"
            }

        return {"address": "Not found", "city": "Not found", "state": "Not found", "zip": "Not found"}

    def update_sheet_row(self, row_num, website, email, phone, address, city, state, zip_code, status):
        """Update Google Sheet row with enrichment data"""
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
            self.service.spreadsheets().values().update(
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

    def process_contractor(self, contractor):
        """Process a single contractor - to be called with Firecrawl results"""
        company_name = contractor['company_name']
        row_num = contractor['row_num']

        print(f"\n{'='*80}")
        print(f"Processing: {company_name}")
        print(f"Row: {row_num}")

        # Check if already processed
        if row_num in self.progress.get('processed_rows', []):
            print(f"  ⏭️  Skipped (already processed)")
            return True

        # Store for external processing
        self.progress['current_contractor'] = company_name
        self.progress['current_row'] = row_num

        return row_num

    def update_with_results(self, row_num, website, email, phone, address, city, state, zip_code):
        """Update sheet with enrichment results"""
        # Determine status
        if website == "Not found":
            status = "No Website Found"
        elif email != "Not found" or phone != "Not found":
            status = "Enriched"
        else:
            status = "Partially Enriched"

        # Update sheet
        success = self.update_sheet_row(row_num, website, email, phone, address, city, state, zip_code, status)

        if success:
            self.progress['completed'] += 1
            self.progress['processed_rows'].append(row_num)
            self.progress['enrichment_data'][str(row_num)] = {
                "website": website,
                "email": email,
                "phone": phone,
                "status": status
            }
        else:
            self.progress['failed'] += 1

        return success

    def mark_failed(self, row_num):
        """Mark contractor as failed"""
        self.update_sheet_row(row_num, "Error", "Not found", "Not found", "Not found", "Not found", "Not found", "Not found", "Scrape Failed")
        self.progress['failed'] += 1
        self.progress['processed_rows'].append(row_num)

def load_contractors():
    """Load contractors from JSON file"""
    with open(CONTRACTORS_FILE, 'r') as f:
        return json.load(f)

def get_contractors_to_process():
    """Get list of contractors to process"""
    contractors = load_contractors()

    # Filter out already enriched
    contractors_to_process = [
        c for c in contractors
        if c['company_name'] not in SKIP_CONTRACTORS
    ]

    return contractors_to_process

if __name__ == "__main__":
    print("🚀 Contractor Enrichment System Ready")
    print("=" * 80)
    print("\nThis script requires Firecrawl MCP integration.")
    print("Please run enrichment through Claude Code with Firecrawl tools enabled.")
    print("\nContractors to process:", len(get_contractors_to_process()))
    print("=" * 80)
