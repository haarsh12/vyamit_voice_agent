"""Check if billing is enabled for the project."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.config.settings import get_settings
from google.cloud import billing_v1


def check_billing_status():
    """Check if project has billing enabled."""
    
    print("\n" + "="*70)
    print("GCP BILLING STATUS CHECK")
    print("="*70 + "\n")
    
    settings = get_settings()
    project_id = settings.google_cloud_project
    
    print(f"Project: {project_id}\n")
    
    try:
        # Initialize billing client
        client = billing_v1.CloudBillingClient()
        
        # Get project billing info
        project_name = f"projects/{project_id}"
        billing_info = client.get_project_billing_info(name=project_name)
        
        print("-"*70)
        print("BILLING INFORMATION:")
        print("-"*70 + "\n")
        
        print(f"Billing Account Name: {billing_info.billing_account_name}")
        print(f"Billing Enabled: {billing_info.billing_enabled}")
        
        if billing_info.billing_enabled:
            print(f"\n✓ BILLING IS ENABLED")
            print(f"  Account: {billing_info.billing_account_name}")
            print(f"\n  Your project can use:")
            print(f"    - Vertex AI")
            print(f"    - Paid GCP services")
            print(f"    - Your ₹27,730 credits")
            return True
        else:
            print(f"\n✗ BILLING IS NOT ENABLED")
            print(f"\n  To fix:")
            print(f"    1. Go to: https://console.cloud.google.com/billing")
            print(f"    2. Click 'My Projects' tab")
            print(f"    3. Click 'LINK A PROJECT'")
            print(f"    4. Select: {project_id}")
            print(f"    5. Link to your billing account (with ₹27,730 credits)")
            return False
        
    except Exception as e:
        error_str = str(e).lower()
        
        print("ERROR checking billing status:")
        print(f"  {e}\n")
        
        if "permission" in error_str or "forbidden" in error_str:
            print("  Issue: Permission denied")
            print("  Cause: Service account may not have billing permissions\n")
            print("  MANUAL CHECK REQUIRED:")
            print("    1. Go to: https://console.cloud.google.com/billing")
            print("    2. Check 'My Projects' tab")
            print(f"    3. Look for: {project_id}")
            print("    4. If not listed → Click 'LINK A PROJECT' and add it")
        else:
            print("  Try manual check:")
            print("    https://console.cloud.google.com/billing")
        
        return False


def main():
    result = check_billing_status()
    
    print("\n" + "="*70)
    print("RECOMMENDATION")
    print("="*70 + "\n")
    
    if result:
        print("Next step: Test Vertex AI again")
        print("  cd backend_app")
        print("  python test_vertex_direct.py")
    else:
        print("Next step: Link billing account to project")
        print("  1. Go to GCP Console Billing")
        print("  2. Link vyamit-ai-project to billing account")
        print("  3. Run this check again")
    
    print()


if __name__ == "__main__":
    main()
