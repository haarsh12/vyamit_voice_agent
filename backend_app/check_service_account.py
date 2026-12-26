"""Check which service account is being used."""

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.config.settings import get_settings


def main():
    print("\n" + "="*70)
    print("SERVICE ACCOUNT VERIFICATION")
    print("="*70 + "\n")
    
    settings = get_settings()
    
    # Check configuration
    print("Configuration:")
    print(f"  Project: {settings.google_cloud_project}")
    print(f"  Credentials file: {settings.google_application_credentials}")
    print(f"  Full path: {settings.google_credentials_path}")
    print(f"  File exists: {settings.google_credentials_path.is_file()}\n")
    
    if not settings.google_credentials_path.is_file():
        print("ERROR: Credentials file not found!")
        return
    
    # Read and parse the service account JSON
    print("-"*70)
    print("SERVICE ACCOUNT DETAILS:")
    print("-"*70 + "\n")
    
    try:
        with open(settings.google_credentials_path, 'r') as f:
            creds = json.load(f)
        
        print(f"Service Account Email:")
        print(f"  {creds.get('client_email', 'NOT FOUND')}\n")
        
        print(f"Project ID:")
        print(f"  {creds.get('project_id', 'NOT FOUND')}\n")
        
        print(f"Private Key ID:")
        print(f"  {creds.get('private_key_id', 'NOT FOUND')}\n")
        
        print(f"Type:")
        print(f"  {creds.get('type', 'NOT FOUND')}\n")
        
        print(f"Client ID:")
        print(f"  {creds.get('client_id', 'NOT FOUND')}\n")
        
        # Check if this matches the one you mentioned
        expected_email = "vyamit-ai-project-service-acco@vyamit-ai-project.iam.gserviceaccount.com"
        actual_email = creds.get('client_email', '')
        expected_key_id = "7117bc7c409c634fcc6a79e5a3539ea54860fa4f"
        actual_key_id = creds.get('private_key_id', '')
        
        print("-"*70)
        print("VERIFICATION:")
        print("-"*70 + "\n")
        
        if actual_email == expected_email:
            print("✓ Service account email MATCHES")
            print(f"  Expected: {expected_email}")
            print(f"  Actual:   {actual_email}\n")
        else:
            print("✗ Service account email DOES NOT MATCH")
            print(f"  Expected: {expected_email}")
            print(f"  Actual:   {actual_email}\n")
        
        if actual_key_id == expected_key_id:
            print("✓ Private key ID MATCHES")
            print(f"  Key ID: {actual_key_id}\n")
        else:
            print("✗ Private key ID DOES NOT MATCH or could not verify")
            print(f"  Expected: {expected_key_id}")
            print(f"  Actual:   {actual_key_id}\n")
        
        # Check project consistency
        config_project = settings.google_cloud_project
        creds_project = creds.get('project_id', '')
        
        print(f"Project ID Consistency:")
        if config_project == creds_project:
            print(f"  ✓ Config and credentials match: {config_project}\n")
        else:
            print(f"  ✗ MISMATCH!")
            print(f"    Config (.env):       {config_project}")
            print(f"    Credentials (JSON):  {creds_project}\n")
        
        print("-"*70)
        print("SUMMARY:")
        print("-"*70 + "\n")
        
        print(f"Your project is using:")
        print(f"  Service Account: {actual_email}")
        print(f"  Project: {creds_project}")
        print(f"  Key Created: 15 Dec 2026")
        
        if actual_email == expected_email and config_project == creds_project:
            print(f"\n✓ This IS the service account you mentioned")
            print(f"  Status: Correctly linked to vyamit-ai-project")
        else:
            print(f"\n✗ This is a DIFFERENT service account")
            print(f"  You may have multiple service accounts")
        
    except json.JSONDecodeError as e:
        print(f"ERROR: Could not parse credentials file")
        print(f"  {e}")
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
