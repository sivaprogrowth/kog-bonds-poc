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
