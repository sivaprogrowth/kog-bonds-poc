#!/usr/bin/env python3
"""
NY State Contract Scraper
Extracts construction contractors from NY State Comptroller contract database
and loads them into KOG POC Google Sheets for enrichment and outreach.
"""

import json
import hashlib
import time
import argparse
import re
from datetime import datetime
from pathlib import Path
from bs4 import BeautifulSoup
import gspread
from google.oauth2.service_account import Credentials

# Import Firecrawl MCP (will use via Claude tools)
# Import existing KOG agent for enrichment
import sys
sys.path.append(str(Path(__file__).parent))


class NYStateContractScraper:
    """Extract contractors from NY State Comptroller contract database"""

    def __init__(self, config_path="ny_state_config.json"):
        """Initialize scraper with configuration"""
        self.config = self._load_config(config_path)
        self.contracts = []
        self.checkpoint_file = Path(__file__).parent / "ny_state_cache.json"

        # Initialize Google Sheets client
        self.sheets_client = self._init_sheets_client()
        self.sheet = self._get_sheet()

        print("✅ NY State Contract Scraper Initialized")
        print(f"   - Config: {config_path}")
        print(f"   - Sheet: {self.config['google_sheets']['sheet_name']}")

    def _load_config(self, config_path):
        """Load configuration from JSON file"""
        with open(config_path, 'r') as f:
            return json.load(f)

    def _init_sheets_client(self):
        """Initialize Google Sheets client (pattern from kog_poc_agent.py)"""
        creds_path = self.config['google_sheets']['credentials_path']
        scopes = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive'
        ]

        credentials = Credentials.from_service_account_file(
            creds_path,
            scopes=scopes
        )

        return gspread.authorize(credentials)

    def _get_sheet(self):
        """Get Google Sheet by URL"""
        sheet_url = self.config['google_sheets']['sheet_url']
        sheet_name = self.config['google_sheets']['sheet_name']

        spreadsheet = self.sheets_client.open_by_url(sheet_url)
        return spreadsheet.worksheet(sheet_name)

    def scrape_all_contractors(self, max_pages=None, use_cache=False):
        """
        Scrape contractor data from NY State contract database

        Note: This method requires Firecrawl MCP integration
        Claude will handle the actual scraping via mcp__firecrawl__firecrawl_scrape
        """
        if use_cache and self.checkpoint_file.exists():
            print("📂 Loading from cache...")
            with open(self.checkpoint_file, 'r') as f:
                cache = json.load(f)
                self.contracts = cache.get('contracts', [])
                print(f"   ✅ Loaded {len(self.contracts)} contracts from cache")
                return self.contracts

        max_pages = max_pages or self.config['ny_state_settings']['max_pages']
        base_url = self.config['ny_state_settings']['base_url']
        checkpoint_interval = self.config['ny_state_settings']['checkpoint_interval']
        rate_limit = self.config['ny_state_settings']['rate_limit_seconds']

        print(f"\n🔍 Scraping pages 1-{max_pages}...")

        all_contracts = []

        # This is a placeholder - Claude will use Firecrawl MCP to scrape
        # The actual implementation will be done via tool calls
        print("\n⚠️  This function requires Firecrawl MCP integration")
        print("    Claude will handle scraping via mcp__firecrawl__firecrawl_scrape")
        print(f"    Target URL: {base_url}")
        print(f"    Pages to scrape: {max_pages}")

        return all_contracts

    def parse_html_table(self, html_content):
        """Parse contract table from HTML content"""
        soup = BeautifulSoup(html_content, 'html.parser')

        # Find the main data table
        table = soup.find('table', {'id': 'tableData'})
        if not table:
            print("⚠️  Table not found in HTML")
            return []

        contracts = []
        rows = table.find_all('tr')[1:]  # Skip header row

        for row in rows:
            cells = row.find_all('td')
            if len(cells) < 11:
                continue

            contract = {
                'vendor_name': cells[0].get_text(strip=True),
                'agency_name': cells[1].get_text(strip=True),
                'contract_number': cells[2].get_text(strip=True),
                'description': cells[3].get_text(strip=True),
                'contract_type': cells[4].get_text(strip=True),
                'start_date': cells[5].get_text(strip=True),
                'end_date': cells[6].get_text(strip=True),
                'contract_amount': cells[7].get_text(strip=True),
                'award_date': cells[8].get_text(strip=True),
                'procurement_method': cells[9].get_text(strip=True),
                'vendor_city': cells[10].get_text(strip=True) if len(cells) > 10 else ''
            }

            contracts.append(contract)

        return contracts

    def parse_amount(self, amount_str):
        """Parse dollar amount from string"""
        if not amount_str:
            return 0

        # Remove $, commas, and whitespace
        clean = amount_str.replace('$', '').replace(',', '').strip()

        try:
            return float(clean)
        except ValueError:
            return 0

    def filter_construction_contracts(self, contracts):
        """Filter for construction-related contracts only"""
        keywords = self.config['ny_state_settings']['construction_keywords']
        min_value = self.config['ny_state_settings']['min_contract_value']

        filtered = []

        for contract in contracts:
            # Must be Service type
            if 'service' not in contract['contract_type'].lower():
                continue

            # Must have construction keyword
            description = contract['description'].lower()
            if not any(kw in description for kw in keywords):
                continue

            # Must meet minimum value
            amount = self.parse_amount(contract['contract_amount'])
            if amount < min_value:
                continue

            filtered.append(contract)

        return filtered

    def aggregate_by_vendor(self, contracts):
        """Aggregate contracts by vendor name"""
        vendors = {}

        for contract in contracts:
            vendor_name = contract['vendor_name'].strip()
            vendor_key = vendor_name.lower()

            if vendor_key not in vendors:
                vendors[vendor_key] = {
                    'vendor_name': vendor_name,
                    'vendor_city': contract.get('vendor_city', ''),
                    'contracts': [],
                    'total_value': 0,
                    'descriptions': set(),
                    'agencies': set()
                }

            amount = self.parse_amount(contract['contract_amount'])
            vendors[vendor_key]['contracts'].append(contract)
            vendors[vendor_key]['total_value'] += amount
            vendors[vendor_key]['descriptions'].add(contract['description'][:100])
            vendors[vendor_key]['agencies'].add(contract['agency_name'])

        # Convert to list and sort by total value
        vendor_list = list(vendors.values())
        vendor_list.sort(key=lambda x: x['total_value'], reverse=True)

        return vendor_list

    def calculate_tier_and_score(self, total_value):
        """Calculate tier classification and qualification score"""
        if total_value >= 50_000_000:
            return "Tier 1 (70-100)", 85
        elif total_value >= 10_000_000:
            return "Tier 1 (70-100)", 75
        elif total_value >= 5_000_000:
            return "Tier 2 (50-69)", 60
        elif total_value >= 1_000_000:
            return "Tier 2 (50-69)", 50
        else:
            return "Tier 3 (30-49)", 40

    def estimate_revenue_range(self, total_value):
        """Estimate revenue range from contract value"""
        if total_value >= 50_000_000:
            return "$50M+"
        elif total_value >= 25_000_000:
            return "$25M-$50M"
        elif total_value >= 10_000_000:
            return "$10M-$25M"
        elif total_value >= 5_000_000:
            return "$5M-$10M"
        elif total_value >= 1_000_000:
            return "$1M-$5M"
        else:
            return "$500K-$1M"

    def generate_contractor_id(self, company_name, state="NY"):
        """Generate unique contractor ID"""
        data = f"{company_name.lower()}-{state.upper()}-NY"
        return hashlib.sha256(data.encode()).hexdigest()[:16]

    def map_to_kog_schema(self, vendor_data):
        """Map NY State vendor data to KOG Google Sheets schema"""
        total_value = vendor_data['total_value']
        tier, score = self.calculate_tier_and_score(total_value)
        revenue_range = self.estimate_revenue_range(total_value)

        # Get top 3 specialties from descriptions
        specialties = list(vendor_data['descriptions'])[:3]
        specialties_str = '; '.join(specialties)

        contractor = {
            'Contractor_ID': self.generate_contractor_id(vendor_data['vendor_name']),
            'Company_Name': vendor_data['vendor_name'],
            'Website': '',  # To be enriched
            'Primary_Email': '',  # To be enriched
            'Phone': '',  # To be enriched
            'Address': '',  # To be enriched
            'City': vendor_data.get('vendor_city', ''),
            'State': 'NY',
            'ZIP': '',  # To be enriched
            'Certification_Type': 'Unknown',  # To be enriched
            'Revenue_Estimate': revenue_range,
            'Specialties': specialties_str,
            'NAICS_Codes': '',
            'Qualification_Score': score,
            'Tier_Classification': tier,
            'Data_Source': 'NY State Comptroller',
            'Date_Added': datetime.now().strftime('%Y-%m-%d'),
            'Last_Updated': datetime.now().strftime('%Y-%m-%d'),
            'Notes': f"Total contracts: {len(vendor_data['contracts'])}, Agencies: {len(vendor_data['agencies'])}",
            'Enrichment_Status': 'Pending',
            'Email_Campaign_Status': 'Not Started',
            'Bonding_Potential': 'To Be Assessed',
            'Decision_Maker_Name': '',  # To be enriched
            'Decision_Maker_Title': '',  # To be enriched
            'Decision_Maker_Email': '',  # To be enriched
            'Follow_Up_Date': '',
            'Last_Contact_Date': ''
        }

        return contractor

    def deduplicate_with_existing(self, new_contractors):
        """Remove contractors that already exist in Google Sheet"""
        print("\n🔄 Checking for duplicates...")

        # Fetch existing contractors
        existing_data = self.sheet.get_all_records()

        # Build set of (company_name, state) pairs
        existing_keys = set()
        for row in existing_data:
            key = (
                row.get('Company_Name', '').lower().strip(),
                row.get('State', '').upper().strip()
            )
            existing_keys.add(key)

        # Filter new contractors
        unique_contractors = []
        duplicates = 0

        for contractor in new_contractors:
            key = (
                contractor['Company_Name'].lower().strip(),
                contractor['State'].upper().strip()
            )

            if key not in existing_keys:
                unique_contractors.append(contractor)
            else:
                duplicates += 1

        print(f"   - New: {len(unique_contractors)} contractors")
        print(f"   - Duplicates skipped: {duplicates}")

        return unique_contractors

    def load_to_google_sheets(self, contractors):
        """Load contractors to Google Sheets"""
        if not contractors:
            print("\n⚠️  No contractors to load")
            return 0

        print(f"\n📤 Loading {len(contractors)} contractors to Google Sheets...")

        # Get header row to ensure column order
        headers = self.sheet.row_values(1)

        # Prepare rows
        rows = []
        for contractor in contractors:
            row = [contractor.get(header, '') for header in headers]
            rows.append(row)

        # Batch append
        if rows:
            self.sheet.append_rows(rows, value_input_option='RAW')
            print(f"   ✅ Added {len(rows)} rows")

        return len(rows)

    def save_checkpoint(self, page, contracts):
        """Save checkpoint to resume later"""
        checkpoint = {
            'page': page,
            'timestamp': datetime.now().isoformat(),
            'contracts': contracts
        }

        with open(self.checkpoint_file, 'w') as f:
            json.dump(checkpoint, f, indent=2)

        print(f"💾 Checkpoint saved (Page {page})")

    def generate_summary_report(self, stats):
        """Generate summary report JSON"""
        report_path = Path(__file__).parent / "ny_state_summary_report.json"

        report = {
            'timestamp': datetime.now().isoformat(),
            'statistics': stats,
            'configuration': {
                'max_pages': self.config['ny_state_settings']['max_pages'],
                'min_contract_value': self.config['ny_state_settings']['min_contract_value'],
                'auto_enrich': self.config['enrichment']['auto_enrich']
            }
        }

        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)

        print(f"\n📊 Report saved: {report_path}")
        return report_path


