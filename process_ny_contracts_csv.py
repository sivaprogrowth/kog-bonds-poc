#!/usr/bin/env python3
"""
Process NY State Open Data Contracts CSV
Extracts construction contractors and loads to Google Sheets

Usage:
1. Download CSV: curl "https://data.ny.gov/api/views/twsw-2mqa/rows.csv?accessType=DOWNLOAD" -o ny_contracts.csv
2. Run: python3 process_ny_contracts_csv.py ny_contracts.csv --max-contractors 50
"""

import sys
import csv
import argparse
from pathlib import Path
from ny_state_scraper import NYStateContractScraper


def load_csv_contracts(csv_path):
    """Load contracts from CSV file"""
    contracts = []

    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            # Map CSV columns to contract format
            contract = {
                'vendor_name': row.get('Vendor Name', ''),
                'agency_name': 'NY State Authority',  # Not in CSV
                'contract_number': row.get('Transaction Number', ''),
                'description': row.get('Procurement Description', ''),
                'contract_type': row.get('Type of Procurement', ''),
                'start_date': row.get('Begin Date', ''),
                'end_date': row.get('End Date', ''),
                'contract_amount': row.get('Contract Amount', ''),
                'award_date': row.get('Award Date', ''),
                'procurement_method': row.get('Award Process', ''),
                'vendor_city': row.get('City', '')
            }

            # Only include if vendor name exists and has contract amount
            if contract['vendor_name'] and contract['contract_amount']:
                contracts.append(contract)

    return contracts


def main():
    parser = argparse.ArgumentParser(description='Process NY State Contracts CSV')
    parser.add_argument('csv_file', help='Path to NY State contracts CSV file')
    parser.add_argument('--max-contractors', type=int, default=50, help='Max contractors to extract')
    parser.add_argument('--dry-run', action='store_true', help='Test mode (no sheet update)')

    args = parser.parse_args()

    if not Path(args.csv_file).exists():
        print(f"❌ CSV file not found: {args.csv_file}")
        print("\nDownload it first:")
        print('curl "https://data.ny.gov/api/views/twsw-2mqa/rows.csv?accessType=DOWNLOAD" -o ny_contracts.csv')
        sys.exit(1)

    print("\n" + "="*80)
    print("NY STATE CONTRACTS CSV PROCESSOR")
    print("="*80)

    # Initialize scraper
    scraper = NYStateContractScraper()

    # Load contracts from CSV
    print(f"\n📂 Loading contracts from {args.csv_file}...")
    all_contracts = load_csv_contracts(args.csv_file)
    print(f"   Loaded: {len(all_contracts)} contracts")

    # Filter construction contracts
    print("\n🔧 Filtering construction contracts...")
    construction_contracts = scraper.filter_construction_contracts(all_contracts)
    print(f"   Filtered: {len(construction_contracts)} construction contracts")

    # Aggregate by vendor
    print("\n📊 Aggregating by vendor...")
    vendors = scraper.aggregate_by_vendor(construction_contracts)
    print(f"   Unique vendors: {len(vendors)}")

    # Limit to max contractors
    vendors = vendors[:args.max_contractors]
    print(f"   Using top: {args.max_contractors} vendors")

    # Map to KOG schema
    print("\n🗺️  Mapping to KOG schema...")
    contractors = []
    for vendor in vendors:
        contractor = scraper.map_to_kog_schema(vendor)
        contractors.append(contractor)
    print(f"   Mapped: {len(contractors)} contractors")

    # Deduplicate
    print("\n🔄 Checking for duplicates...")
    unique_contractors = scraper.deduplicate_with_existing(contractors)

    if args.dry_run:
        print("\n🔍 DRY RUN - Showing first 5 contractors:")
        for i, c in enumerate(unique_contractors[:5], 1):
            print(f"\n{i}. {c['Company_Name']}")
            print(f"   Revenue: {c['Revenue_Estimate']}")
            print(f"   Tier: {c['Tier_Classification']}")
            print(f"   Score: {c['Qualification_Score']}")
        return

    # Load to Google Sheets
    print("\n📤 Loading to Google Sheets...")
    if unique_contractors:
        rows_added = scraper.load_to_google_sheets(unique_contractors)
        print(f"\n✅ Successfully added {rows_added} contractors!")
    else:
        print("\n⚠️  No new contractors to add (all duplicates)")

    # Summary
    total_value = sum(v['total_value'] for v in vendors)
    stats = {
        'total_contracts': len(all_contracts),
        'filtered_contracts': len(construction_contracts),
        'unique_vendors': len(vendors),
        'new_contractors': len(unique_contractors),
        'total_contract_value': total_value
    }

    scraper.generate_summary_report(stats)

    print("\n✅ Complete!")
    print(f"   - Processed: {len(all_contracts)} total contracts")
    print(f"   - Found: {len(vendors)} construction vendors")
    print(f"   - Added: {len(unique_contractors)} new contractors")
    print(f"\n📊 View sheet: https://docs.google.com/spreadsheets/d/1-YNDOL-fRjlVZvAIpr-eMn7LVK2QtkIEqE141avzMBc/edit")


if __name__ == "__main__":
    main()
