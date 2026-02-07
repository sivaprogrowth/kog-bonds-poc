# KOG Bonds POC - Quick Start Guide

Get the POC running in 10 minutes.

## Step 1: Set Up Environment (5 min)

1. **Copy environment template:**
```bash
cd /Users/sivam1mac/Projects/kog-bonds-poc
cp .env.template .env
```

2. **Add API keys to .env:**
```bash
nano .env
```

Required keys:
- `FIRECRAWL_API_KEY` - Get from https://firecrawl.dev
- `ANTHROPIC_API_KEY` - Get from https://console.anthropic.com
- `GOOGLE_SHEETS_CREDENTIALS_PATH` - Path to service account JSON

3. **Save and exit** (Ctrl+X, Y, Enter)

## Step 2: Verify Setup (2 min)

```bash
python3 verify_setup.py
```

This checks:
- ✅ All files present
- ✅ Dependencies installed
- ✅ API keys configured
- ✅ Google Sheets access
- ✅ Source files (optional)

**Expected output:** "All checks passed! Ready to run POC."

## Step 3: Run POC (1-2 hours automated)

```bash
python3 kog_poc_agent.py
```

**What happens:**
1. Creates Google Sheet "KOG POC Contractors"
2. Scrapes 50 contractors from MWBE/SDVOB databases
3. Enriches all contractors with AI (profiles, contacts, scores)
4. Generates personalized email campaigns
5. Analyzes simulated responses
6. Creates executive report

**Time:** 1-2 hours (mostly API calls, fully automated)

## Step 4: Review Results (10 min)

1. **Open Google Sheet:**
   - Name: "KOG POC Contractors"
   - URL: Will be printed in output

2. **Review Executive Report:**
   - File: `POC_Report_YYYYMMDD_HHMMSS.txt`
   - Contains: Metrics, analysis, production roadmap

3. **Check Cache:**
   - File: `processed_contractors.json`
   - Contains: All enriched contractor data

## Troubleshooting

### "FIRECRAWL_API_KEY not found"
- Edit `.env` and add real API key from Firecrawl

### "ANTHROPIC_API_KEY not found"
- Edit `.env` and add real API key from Anthropic

### "Google Sheets authentication failed"
1. Go to https://console.cloud.google.com
2. Create project
3. Enable Google Sheets API + Drive API
4. Create Service Account
5. Download credentials JSON
6. Update path in `.env`

### "No contractors scraped"
- Check Firecrawl API key is valid
- Verify internet connection
- Check rate limits

### "Enrichment failed"
- Check Claude API key is valid
- Verify sufficient API credits
- Check rate limits

## Resume Interrupted POC

If POC is interrupted:
```bash
python3 kog_poc_agent.py
```

It will automatically resume from last checkpoint saved in `processed_contractors.json`.

## Files Created

After successful run:
- `processed_contractors.json` - Enriched contractor data cache
- `POC_Report_YYYYMMDD_HHMMSS.txt` - Executive report
- `logs/` - Execution logs (if enabled)
- Google Sheet "KOG POC Contractors" - Live database

## Next Steps

After POC completion:

1. **Review Results** - Check Google Sheet and report
2. **Prepare Demo** - Use `README.md` demo script
3. **Present to KOG** - 25-30 min presentation
4. **Discuss Production** - Review roadmap and pricing

## Support

Issues? Contact:
- **Email:** siva@progrowth.services
- **Company:** ProGrowth Marketing

## Production Deployment

Once POC approved, production includes:
- Scale to 2,000+ contractors (all 50 states)
- SendGrid professional email delivery
- Real-time response monitoring via Gmail MCP
- CRM integration
- Expected: 100+ responses/month, 5-10 deals/month
- Cost: $220-320/month operational
