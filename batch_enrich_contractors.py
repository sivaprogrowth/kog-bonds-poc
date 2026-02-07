#!/usr/bin/env python3
"""
Batch Enrichment for NY State Contractors
Finds websites and contact info for contractors without enrichment data
"""

import json
import time
import sys
from pathlib import Path

import gspread
from google.oauth2.service_account import Credentials


class BatchEnricher:
    def __init__(self):
        self.creds_path = "/Users/sivam1mac/service_account_credentials.json"
        self.sheet_url = "https://docs.google.com/spreadsheets/d/1-YNDOL-fRjlVZvAIpr-eMn7LVK2QtkIEqE141avzMBc/edit"

        # Initialize Google Sheets
        scopes = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']
        credentials = Credentials.from_service_account_file(self.creds_path, scopes=scopes)
        self.client = gspread.authorize(credentials)
        self.sheet = self.client.open_by_url(self.sheet_url).worksheet("Sheet1")
        self.headers = self.sheet.row_values(1)

    def update_contractor(self, row_num, updates):
        """Update contractor row in Google Sheet"""
        for field, value in updates.items():
            if field in self.headers:
                col_index = self.headers.index(field) + 1
                self.sheet.update_cell(row_num, col_index, value)

    def mark_for_manual_enrichment(self, contractors_list):
        """
        Mark contractors in the list for manual enrichment
        This will be called by Claude with search results
        """
        print(f"\n📋 Processing {len(contractors_list)} contractors for enrichment...")

        for contractor in contractors_list:
            row_num = contractor.get('row_num')
            company_name = contractor.get('company_name')

            print(f"\n{'='*80}")
            print(f"Contractor: {company_name}")
            print(f"Row: {row_num}")
            print(f"{'='*80}")

            # This is where Claude will provide the enrichment data
            # For now, mark as needs manual review
            updates = {
                'Enrichment_Status': 'Pending - Awaiting Search Results'
            }

            self.update_contractor(row_num, updates)
            print(f"✓ Marked for enrichment")


def main():
    """Main enrichment workflow"""

    # Load contractors to enrich
    with open('contractors_to_enrich.json', 'r') as f:
        contractors = json.load(f)

    print("="*80)
    print("BATCH CONTRACTOR ENRICHMENT")
    print("="*80)
    print(f"\nTotal contractors to enrich: {len(contractors)}")
    print(f"\nProcessing in batches of 10...")
    print(f"\n⚠️  NOTE: This script prepares data for Claude to enrich via MCP tools")
    print(f"    Claude will search for websites and extract contact info")

    enricher = BatchEnricher()

    # Process in batches
    batch_size = 10
    for i in range(0, len(contractors), batch_size):
        batch = contractors[i:i+batch_size]
        batch_num = (i // batch_size) + 1
        total_batches = (len(contractors) + batch_size - 1) // batch_size

        print(f"\n{'='*80}")
        print(f"BATCH {batch_num}/{total_batches}")
        print(f"{'='*80}")

        for contractor in batch:
            print(f"\n  - {contractor['company_name']}")

        print(f"\n✅ Batch {batch_num} ready for Claude enrichment")
        print(f"   Save this batch info for Claude to process...")

        # Save batch for Claude
        batch_file = f"batch_{batch_num}_to_enrich.json"
        with open(batch_file, 'w') as f:
            json.dump(batch, f, indent=2)

        print(f"   Saved to: {batch_file}")


if __name__ == "__main__":
    main()