def main():
    """Main execution function"""
    parser = argparse.ArgumentParser(description='NY State Contract Scraper')
    parser.add_argument('--max-pages', type=int, default=10, help='Max pages to scrape')
    parser.add_argument('--dry-run', action='store_true', help='Dry run (no sheet write)')
    parser.add_argument('--use-cache', action='store_true', help='Use cached data')
    parser.add_argument('--enrich', action='store_true', help='Auto-enrich contractors')

    args = parser.parse_args()

    print("\n🚀 NY State Contract Scraper Started")
    print("=" * 50)

    # Initialize scraper
    scraper = NYStateContractScraper()

    print("\n📊 Configuration:")
    print(f"   - Max Pages: {args.max_pages}")
    print(f"   - Filters: Construction contractors only")
    print(f"   - Auto-Enrich: {'Enabled' if args.enrich else 'Disabled'}")
    print(f"   - Dry Run: {'Yes' if args.dry_run else 'No'}")
    print(f"   - Deduplication: Skip existing")

    # Note: The actual scraping will be done via Claude's Firecrawl MCP
    print("\n⚠️  IMPORTANT: This script requires Claude to execute Firecrawl scraping")
    print("    The scraping steps will be handled by Claude via MCP tools")
    print("    This script provides the data processing pipeline")

    # Placeholder stats
    stats = {
        'total_contracts': 0,
        'filtered_contracts': 0,
        'unique_vendors': 0,
        'new_contractors': 0,
        'enriched_contractors': 0,
        'total_contract_value': 0
    }

    # Generate report
    scraper.generate_summary_report(stats)

    print("\n✅ Script structure ready!")
    print("   Next: Claude will execute scraping via Firecrawl MCP")


if __name__ == "__main__":
    main()
