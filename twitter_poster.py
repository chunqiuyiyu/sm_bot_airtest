"""
Twitter/X Poster - Simplified & Debuggable Version
Fixes: Import path, adds better error handling, simplifies logic
"""

import sys
import os
import time
import pyautogui

# FIX: Correct import path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from airtest.core.api import *
from airtest_helpers import AirtestHelper
import config
import browser_manager

# Initialize Airtest
auto_setup(__file__, devices=["Windows:///"])

def submit_tweet_when_ready(helper, timeout=45):
    """
    Retry submission until X enables posting.
    Returns True only after at least one submit attempt and success signal.
    """
    print("   Waiting for Post button to become active...")
    start = time.time()
    attempts = 0

    while time.time() - start < timeout:
        attempts += 1

        # Keep focus in composer before trying submit.
        if helper.safe_exists('tweet_text_area', timeout=1):
            helper.safe_touch('tweet_text_area', timeout=1)
        else:
            sw, sh = pyautogui.size()
            pyautogui.click(sw // 2, sh // 2)

        # Keyboard submit avoids false template matches (e.g. video play icon).
        pyautogui.hotkey('ctrl', 'enter')
        time.sleep(1.5)

        # Success signal 1: toast appears.
        if helper.safe_exists('toast_notification', timeout=1):
            return True

        # Success signal 2: compose appears closed (double-check to avoid one-off miss).
        if not helper.safe_exists('tweet_text_area', timeout=1):
            time.sleep(0.8)
            if not helper.safe_exists('tweet_text_area', timeout=1):
                return True

        if attempts % 2 == 0:
            print("   Post still disabled or media still processing, retrying...")
        time.sleep(1.2)

    return False

def verify_tweet_posted(helper):
    """
    Final verification after submit loop.
    """
    # Toast is the strongest signal when available.
    if helper.safe_exists('toast_notification', timeout=5):
        return True

    # If compose area is gone for consecutive checks, assume posted.
    if not helper.safe_exists('tweet_text_area', timeout=2):
        time.sleep(0.8)
        if not helper.safe_exists('tweet_text_area', timeout=2):
            return True

    return False

def run_twitter_bot():
    print("=" * 60)
    print("TWITTER/X POSTER (SIMPLIFIED VERSION)")
    print("=" * 60)
    
    helper = AirtestHelper('twitter', debug=True)
    TWITTER_URL = "https://x.com/home"

    try:
        # [Step 1] Open browser with URL
        print("\n[1/5] Opening AdsPower & navigating to Twitter...")
        print(f"   URL: {TWITTER_URL}")
        
        # Pass URL to open_browser for automatic navigation
        if not browser_manager.open_browser(config.TWITTER_PROFILE_ID, url=TWITTER_URL):
            raise Exception("Failed to open browser")
        
        print("   Waiting for Twitter to load...")
        helper.human_delay(8, 12)
        
        # [Step 2] Open composer
        print("\n[2/5] Opening tweet composer...")
        
        # Method 1: Try clicking the compose button
        if helper.safe_exists('tweet_compose_button', timeout=5):
            print("   Found compose button, clicking...")
            helper.safe_touch('tweet_compose_button')
            helper.human_delay(2, 3)
        else:
            # Method 2: Use keyboard shortcut
            print("   Compose button not found, using 'N' shortcut...")
            pyautogui.press('n')
            helper.human_delay(2, 3)
        
        # [Step 3] Enter tweet text
        print(f"\n[3/5] Entering tweet text...")
        print(f"   Text: {config.TWITTER_CAPTION[:100]}...")
        
        # Try to click text area to ensure focus
        if helper.safe_exists('tweet_text_area', timeout=5):
            print("   Found text area, clicking to focus...")
            helper.safe_touch('tweet_text_area')
            time.sleep(1)
        
        # Paste the text (handles emojis and special characters)
        print("   Pasting text...")
        helper.paste_text(config.TWITTER_CAPTION)
        helper.human_delay(2, 3)
        
        # [Step 4] Upload media (if provided)
        if hasattr(config, 'TWITTER_MEDIA_PATH') and config.TWITTER_MEDIA_PATH:
            print(f"\n[4/5] Uploading media...")
            print(f"   File: {config.TWITTER_MEDIA_PATH}")
            
            # Look for media upload button
            if helper.safe_exists('file_input', timeout=5):
                print("   Found media button, uploading...")
                if helper.upload_file(config.TWITTER_MEDIA_PATH, 'file_input', method="pyautogui"):
                    print("   Waiting for media to upload...")
                    helper.human_delay(5, 7)
                else:
                    print("   [WARN] Media upload failed, continuing without media...")
            else:
                print("   [WARN] Media button not found, skipping media upload...")
        else:
            print("\n[4/5] No media to upload (TWITTER_MEDIA_PATH not set)")
        
        # [Step 5] Post the tweet
        print("\n[5/5] Posting tweet...")

        if not submit_tweet_when_ready(helper, timeout=45):
            raise Exception("Tweet was not submitted (Post remained disabled or processing too long)")
        
        # [Step 6] Verify success
        print("\nVerifying publication...")
        helper.human_delay(3, 5)

        if verify_tweet_posted(helper):
            print("\n[OK] SUCCESS: Tweet posted!")
        else:
            print("\n[WARN] WARNING: Could not verify publication")
            print("   Compose window may still be open - please check manually")
            helper.error_screenshot('twitter_verification_uncertain')

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        helper.error_screenshot("twitter_error")
        raise

    finally:
        browser_manager.return_to_profile_home(config.TWITTER_PROFILE_ID)
        browser_manager.close_browser(config.TWITTER_PROFILE_ID)


if __name__ == "__main__":
    run_twitter_bot()


    