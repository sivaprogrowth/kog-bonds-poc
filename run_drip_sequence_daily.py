#!/usr/bin/env python3
"""
Daily Drip Sequence Automation
Runs every day at 9:00 AM EST to send scheduled emails

Author: ProGrowth Marketing
Date: February 2026
"""

import os
import sys
from datetime import datetime
from pathlib import Path

# Import the drip campaign agent
from drip_campaign_agent import DripCampaignAgent


def main():
    """Main daily automation execution"""

    print("=" * 80)
    print(f"KOG BONDS DAILY DRIP SEQUENCE CHECK - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

    # Initialize agent
    agent = DripCampaignAgent()

    # Check for contractors ready for next email
    ready_contractors = agent.check_sequence_schedule()

    if not ready_contractors:
        print("\n✅ No emails due today. All sequences on schedule.")
        return

    print(f"\n📧 Sending {len(ready_contractors)} scheduled emails...\n")

    # Send next email for each ready contractor
    results = []
    for contractor in ready_contractors:
        next_email_num = contractor.get('Last_Email_Sent', 0) + 1

        if next_email_num > 4:
            print(f"⚠️ {contractor['Company_Name']}: Sequence already complete")
            continue

        try:
            result = agent.send_sequence_email(contractor, next_email_num)
            results.append(result)

            # Log to file
            log_email_sent(contractor, next_email_num, result)

        except Exception as e:
            print(f"❌ Error sending email to {contractor['Company_Name']}: {e}")
            continue

    print("\n" + "=" * 80)
    print(f"✅ Daily sequence check complete!")
    print(f"   Emails sent: {len(results)}")
    print(f"   Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)


def log_email_sent(contractor: dict, email_number: int, result: dict):
    """Log email send to daily log file"""

    log_dir = Path(__file__).parent / "logs"
    log_dir.mkdir(exist_ok=True)

    log_file = log_dir / f"drip_sequence_{datetime.now().strftime('%Y-%m-%d')}.log"

    with open(log_file, 'a') as f:
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        f.write(f"[{timestamp}] Email {email_number} sent to {contractor['Company_Name']}\n")
        f.write(f"  Subject: {result['email_content']['subject']}\n")
        f.write(f"  Next due: {result['next_email_due']}\n")
        f.write(f"  Status: {result['sequence_status']}\n\n")


if __name__ == '__main__':
    main()
