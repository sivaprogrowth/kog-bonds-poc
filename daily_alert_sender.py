#!/usr/bin/env python3
"""
Daily Summary Report Generator
Sends campaign stats to siva@progrowth.services via Gmail MCP

Author: ProGrowth Marketing
Date: February 2026
"""

import os
import sys
import json
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Load environment
load_dotenv()

# Add project directory to path
sys.path.insert(0, str(Path(__file__).parent))

from drip_campaign_agent import DripCampaignAgent


def generate_daily_summary():
    """Generate and send daily campaign summary"""

    print("\n" + "=" * 80)
    print("📊 KOG BONDS - DAILY CAMPAIGN SUMMARY GENERATOR")
    print("=" * 80 + "\n")

    try:
        # Initialize agent
        agent = DripCampaignAgent()
        alert_email = os.getenv('GMAIL_ALERT_EMAIL', 'siva@progrowth.services')

        # Get campaign stats from Google Sheet
        print("📥 Fetching contractors from Google Sheet...")
        all_contractors = agent._get_contractors_from_sheet()

        if not all_contractors:
            print("⚠️  No contractors found in Google Sheet")
            return False

        # Calculate statistics
        total_contractors = len(all_contractors)
        enriched = len([c for c in all_contractors if c.get('Enrichment_Status') in ['Enriched', 'Partially Enriched']])
        emails_sent = len([c for c in all_contractors if c.get('Email_Sent') == 'TRUE'])
        responses = len([c for c in all_contractors if c.get('Response_Received') == 'Yes'])
        active_sequences = len([c for c in all_contractors if c.get('Sequence_Status', '').lower() not in ['paused', 'completed', '']])

        response_rate = (responses / emails_sent * 100) if emails_sent > 0 else 0
        enrichment_rate = (enriched / total_contractors * 100) if total_contractors > 0 else 0

        print(f"✅ Analyzed {total_contractors} contractors")

        # Tier breakdown
        tier_1 = [c for c in all_contractors if 'Tier 1' in c.get('Tier_Classification', '')]
        tier_2 = [c for c in all_contractors if 'Tier 2' in c.get('Tier_Classification', '')]
        tier_3 = [c for c in all_contractors if 'Tier 3' in c.get('Tier_Classification', '')]

        tier_1_responses = len([c for c in tier_1 if c.get('Response_Received') == 'Yes'])
        tier_2_responses = len([c for c in tier_2 if c.get('Response_Received') == 'Yes'])
        tier_3_responses = len([c for c in tier_3 if c.get('Response_Received') == 'Yes'])

        # Build email content
        subject = f"📊 KOG Bonds - Daily Campaign Summary - {datetime.now().strftime('%b %d, %Y')}"

        body = f"""
Good morning!

Here's your daily KOG Bonds campaign summary for {datetime.now().strftime('%A, %B %d, %Y')}:

═══════════════════════════════════════
CAMPAIGN OVERVIEW
═══════════════════════════════════════

Total Contractors: {total_contractors}
├─ Enriched: {enriched} ({enrichment_rate:.1f}%)
├─ Emails Sent: {emails_sent}
├─ Responses Received: {responses}
└─ Active Sequences: {active_sequences}

📈 Response Rate: {response_rate:.1f}%

═══════════════════════════════════════
BREAKDOWN BY TIER
═══════════════════════════════════════

Tier 1 (High Value): {len(tier_1)} contractors
  └─ Responses: {tier_1_responses} ({(tier_1_responses/len(tier_1)*100) if tier_1 else 0:.1f}%)

Tier 2 (Medium Value): {len(tier_2)} contractors
  └─ Responses: {tier_2_responses} ({(tier_2_responses/len(tier_2)*100) if tier_2 else 0:.1f}%)

Tier 3 (Standard): {len(tier_3)} contractors
  └─ Responses: {tier_3_responses} ({(tier_3_responses/len(tier_3)*100) if tier_3 else 0:.1f}%)

═══════════════════════════════════════
QUICK LINKS
═══════════════════════════════════════

📊 Google Sheet: https://docs.google.com/spreadsheets/d/1-YNDOL-fRjlVZvAIpr-eMn7LVK2QtkIEqE141avzMBc/edit

📧 Smartlead Campaign: https://app.smartlead.ai/campaign/{agent.smartlead_campaign_id}

═══════════════════════════════════════

Have a great day!

---
Automated report from KOG Bonds Agent
Generated at {datetime.now().strftime('%I:%M %p %Z')}
"""

        # Display report
        print("\n" + "=" * 80)
        print(f"📧 DAILY REPORT PREPARED")
        print("=" * 80)
        print(f"To: {alert_email}")
        print(f"Subject: {subject}")
        print("=" * 80 + "\n")
        print(body)
        print("\n" + "=" * 80 + "\n")

        # Save report to file
        reports_dir = Path(__file__).parent / "reports"
        reports_dir.mkdir(exist_ok=True)

        report_file = reports_dir / f"daily_summary_{datetime.now().strftime('%Y-%m-%d')}.txt"
        with open(report_file, 'w') as f:
            f.write(f"Subject: {subject}\n\n")
            f.write(body)

        print(f"✅ Report saved to: {report_file}")

        # TODO: Send via Gmail MCP (will be implemented via tool call)
        # This will be called by Claude during execution:
        # result = mcp__gmail_work__send_email(
        #     to=[alert_email],
        #     subject=subject,
        #     body=body
        # )

        print("\n✅ Daily summary report ready to send via Gmail MCP")
        return True

    except Exception as e:
        print(f"\n❌ Error generating daily summary: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = generate_daily_summary()
    sys.exit(0 if success else 1)
