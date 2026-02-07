#!/usr/bin/env python3
"""
Enrich NY State Contractors
Step 1: Find websites using Firecrawl search + Claude AI
Step 2: Run full enrichment pipeline to get emails, phones, contacts
"""

import os
import sys
import json
import time
from pathlib import Path
from dotenv import load_dotenv

import gspread
from google.oauth2.service_account import Credentials
from firecrawl import FirecrawlApp
import anthropic

load_dotenv()


class NYStateEnricher:
    """Find websites and enrich NY State contractors"""

    def __init__(self):
        """Initialize enricher with APIs"""
        print("🚀 Initializing NY State Enricher...")

        # Initialize clients
        self.sheets_client = self._init_sheets()
        self.firecrawl = FirecrawlApp(api_key=os.getenv('FIRECRAWL_API_KEY'))
        self.claude = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))

        # Get sheet
        self.sheet = self._get_sheet()

        print("✅ Initialization complete!\n")

    def _init_sheets(self):
        """Initialize Google Sheets client"""
        creds_path = "/Users/sivam1mac/service_account_credentials.json"
        scopes = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive'
        ]
        credentials = Credentials.from_service_account_file(creds_path, scopes=scopes)
        return gspread.authorize(credentials)

    def _get_sheet(self):
        """Get Google Sheet"""
        sheet_url = "https://docs.google.com/spreadsheets/d/1-YNDOL-fRjlVZvAIpr-eMn7LVK2QtkIEqE141avzMBc/edit"
        spreadsheet = self.sheets_client.open_by_url(sheet_url)
        return spreadsheet.worksheet("Sheet1")

    def get_ny_state_contractors(self):
        """Get contractors with Data_Source = 'NY State Comptroller'"""
        all_records = self.sheet.get_all_records()

        ny_contractors = [
            row for row in all_records
            if row.get('Data_Source') == 'NY State Comptroller'
        ]

        return ny_contractors

    def find_website(self, company_name, city, state):
        """
        Find contractor website using Firecrawl search + Claude AI

        Args:
            company_name: Company name
            city: City
            state: State

        Returns:
            Website URL or "Not found"
        """
        print(f"\n   🔍 Finding website for: {company_name}")

        # Build search query
        query = f"{company_name} construction {city} {state}"

        try:
            # Search with Firecrawl
            print(f"      Searching: {query}")
            search_results = self.firecrawl.search(
                query=query,
                limit=5,
                sources=[{"type": "web"}]
            )

            if not search_results or 'web' not in search_results:
                print("      ⚠️  No search results")
                return "Not found"

            # Format results for Claude
            formatted_results = []
            for i, result in enumerate(search_results['web'][:5], 1):
                formatted_results.append({
                    'position': i,
                    'url': result.get('url', ''),
                    'title': result.get('title', ''),
                    'description': result.get('description', '')
                })

            # Use Claude to identify correct website
            prompt = f"""Find the official website for this construction contractor:

Company: {company_name}
Location: {city}, {state}

Search results:
{json.dumps(formatted_results, indent=2)}

Instructions:
1. Identify the company's official website from the search results
2. Look for exact name match
3. Verify it's a construction/contracting company
4. Return ONLY the website URL
5. If no match found, return "Not found"

Return format: Just the URL or "Not found" - nothing else."""

            response = self.claude.messages.create(
                model="claude-sonnet-4-5-20250929",
                max_tokens=100,
                messages=[{"role": "user", "content": prompt}]
            )

            website = response.content[0].text.strip()

            # Clean URL
            if website and website != "Not found":
                # Remove quotes, markdown, etc.
                website = website.replace('"', '').replace("'", '').strip()
                if not website.startswith('http'):
                    website = 'https://' + website

                print(f"      ✅ Found: {website}")
                return website
            else:
                print("      ⚠️  Not found in search results")
                return "Not found"

        except Exception as e:
            print(f"      ❌ Error: {e}")
            return "Not found"

    def scrape_website(self, url):
        """Scrape website for contact information"""
        print(f"      📄 Scraping: {url}")

        try:
            result = self.firecrawl.scrape_url(
                url,
                params={
                    'formats': ['markdown'],
                    'onlyMainContent': True
                }
            )

            content = result.get('markdown', '')
            if content:
                print(f"      ✅ Scraped {len(content)} characters")
                return content
            else:
                print("      ⚠️  No content extracted")
                return None

        except Exception as e:
            print(f"      ❌ Scrape failed: {e}")
            return None

    def extract_contact_info(self, company_name, website_content):
        """Extract email, phone, address from website content"""
        print("      🧠 Extracting contact information...")

        prompt = f"""Extract contact information for {company_name} from their website:

{website_content[:8000]}

Extract:
1. Primary email address (preferably info@, contact@, or general email)
2. Phone number (main business line)
3. Full street address
4. Decision maker name and title (CEO, President, Owner, etc.)

Return as JSON:
{{
  "email": "email@domain.com",
  "phone": "(555) 555-5555",
  "address": "123 Main St",
  "decision_maker_name": "John Doe",
  "decision_maker_title": "CEO"
}}

If not found, use "Not found" for that field.
Return ONLY valid JSON, no other text."""

        try:
            response = self.claude.messages.create(
                model="claude-sonnet-4-5-20250929",
                max_tokens=500,
                messages=[{"role": "user", "content": prompt}]
            )

            result_text = response.content[0].text.strip()

            # Parse JSON
            contact_info = json.loads(result_text)

            print(f"      ✅ Email: {contact_info.get('email', 'N/A')}")
            print(f"      ✅ Phone: {contact_info.get('phone', 'N/A')}")

            return contact_info

        except Exception as e:
            print(f"      ❌ Extraction failed: {e}")
            return {
                'email': 'Not found',
                'phone': 'Not found',
                'address': 'Not found',
                'decision_maker_name': 'Not found',
                'decision_maker_title': 'Not found'
            }

    def update_contractor_in_sheet(self, contractor_id, updates):
        """Update contractor row in Google Sheet"""
        # Find row with matching Contractor_ID
        all_records = self.sheet.get_all_records()
        headers = self.sheet.row_values(1)

        for i, row in enumerate(all_records, 2):  # Start at row 2 (after header)
            if row.get('Contractor_ID') == contractor_id:
                # Update each field
                for field, value in updates.items():
                    if field in headers:
                        col_index = headers.index(field) + 1
                        self.sheet.update_cell(i, col_index, value)

                print(f"      ✅ Updated row {i}")
                return

        print(f"      ⚠️  Contractor {contractor_id} not found in sheet")

    def enrich_contractor(self, contractor):
        """Complete enrichment for one contractor"""
        company_name = contractor.get('Company_Name', '')
        city = contractor.get('City', '')
        state = contractor.get('State', '')
        contractor_id = contractor.get('Contractor_ID', '')

        print(f"\n{'='*80}")
        print(f"Enriching: {company_name}")
        print(f"{'='*80}")

        # Step 1: Find website
        website = self.find_website(company_name, city, state)

        updates = {'Website': website}

        if website == "Not found":
            updates['Enrichment_Status'] = 'No Website Found'
            self.update_contractor_in_sheet(contractor_id, updates)
            return

        # Step 2: Scrape website
        content = self.scrape_website(website)

        if not content:
            updates['Enrichment_Status'] = 'Scrape Failed'
            self.update_contractor_in_sheet(contractor_id, updates)
            return

        # Step 3: Extract contact info
        contact_info = self.extract_contact_info(company_name, content)

        # Step 4: Update all fields
        updates.update({
            'Primary_Email': contact_info.get('email', 'Not found'),
            'Phone': contact_info.get('phone', 'Not found'),
            'Address': contact_info.get('address', 'Not found'),
            'Decision_Maker_Name': contact_info.get('decision_maker_name', 'Not found'),
            'Decision_Maker_Title': contact_info.get('decision_maker_title', 'Not found'),
            'Enrichment_Status': 'Enriched',
            'Last_Updated': time.strftime('%Y-%m-%d')
        })

        self.update_contractor_in_sheet(contractor_id, updates)

        print(f"\n✅ Enrichment complete for {company_name}\n")

        # Rate limiting
        time.sleep(2)

    def run_enrichment(self):
        """Run enrichment for all NY State contractors"""
        print("\n" + "="*80)
        print("NY STATE CONTRACTOR ENRICHMENT")
        print("="*80)

        # Get NY State contractors
        contractors = self.get_ny_state_contractors()

        if not contractors:
            print("\n⚠️  No NY State contractors found")
            return

        print(f"\nFound {len(contractors)} NY State contractors")

        # Filter for contractors without websites
        need_enrichment = [
            c for c in contractors
            if not c.get('Website') or c.get('Website') == ''
        ]

        print(f"{len(need_enrichment)} contractors need enrichment\n")

        if not need_enrichment:
            print("✅ All contractors already have websites!")
            return

        # Enrich each contractor
        success = 0
        failed = 0

        for i, contractor in enumerate(need_enrichment, 1):
            print(f"\n[{i}/{len(need_enrichment)}]")

            try:
                self.enrich_contractor(contractor)
                success += 1
            except Exception as e:
                print(f"❌ Failed: {e}")
                failed += 1

        # Summary
        print("\n" + "="*80)
        print("ENRICHMENT COMPLETE")
        print("="*80)
        print(f"\n✅ Success: {success} contractors")
        print(f"❌ Failed: {failed} contractors")
        print(f"\n📊 View results: https://docs.google.com/spreadsheets/d/1-YNDOL-fRjlVZvAIpr-eMn7LVK2QtkIEqE141avzMBc/edit")


def main():
    """Main execution"""
    try:
        enricher = NYStateEnricher()
        enricher.run_enrichment()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
