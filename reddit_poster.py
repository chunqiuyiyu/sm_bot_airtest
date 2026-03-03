"""
Reddit Poster - Airtest Version
Posts to Reddit (text or link) using AdsPower browser + Airtest.
"""

import sys
import os
import time
import pyautogui

try:
    import pyperclip
    HAS_CLIPBOARD = True
except ImportError:
    HAS_CLIPBOARD = False

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'utils'))
import config
import browser_manager
from airtest.core.api import *
from airtest_helpers import AirtestHelper

auto_setup(__file__, devices=["Windows:///"])

REDDIT_SUBMIT_URL = "https://www.reddit.com/r/{}/submit"


def run_reddit_bot():
    print("=" * 60)
    print("REDDIT POSTER (Airtest)")
    print("=" * 60)
    print("[INFO] Bot will open/focus AdsPower profile browser.")
    print(f"[INFO] Subreddit: r/{config.REDDIT_SUBREDDIT} | Type: {config.REDDIT_POST_TYPE}")
    print("=" * 60)

    if not HAS_CLIPBOARD:
        print("[WARN] 'pyperclip' not installed. Emojis/special chars may fail.")

    for i in range(5, 0, -1):
        print(f"Starting in {i}...")
        time.sleep(1)

    helper = AirtestHelper("reddit", debug=True)
    submit_url = REDDIT_SUBMIT_URL.format(config.REDDIT_SUBREDDIT)

    try:
        # [Step 1] Open AdsPower profile and go to Reddit submit page
        print("\n[1/5] Opening AdsPower profile and navigating to Reddit...")
        if not browser_manager.open_browser(config.REDDIT_PROFILE_ID, url=submit_url):
            raise Exception("Failed to open/focus AdsPower browser")
        helper.human_delay(5, 8)

        sw, sh = pyautogui.size()
        pyautogui.click(sw // 2, sh // 2)
        time.sleep(0.5)

        # If we landed on home or login, try "Create Post" then we might need to select community
        if helper.safe_exists("create_post_button", timeout=5):
            print("      Clicking 'Create Post'...")
            helper.safe_touch("create_post_button", timeout=5)
            helper.human_delay(3, 5)
            if helper.safe_exists("community_search", timeout=3):
                if helper.safe_touch("community_search", timeout=3):
                    helper.human_delay(1, 2)
                    helper.paste_text(config.REDDIT_SUBREDDIT)
                    helper.human_delay(2, 3)
                    if helper.safe_exists("community_option", timeout=3):
                        helper.safe_touch("community_option", timeout=2)

        helper.human_delay(2, 4)

        # [Step 2] Select post type (Link vs Text) if needed
        if config.REDDIT_POST_TYPE == "link":
            if helper.safe_exists("post_type_link", timeout=3):
                helper.safe_touch("post_type_link", timeout=2)
                helper.human_delay(1, 2)

        # [Step 3] Fill title
        print("\n[2/5] Entering title...")
        if helper.safe_touch("title_input", timeout=10):
            helper.human_delay(0.5, 1)
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.2)
            pyautogui.press("backspace")
            time.sleep(0.2)
            helper.paste_text(config.REDDIT_TITLE)
            helper.human_delay(1, 2)
        else:
            print("      [WARN] Title input not found by template; trying Tab + type...")
            pyautogui.press("tab")
            time.sleep(0.3)
            helper.paste_text(config.REDDIT_TITLE)
            helper.human_delay(1, 2)

        # [Step 4] Fill body (text) or URL (link)
        print("\n[3/5] Entering content...")
        if config.REDDIT_POST_TYPE == "link":
            if helper.safe_touch("url_input", timeout=8):
                helper.human_delay(0.5, 1)
                pyautogui.hotkey("ctrl", "a")
                time.sleep(0.2)
                pyautogui.press("backspace")
                helper.paste_text(config.REDDIT_LINK)
            else:
                pyautogui.press("tab")
                time.sleep(0.3)
                helper.paste_text(config.REDDIT_LINK)
        else:
            if helper.safe_touch("body_input", timeout=8):
                helper.human_delay(0.5, 1)
                pyautogui.hotkey("ctrl", "a")
                time.sleep(0.2)
                pyautogui.press("backspace")
                helper.paste_text(config.REDDIT_BODY)
            else:
                pyautogui.press("tab")
                time.sleep(0.3)
                helper.paste_text(config.REDDIT_BODY)
        helper.human_delay(2, 3)

        # [Step 5] Click Submit / Post
        print("\n[4/5] Looking for Submit button...")
        found = helper.safe_touch("submit_button", timeout=10)
        if not found:
            for _ in range(5):
                pyautogui.press("pgdn")
                time.sleep(0.8)
                if helper.safe_touch("submit_button", timeout=2):
                    found = True
                    break
        if not found:
            pyautogui.hotkey("ctrl", "end")
            time.sleep(0.5)
            found = helper.safe_touch("submit_button", timeout=5)
        if not found:
            raise Exception("Could not find Submit button")

        print("      Clicked Submit.")
        helper.human_delay(4, 6)

        # [Step 6] Handle "Post" confirmation if present (e.g. "Post" in modal)
        if helper.safe_exists("submit_confirm", timeout=3):
            helper.safe_touch("submit_confirm", timeout=2)
            helper.human_delay(2, 3)

        print("\n[5/5] Done.")
        print("\n✅ Reddit post flow completed. Check Reddit to confirm.")

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        helper.error_screenshot("reddit_error")
        raise
    finally:
        print("\nReturning to AdsPower profile page...")
        browser_manager.return_to_profile_home(config.REDDIT_PROFILE_ID)
        browser_manager.close_browser(config.REDDIT_PROFILE_ID)


if __name__ == "__main__":
    run_reddit_bot()
