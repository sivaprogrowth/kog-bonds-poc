#!/bin/bash
# KOG Bonds POC - Easy Launcher

echo "========================================"
echo "KOG Bonds POC - Starting..."
echo "========================================"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env file not found!"
    echo "📝 Creating from template..."
    cp .env.template .env
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your API keys"
    echo "   Run: nano .env"
    echo ""
    exit 1
fi

# Run verification
echo "Step 1: Verifying setup..."
python3 verify_setup.py

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Setup verification failed. Fix issues above."
    exit 1
fi

echo ""
echo "========================================"
echo "Step 2: Running POC Agent..."
echo "========================================"
echo ""
echo "This will take 1-2 hours. Progress will be shown below."
echo "You can stop anytime with Ctrl+C (progress is saved)."
echo ""
read -p "Press Enter to continue or Ctrl+C to cancel..."
echo ""

# Run the POC
python3 kog_poc_agent.py

echo ""
echo "========================================"
echo "POC Complete!"
echo "========================================"
echo ""
echo "📊 Check results:"
echo "   1. Google Sheet: 'KOG POC Contractors'"
echo "   2. Report: POC_Report_*.txt"
echo "   3. Cache: processed_contractors.json"
echo ""
echo "📧 Next: Prepare demo for KOG International"
echo ""
