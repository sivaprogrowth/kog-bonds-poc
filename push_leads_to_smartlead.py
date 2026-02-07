#!/usr/bin/env python3
"""
Push Contractor Leads to Smartlead Campaign
Reads contractors from Google Sheet and adds them to Smartlead campaign

Author: ProGrowth Marketing
Date: February 2026
"""

import os
import sys
import time
from pathlib import Path
from datetime import datetime

# Load environment
sys.path.insert(0, str(Path(__file__).parent))

from drip_campaign_agent import DripCampaignAgent

def push_leads_to_smartlead(dry_run=False):
    """
    Push all valid contractor leads to Smartlead campaign

    Args:
        dry_run: If True, only show what would be pushed without actually pushing
    """

    print("\n" + "=" * 80)
    print("PUSH CONTRACTOR LEADS TO SMARTLEAD")
    print("=" * 80 + "\n")

    # Initialize agent
    agent = DripCampaignAgent()

    print(f"Campaign ID: {agent.smartlead_campaign_id}")
    print(f"Campaign URL: https://app.smartlead.ai/campaign/{agent.smartlead_campaign_id}\n")

    # Get all contractors from Google Sheet
    print("📥 Fetching contractors from Google Sheet...")
    all_contractors = agent._get_contractors_from_sheet()

    print(f"✅ Found {len(all_contractors)} total contractors\n")

    # Filter for valid contractors
    # Criteria: Has email, not already sent, not unsubscribed
    valid_contractors = []

    for contractor in all_contractors:
        email = contractor.get('Primary_Email', '').strip().lower()

        # Skip if no email or invalid
        if not email or email in ['not found', 'n/a', '']:
            continue

        # Skip if already sent to this campaign
        if contractor.get('Email_Sent') == 'TRUE':
            continue

        # Skip if unsubscribed
        if contractor.get('Response_Received') == 'Unsubscribed':
            continue

        valid_contractors.append(contractor)

    print(f"📊 Valid contractors to push: {len(valid_contractors)}")
    print(f"   (Has email: Yes, Already sent: No, Unsubscribed: No)\n")

    if len(valid_contractors) == 0:
        print("⚠️  No valid contractors to push. Exiting.")
        return

    # Show sample
    print("Sample contractors to be pushed:")
    for i, contractor in enumerate(valid_contractors[:5], 1):
        print(f"  {i}. {contractor.get('Company_Name', 'Unknown')} - {contractor.get('Primary_Email', 'N/A')}")
    if len(valid_contractors) > 5:
        print(f"  ... and {len(valid_contractors) - 5} more\n")
    else:
        print()

    # Confirm before pushing
    if dry_run:
        print("🔍 DRY RUN MODE - No leads will be pushed")
        print(f"   Would push {len(valid_contractors)} contractors to Smartlead\n")
        return

    # Batch processing (Smartlead allows max 100 leads per request)
    batch_size = 100
    batches = [valid_contractors[i:i + batch_size] for i in range(0, len(valid_contractors), batch_size)]

    print(f"📦 Processing {len(batches)} batch(es) of up to {batch_size} leads each...\n")

    total_pushed = 0
    total_failed = 0

    for batch_num, batch in enumerate(batches, 1):
        print(f"\n{'='*80}")
        print(f"BATCH {batch_num}/{len(batches)} - {len(batch)} contractors")
        print(f"{'='*80}\n")

        # Prepare lead list for Smartlead
        lead_list = []

        for contractor in batch:
            # Build lead payload
            lead = {
                "email": contractor.get('Primary_Email', '').strip(),
                "first_name": contractor.get('Contact_First_Name', contractor.get('Company_Name', '').split()[0]),
                "last_name": contractor.get('Contact_Last_Name', ''),
                "company_name": contractor.get('Company_Name', ''),
                "location": f"{contractor.get('City', '')}, {contractor.get('State', '')}",
                "custom_fields": {
                    "specialty": contractor.get('Specialties', ''),
                    "tier": contractor.get('Tier_Classification', ''),
                    "qualification_score": str(contractor.get('Qualification_Score', '')),
                    "total_contract_value": str(contractor.get('Total_Contract_Value', '')),
                    "row_id": str(contractor.get('row_number', '')),
                    "state": contractor.get('State', 'NY'),
                    "city": contractor.get('City', ''),
                    "certification": contractor.get('Certification_Type', 'SDVOB'),
                    "website": contractor.get('Website', ''),
                    "phone": contractor.get('Phone', '')
                }
            }

            lead_list.append(lead)

        # Push batch to Smartlead
        try:
            import requests

            response = requests.post(
                f"{agent.smartlead_base_url}/campaigns/{agent.smartlead_campaign_id}/leads",
                params={"api_key": agent.smartlead_api_key},
                json={
                    "lead_list": lead_list,
                    "settings": {
                        "ignore_global_block_list": False,
                        "ignore_unsubscribe_list": False,
                        "ignore_duplicate_leads_in_other_campaign": False
                    }
                },
                timeout=30
            )

            if response.status_code in [200, 201]:
                result = response.json()

                print(f"✅ Batch {batch_num} pushed successfully!")
                print(f"   Upload count: {result.get('upload_count', 0)}")
                print(f"   Total leads: {result.get('total_leads', 0)}")
                print(f"   Duplicates: {result.get('duplicate_count', 0)}")
                print(f"   Invalid emails: {result.get('invalid_email_count', 0)}")
                print(f"   Already in campaign: {result.get('already_added_to_campaign', 0)}")
                print(f"   Unsubscribed: {len(result.get('unsubscribed_leads', []))}")

                total_pushed += result.get('upload_count', 0)

            else:
                print(f"❌ Batch {batch_num} failed: {response.status_code}")
                print(f"   Response: {response.text[:200]}")
                total_failed += len(batch)

        except Exception as e:
            print(f"❌ Exception during batch {batch_num}: {str(e)}")
            total_failed += len(batch)

        # Rate limiting: Wait 2 seconds between batches
        if batch_num < len(batches):
            print("\n⏳ Waiting 2 seconds before next batch (rate limiting)...")
            time.sleep(2)

    # Summary
    print(f"\n{'='*80}")
    print(f"PUSH COMPLETE")
    print(f"{'='*80}\n")

    print(f"📊 Results:")
    print(f"   Total contractors processed: {len(valid_contractors)}")
    print(f"   Successfully pushed: {total_pushed}")
    print(f"   Failed: {total_failed}")
    print(f"   Success rate: {(total_pushed/len(valid_contractors)*100):.1f}%\n")

    print(f"📧 View leads in Smartlead:")
    print(f"   https://app.smartlead.ai/campaign/{agent.smartlead_campaign_id}/leads\n")

    print(f"{'='*80}\n")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Push contractor leads to Smartlead')
    parser.add_argument('--dry-run', action='store_true', help='Show what would be pushed without actually pushing')

    args = parser.parse_args()

    push_leads_to_smartlead(dry_run=args.dry_run)
