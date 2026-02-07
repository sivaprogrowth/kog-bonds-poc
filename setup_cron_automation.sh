#!/bin/bash
# Setup Cron Automation for KOG Bonds Agent
#
# This script configures automated tasks:
# 1. Response polling every 6 hours (6 AM, 12 PM, 6 PM, 12 AM)
# 2. Daily summary report at 8 AM
#
# Author: ProGrowth Marketing
# Date: February 2026

set -e

PROJECT_DIR="/Users/sivam1mac/Projects/kog-bonds-poc"
LOGS_DIR="$PROJECT_DIR/logs"
PYTHON_PATH=$(which python3)

echo "=========================================="
echo "KOG Bonds Agent - Cron Automation Setup"
echo "=========================================="
echo ""

# Create logs directory
echo "📁 Creating logs directory..."
mkdir -p "$LOGS_DIR"
echo "✅ Logs directory: $LOGS_DIR"
echo ""

# Create cron entries
echo "📝 Preparing cron entries..."
echo ""

CRON_FILE="/tmp/kog_bonds_cron.txt"

cat > "$CRON_FILE" << EOF
# KOG Bonds Agent - Automated Tasks
# Generated: $(date)

# Response polling every 6 hours (6 AM, 12 PM, 6 PM, 12 AM)
0 6,12,18,0 * * * cd $PROJECT_DIR && $PYTHON_PATH -c "from drip_campaign_agent import DripCampaignAgent; DripCampaignAgent().check_for_responses_via_polling()" >> $LOGS_DIR/response_checks.log 2>&1

# Daily summary report at 8 AM
0 8 * * * cd $PROJECT_DIR && $PYTHON_PATH daily_alert_sender.py >> $LOGS_DIR/daily_reports.log 2>&1

EOF

echo "📄 Cron configuration:"
echo "----------------------------------------"
cat "$CRON_FILE"
echo "----------------------------------------"
echo ""

# Ask user to confirm
echo "⚠️  IMPORTANT: Review the cron entries above."
echo ""
echo "To install these cron jobs, run:"
echo "  crontab $CRON_FILE"
echo ""
echo "To view current cron jobs:"
echo "  crontab -l"
echo ""
echo "To edit cron jobs:"
echo "  crontab -e"
echo ""

# Create verification script
VERIFY_SCRIPT="$PROJECT_DIR/verify_cron_setup.sh"

cat > "$VERIFY_SCRIPT" << 'EOF'
#!/bin/bash
# Verify KOG Bonds Agent cron automation

echo "=========================================="
echo "KOG Bonds Agent - Cron Verification"
echo "=========================================="
echo ""

echo "📋 Current cron jobs:"
crontab -l | grep -i "kog\|response\|daily" || echo "No KOG-related cron jobs found"
echo ""

echo "📁 Log files:"
ls -lh /Users/sivam1mac/Projects/kog-bonds-poc/logs/ 2>/dev/null || echo "No logs directory found"
echo ""

echo "🔍 Recent response checks:"
tail -n 20 /Users/sivam1mac/Projects/kog-bonds-poc/logs/response_checks.log 2>/dev/null || echo "No response check logs yet"
echo ""

echo "📊 Recent daily reports:"
tail -n 20 /Users/sivam1mac/Projects/kog-bonds-poc/logs/daily_reports.log 2>/dev/null || echo "No daily report logs yet"
echo ""

echo "✅ Verification complete!"
EOF

chmod +x "$VERIFY_SCRIPT"

echo "✅ Setup complete!"
echo ""
echo "📋 Next steps:"
echo "  1. Install cron jobs: crontab $CRON_FILE"
echo "  2. Verify setup: ./verify_cron_setup.sh"
echo "  3. Monitor logs: tail -f $LOGS_DIR/response_checks.log"
echo ""
echo "📚 Quick Reference:"
echo "  - Response checks: Every 6 hours (6 AM, 12 PM, 6 PM, 12 AM)"
echo "  - Daily reports: 8 AM every day"
echo "  - Logs location: $LOGS_DIR"
echo ""
