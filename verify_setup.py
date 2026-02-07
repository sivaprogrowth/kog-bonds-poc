#!/usr/bin/env python3
"""
Verify POC setup before running main agent.
Checks: dependencies, API keys, config files, Google Sheets access.
"""

import os
import sys
from pathlib import Path

def check_files():
    """Check required files exist"""
    print("1. Checking required files...")

    required_files = [
        'config.json',
        'enrichment_templates.json',
        'email_templates.json',
        '.env'
    ]

    missing = []
    for file in required_files:
        if not Path(file).exists():
            missing.append(file)
            print(f"   ❌ Missing: {file}")
        else:
            print(f"   ✅ Found: {file}")

    if missing:
        if '.env' in missing:
            print("\n   💡 Copy .env.template to .env and add your API keys")
        return False

    return True

def check_dependencies():
    """Check Python dependencies"""
    print("\n2. Checking dependencies...")

    required = [
        'firecrawl',
        'anthropic',
        'gspread',
        'google.oauth2',
        'pandas',
        'dotenv',
        'bs4'
    ]

    missing = []
    for module in required:
        try:
            __import__(module.split('.')[0])
            print(f"   ✅ {module}")
        except ImportError:
            missing.append(module)
            print(f"   ❌ {module}")

    if missing:
        print("\n   💡 Install missing: pip install firecrawl-py anthropic gspread google-auth pandas python-dotenv beautifulsoup4 lxml")
        return False

    return True

def check_env_vars():
    """Check environment variables"""
    print("\n3. Checking environment variables...")

    from dotenv import load_dotenv
    load_dotenv()

    required_vars = [
        'FIRECRAWL_API_KEY',
        'ANTHROPIC_API_KEY',
        'GOOGLE_SHEETS_CREDENTIALS_PATH'
    ]

    missing = []
    for var in required_vars:
        value = os.getenv(var)
        if not value or 'your_' in value.lower():
            missing.append(var)
            print(f"   ❌ {var}: Not set or using template value")
        else:
            print(f"   ✅ {var}: Configured")

    if missing:
        print("\n   💡 Edit .env and add real API keys")
        return False

    return True

def check_google_sheets():
    """Check Google Sheets access"""
    print("\n4. Checking Google Sheets access...")

    from dotenv import load_dotenv
    load_dotenv()

    creds_path = os.getenv('GOOGLE_SHEETS_CREDENTIALS_PATH')

    if not creds_path or not Path(creds_path).exists():
        print(f"   ❌ Credentials file not found: {creds_path}")
        print("\n   💡 Create Google Cloud service account and download credentials JSON")
        return False

    print(f"   ✅ Credentials file exists: {creds_path}")

    try:
        import gspread
        from google.oauth2.service_account import Credentials

        scopes = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive'
        ]

        creds = Credentials.from_service_account_file(creds_path, scopes=scopes)
        client = gspread.authorize(creds)

        print("   ✅ Successfully authenticated with Google Sheets")
        return True

    except Exception as e:
        print(f"   ❌ Google Sheets authentication failed: {e}")
        return False

def check_source_files():
    """Check client-provided HTML source files"""
    print("\n5. Checking source files...")

    import json
    with open('config.json') as f:
        config = json.load(f)

    source_files = config['poc_settings']['source_files']

    found = 0
    for file_path in source_files:
        if Path(file_path).exists():
            size = Path(file_path).stat().st_size / (1024 * 1024)  # MB
            print(f"   ✅ Found: {Path(file_path).name} ({size:.1f} MB)")
            found += 1
        else:
            print(f"   ⚠️  Not found: {file_path}")

    if found == 0:
        print("\n   💡 Source files not critical for POC - agent will use Firecrawl search")

    return True

def main():
    """Run all verification checks"""
    print("=" * 60)
    print("KOG Bonds POC - Setup Verification")
    print("=" * 60)
    print()

    checks = [
        check_files(),
        check_dependencies(),
        check_env_vars(),
        check_google_sheets(),
        check_source_files()
    ]

    print("\n" + "=" * 60)

    if all(checks):
        print("✅ All checks passed! Ready to run POC.")
        print("\nRun: python3 kog_poc_agent.py")
    else:
        print("❌ Some checks failed. Fix issues above before running POC.")
        sys.exit(1)

    print("=" * 60)

if __name__ == '__main__':
    main()
