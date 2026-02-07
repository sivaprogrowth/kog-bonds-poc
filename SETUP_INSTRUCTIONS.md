# KOG Bonds POC - Setup Instructions

## API Keys Required

### 1. Firecrawl API Key
**Get it here:** https://firecrawl.dev

1. Sign up for Firecrawl account
2. Go to Dashboard → API Keys
3. Copy your API key (starts with `fc-`)
4. Free tier: 500 credits (enough for POC)
5. Paid tier: $49/month for production

### 2. Anthropic API Key
**Get it here:** https://console.anthropic.com

1. Sign up for Anthropic account
2. Go to Settings → API Keys
3. Create new key
4. Copy key (starts with `sk-ant-`)
5. Add credits: $5-10 minimum (POC will use ~$30-60)

### 3. Google Sheets Credentials
**Setup Google Cloud:**

1. Go to https://console.cloud.google.com
2. Create new project: "KOG-Bonds-POC"
3. Enable APIs:
   - Google Sheets API
   - Google Drive API
4. Create Service Account:
   - IAM & Admin → Service Accounts
   - Create Service Account
   - Name: "kog-poc-agent"
   - Grant role: "Editor"
5. Create Key:
   - Click on service account
   - Keys → Add Key → Create New Key
   - Choose JSON
   - Download file
6. Save to: `/Users/sivam1mac/service_account_credentials.json`

---

## Quick Setup Commands

```bash
# 1. Navigate to project
cd /Users/sivam1mac/Projects/kog-bonds-poc

# 2. Create .env file
cp .env.template .env

# 3. Edit .env file
nano .env
```

**In nano editor, add your keys:**
```
FIRECRAWL_API_KEY=fc-your-actual-key-here
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
GOOGLE_SHEETS_CREDENTIALS_PATH=/Users/sivam1mac/service_account_credentials.json
```

**Save:** Press `Ctrl+X`, then `Y`, then `Enter`

---

## Verify Setup

```bash
python3 verify_setup.py
```

**Expected output:**
```
1. Checking required files...
   ✅ Found: config.json
   ✅ Found: enrichment_templates.json
   ✅ Found: email_templates.json
   ✅ Found: .env

2. Checking dependencies...
   ✅ firecrawl
   ✅ anthropic
   ✅ gspread
   ✅ google.oauth2
   ✅ pandas
   ✅ dotenv
   ✅ bs4

3. Checking environment variables...
   ✅ FIRECRAWL_API_KEY: Configured
   ✅ ANTHROPIC_API_KEY: Configured
   ✅ GOOGLE_SHEETS_CREDENTIALS_PATH: Configured

4. Checking Google Sheets access...
   ✅ Credentials file exists
   ✅ Successfully authenticated with Google Sheets

5. Checking source files...
   ⚠️  Not found: [HTML files]
   💡 Source files not critical - agent will use Firecrawl search

✅ All checks passed! Ready to run POC.
```

If you see errors, fix them before proceeding.

---

## Troubleshooting Setup

### "FIRECRAWL_API_KEY not found"
- Check you copied the key correctly (no extra spaces)
- Ensure key starts with `fc-`
- Verify .env file is in project root

### "ANTHROPIC_API_KEY not found"
- Check you copied the key correctly
- Ensure key starts with `sk-ant-`
- Verify you have credits in your Anthropic account

### "Google Sheets authentication failed"
- Verify credentials JSON file path is correct
- Check file exists: `ls -la /Users/sivam1mac/service_account_credentials.json`
- Ensure APIs are enabled in Google Cloud Console
- Check service account has proper permissions

### Dependencies missing
```bash
pip3 install firecrawl-py anthropic gspread google-auth pandas python-dotenv beautifulsoup4 lxml
```
