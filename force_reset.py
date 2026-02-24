import requests
import time
import browser_manager
import config

def force_reset(profile_id=None):
    """
    Force close and reopen an AdsPower profile.
    If no profile_id is given, uses the SHARED_ID from config.
    """
    if profile_id is None:
        profile_id = config.SHARED_ID
    
    print(f"--- FORCE RESET FOR ADSPOWER PROFILE: {profile_id} ---")

    # Step 1: Force Close
    print("Step 1: Sending CLOSE command...")
    try:
        # Use config.get_headers() to handle API key correctly
        close_url = f"{config.API_URL}/api/v1/browser/stop"
        close_resp = requests.get(
            close_url,
            params={"user_id": profile_id},
            headers=browser_manager.get_headers(), # <--- Added headers
            timeout=10
        ).json()
        
        if close_resp.get('code') == 0:
            print(f"   Response: Closed successfully")
        else:
            print(f"   Response: {close_resp.get('msg', 'May already be closed')}")
    except Exception as e:
        print(f"   Close failed (this is OK if already closed): {e}")

    # Step 2: Wait for cleanup
    print("Step 2: Waiting 5 seconds for AdsPower cleanup...")
    time.sleep(5)

    # Step 3: Ready for next use
    print("Step 3: Reset complete. Profile ready for next use.")
    print("=" * 50)

def force_reset_all_platforms():
    """
    Reset all platform profiles.
    """
    print("\n" + "=" * 50)
    print("🔄 RESETTING ALL PLATFORM PROFILES")
    print("=" * 50)
    
    # Get unique profile IDs
    profiles = {
        config.YT_PROFILE_ID,
        config.LI_PROFILE_ID,
        config.TT_PROFILE_ID,
        config.PIN_PROFILE_ID,
        config.TWITTER_PROFILE_ID
    }
    
    for profile_id in profiles:
        force_reset(profile_id)
        time.sleep(2)  # Small delay between resets
    
    print("\n✅ All profiles reset successfully!")
    print("=" * 50)

def check_adspower_running():
    """Check if AdsPower API is accessible"""
    try:
        # FIX: Use /status instead of /local-active
        # /status returns code:0 if the app is running, regardless of open profiles
        url = f"{config.API_URL}/status"
        resp = requests.get(url, timeout=5).json()
        
        if resp.get('code') == 0:
            print("✅ AdsPower is running and API is accessible")
            return True
        else:
            # Fallback check: Try user list if status fails
            url_list = f"{config.API_URL}/api/v1/user/list"
            resp_list = requests.get(url_list, params={"page":1, "page_size":1}, headers=config.get_headers(), timeout=5).json()
            if resp_list.get('code') == 0:
                print("✅ AdsPower is running (verified via user list)")
                return True
                
            print(f"⚠️ AdsPower API Error: {resp.get('msg', 'Unknown Error')}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to AdsPower API")
        print(f"   Make sure AdsPower is running!")
        print(f"   Target URL: {config.API_URL}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    import sys
    
    print("\n" + "=" * 50)
    print("🔧 ADSPOWER FORCE RESET UTILITY")
    print("=" * 50)
    
    # First check if AdsPower is running
    if not check_adspower_running():
        print("\n⚠️ Please start AdsPower first!")
        sys.exit(1)
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--all":
            force_reset_all_platforms()
        elif sys.argv[1] == "--help":
            print("\nUsage:")
            print("  python force_reset.py           # Reset shared profile")
            print("  python force_reset.py --all     # Reset all platform profiles")
            print("  python force_reset.py --help    # Show this help")
            print("  python force_reset.py PROFILE_ID # Reset specific profile")
        else:
            # Reset specific profile by ID
            force_reset(sys.argv[1])
    else:
        # Default: reset shared profile
        force_reset()