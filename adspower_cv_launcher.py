"""
AdsPower Computer Vision Launcher - UPDATED WITH OPEN CHECK
Opens AdsPower profiles using image recognition - NO API VERIFICATION REQUIRED

Now includes check for already-open profiles to avoid duplicate launches.
"""

import sys
import os
import time
import re
import pyautogui
from airtest.core.api import *
from airtest.core.error import TargetNotFoundError
from airtest.core.cv import Template

# Initialize Airtest for Windows
auto_setup(__file__, devices=["Windows:///"])

class AdsPowerLauncher:
    """Computer vision-based AdsPower profile launcher"""
    
    def __init__(self, templates_dir="templates/adspower", debug=False):
        self.templates_dir = templates_dir
        self.debug = debug
        self.screenshots_dir = "screenshots"
        
        os.makedirs(self.templates_dir, exist_ok=True)
        os.makedirs(self.screenshots_dir, exist_ok=True)
        self._template_cache = {}
    
    def get_template(self, name, threshold=0.8, **kwargs):
        """Load and cache template images"""
        cache_key = f"{name}_{threshold}"
        if cache_key not in self._template_cache:
            template_path = os.path.join(self.templates_dir, f"{name}.png")
            if not os.path.exists(template_path):
                raise FileNotFoundError(f"Template not found: {template_path}\nRun with --capture to create templates")
            self._template_cache[cache_key] = Template(template_path, threshold=threshold, **kwargs)
        return self._template_cache[cache_key]
    
    def human_delay(self, min_seconds=1.5, max_seconds=4.0):
        """Random delay to simulate human behavior"""
        import random
        time.sleep(random.uniform(min_seconds, max_seconds))
    
    def safe_click(self, template_name, threshold=0.8, timeout=30):
        """Click on a template if found. Returns position or None."""
        try:
            template = self.get_template(template_name, threshold=threshold)
            if self.debug:
                print(f"  [DEBUG] Looking for: {template_name}")
            pos = wait(template, timeout=timeout)
            touch(pos)
            if self.debug:
                print(f"  [DEBUG] Clicked: {template_name} at {pos}")
            return pos
        except TargetNotFoundError:
            if self.debug:
                print(f"  [DEBUG] Not found: {template_name}")
                snapshot(filename=os.path.join(self.screenshots_dir, f"adspower_{template_name}_not_found.png"))
            return None

    def _pos_to_xy(self, pos):
        """Normalize Airtest match position to (x, y)."""
        try:
            return int(pos[0]), int(pos[1])
        except Exception:
            return int(pos.get("x")), int(pos.get("y"))

    def template_exists(self, template_name, threshold=0.8, timeout=1):
        """Check if a template exists on screen without clicking."""
        try:
            template = self.get_template(template_name, threshold=threshold)
        except FileNotFoundError:
            return False
        try:
            wait(template, timeout=timeout)
            return True
        except TargetNotFoundError:
            return False

    def _normalize_for_match(self, text):
        """Normalize strings so profile/window title matching is resilient."""
        return re.sub(r"[^a-z0-9]", "", (text or "").lower())

    def _window_title_matches_profile(self, window_title, profile_name):
        """Return True when a window title appears to belong to a profile."""
        if not window_title or not profile_name:
            return False

        window_title_l = window_title.lower()
        profile_name_l = profile_name.lower()

        # Direct substring match first.
        if profile_name_l in window_title_l:
            return True

        normalized_title = self._normalize_for_match(window_title_l)
        normalized_profile = self._normalize_for_match(profile_name_l)
        if normalized_profile and normalized_profile in normalized_title:
            return True

        # Accept "Uploader-1" when configured profile is "Uploader-01".
        without_leading_zero = re.sub(r"0+(\d+)$", r"\1", normalized_profile)
        if without_leading_zero and without_leading_zero in normalized_title:
            return True

        return False

    def bring_profile_browser_to_front(self, profile_name):
        """
        Check if a profile browser window is already open and focus it.
        Returns True when a matching window is focused.
        """
        print(f"   🔍 Looking for open browser window matching: '{profile_name}'")

        get_all_windows = getattr(pyautogui, "getAllWindows", None)
        if not callable(get_all_windows):
            print("      ⚠️ Window enumeration unavailable on this system")
            return False

        try:
            windows = get_all_windows()
        except Exception as e:
            print(f"      ⚠️ Could not enumerate windows: {e}")
            return False

        # Separate windows into preferred (AdsPower) and fallback (browser only)
        preferred = []
        fallback = []
        
        for window in windows:
            title = (getattr(window, "title", "") or "").strip()
            if not title:
                continue
            
            if self._window_title_matches_profile(title, profile_name):
                if "adspower" in title.lower():
                    preferred.append(window)
                    print(f"      ✓ Found AdsPower window: '{title}'")
                else:
                    fallback.append(window)
                    print(f"      ✓ Found browser window: '{title}'")

        candidates = preferred if preferred else fallback

        if not candidates:
            print("      ℹ️ No matching open browser window found")
            return False

        # Prefer non-minimized, larger windows first
        candidates.sort(
            key=lambda w: (
                getattr(w, "isMinimized", False),
                -(getattr(w, "width", 0) * getattr(w, "height", 0)),
            )
        )

        sw, sh = pyautogui.size()
        for window in candidates:
            title = (getattr(window, "title", "") or "").strip()
            try:
                # Restore if minimized
                if getattr(window, "isMinimized", False):
                    print(f"      ↗️ Restoring minimized window: '{title}'")
                    window.restore()
                    time.sleep(0.4)

                # Activate the window
                window.activate()
                time.sleep(0.5)

                # Click on the window to ensure focus
                left = int(getattr(window, "left", 0))
                top = int(getattr(window, "top", 0))
                width = max(1, int(getattr(window, "width", 1)))
                height = max(1, int(getattr(window, "height", 1)))

                x = min(sw - 1, max(0, left + (width // 2)))
                y = min(sh - 1, max(0, top + (height // 2)))
                pyautogui.click(x, y)
                time.sleep(0.2)

                print(f"      ✅ Successfully focused window: '{title}'")
                return True
                
            except Exception as e:
                if self.debug:
                    print(f"      ⚠️ Failed to focus window '{title}': {e}")

        print("      ⚠️ Matching window found, but focus failed")
        return False
    
    def is_profile_already_open(self, profile_name):
        """
        NEW: Check if profile is already open by looking for the Close button.
        Returns True if the profile appears to be open.
        """
        print(f"ðŸ” [Check] Verifying if '{profile_name}' is already open...")
        
        # First, make sure AdsPower window is focused
        self.focus_adspower_window()
        time.sleep(1)
        
        # Search for the profile to see its current state
        self.check_and_reset_search()
        if not self.search_profile(profile_name):
            print("   âš ï¸ Could not search for profile")
            return False
        
        # Look for the "Close" button (red button that appears when profile is open)
        # We'll check for this template
        if self.template_exists('close_button', timeout=3, threshold=0.7):
            print("   âœ… Profile is ALREADY OPEN (Close button detected)")
            return True
        
        # Alternative: Look for "Open" button - if it exists, profile is NOT open
        if self.template_exists('open_button', timeout=2, threshold=0.7):
            print("   â„¹ï¸ Profile is NOT open (Open button detected)")
            return False
        
        print("   [WARN] Could not determine profile state. Treating as possibly OPEN.")
        return True
    
    def focus_adspower_window(self):
        """Step 1: Find AdsPower icon on taskbar and click it"""
        print("ðŸ‘€ [Step 1] Finding AdsPower taskbar icon...")
        
        if self.safe_click('taskbar_icon', threshold=0.8, timeout=5):
            print("   âœ… Clicked AdsPower icon on taskbar")
            time.sleep(1)  # Wait for window animation
            return True
        else:
            print("   âš ï¸ AdsPower taskbar icon not found. Is it pinned/visible?")
            return False

    def check_and_reset_search(self):
        """Step 2: Check for reset button and click it if present"""
        print("ðŸ§¹ [Step 2] Checking for reset button...")
        
        # Short timeout because it might not exist if search is already empty
        if self.safe_click('reset_button', timeout=2, threshold=0.8):
            print("   âœ… Reset button found and clicked.")
            time.sleep(0.5) # Wait for UI update
        else:
            print("   (No reset button found - search likely clean)")

    def search_profile(self, profile_name):
        """Step 3: Find search bar and type profile name"""
        print(f"ðŸ” [Step 3] Finding search bar and typing '{profile_name}'...")
        
        # 1. Find and click the search bar to ensure focus
        focused = False
        pos = self.safe_click('search_box', timeout=5, threshold=0.8)
        if not pos:
            pos = self.safe_click('search_box', timeout=2, threshold=0.7)

        if pos:
            print("   [OK] Clicked search bar")
            focused = True
        else:
            reset_pos = None
            try:
                reset_pos = wait(self.get_template('reset_button', threshold=0.8), timeout=1)
            except TargetNotFoundError:
                reset_pos = None

            if reset_pos:
                x, y = self._pos_to_xy(reset_pos)
                pyautogui.click(max(0, x - 140), y)
                print("   [WARN] Search box not found, clicked near reset button")
                focused = True
            else:
                print("   [ERROR] Search box not found; aborting search to avoid mis-typing")
                return False
            
        time.sleep(0.5)
        
        # 2. Clear any existing text (Safety measure: Ctrl+A, Backspace)
        if focused:
            pyautogui.hotkey('ctrl', 'a')
            time.sleep(0.1)
            pyautogui.press('backspace')
            time.sleep(0.1)
        
        # 3. Type the profile name
        for char in profile_name:
            pyautogui.write(char)
            time.sleep(0.08)
        
        print(f"   [OK] Typed: '{profile_name}'")
        time.sleep(0.5)
        
        # 4. Press Enter
        pyautogui.press('enter')
        time.sleep(2) # Wait for search results
        print("   [OK] Search submitted")
        return True
    
    def click_open_button(self):
        """Step 4: Find the open button and press it"""
        print("[Step 4] Finding 'Open' button...")

        if self.safe_click('open_button', timeout=10, threshold=0.75):
            print("   [OK] Clicked 'Open' button")
            return True

        print("   [WARN] Open button template not found, trying approximate location...")
        sw, sh = pyautogui.size()
        pyautogui.click(sw * 0.88, sh * 0.35)
        time.sleep(1)
        return True

    def switch_to_running_profile_window(self, profile_name, max_cycles=8):
        """
        Fallback: cycle Alt+Tab to surface an already-running profile window
        when direct title-based focus is not available.
        """
        print("   [INFO] Trying Alt+Tab fallback to surface running profile window...")

        get_active_window = getattr(pyautogui, "getActiveWindow", None)
        has_active_window_api = callable(get_active_window)

        for _ in range(max_cycles):
            pyautogui.hotkey("alt", "tab")
            time.sleep(0.8)

            active_title = ""
            if has_active_window_api:
                try:
                    active = get_active_window()
                    active_title = (getattr(active, "title", "") or "").strip()
                except Exception:
                    active_title = ""

            if active_title and self._window_title_matches_profile(active_title, profile_name):
                print(f"   [OK] Focused running profile via Alt+Tab: {active_title}")
                return True

            # If we still see AdsPower manager UI, keep cycling.
            if (
                self.template_exists("search_box", threshold=0.8, timeout=0.5)
                or self.template_exists("open_button", threshold=0.8, timeout=0.5)
                or self.template_exists("reset_button", threshold=0.8, timeout=0.5)
            ):
                continue

            # If active window title is unavailable, accept first non-AdsPower switch.
            if not has_active_window_api or not active_title:
                print("   [OK] Switched away from AdsPower window via Alt+Tab.")
                return True

        print("   [WARN] Could not focus running profile via Alt+Tab.")
        return False

    def open_profile_by_name(self, profile_name, navigate_to_url=None):
        """
        WORKFLOW:
        1. Check if profile browser is already open → Bring to front
        2. If not open → Use CV to launch from AdsPower
        """
        print("=" * 70)
        print(f"OPENING PROFILE: {profile_name}")
        print("=" * 70)

        try:
            # ============================================================
            # STEP 1: Check if profile browser is already open
            # ============================================================
            print("\n[Step 1] Checking if profile browser is already open...")
            
            if self.bring_profile_browser_to_front(profile_name):
                print("\n" + "=" * 70)
                print("✅ PROFILE BROWSER ALREADY OPEN - BROUGHT TO FRONT")
                print("=" * 70)

                if navigate_to_url:
                    print("\nNavigating to URL in existing browser...")
                    self._navigate_to_url(navigate_to_url)

                return True

            # ============================================================
            # STEP 2: Profile not open → Launch using Computer Vision
            # ============================================================
            print("\n[Step 2] Profile browser not open. Launching using CV...\n")

            # 2a. Click AdsPower icon on taskbar
            print("   [2a] Clicking AdsPower icon on taskbar...")
            if not self.focus_adspower_window():
                print("   ⚠️ Could not find AdsPower taskbar icon")
                print("   Proceeding anyway (AdsPower might already be focused)...")

            time.sleep(1)

            # 2b. Check for reset button and click if present
            print("\n   [2b] Checking for reset button...")
            self.check_and_reset_search()

            # 2c. Type profile name in search bar
            print(f"\n   [2c] Typing profile name in search bar: '{profile_name}'")
            if not self.search_profile(profile_name):
                print("   ❌ ERROR: Failed to type in search bar")
                return False

            # 2d. Click Open button
            print("\n   [2d] Clicking Open button...")
            if not self.click_open_button():
                print("   ❌ ERROR: Failed to click Open button")
                return False

            # 2e. Wait for browser to launch
            print("\n   [2e] Waiting for browser to launch...")
            self.human_delay(5, 8)

            # 2f. Navigate to URL if provided
            if navigate_to_url:
                print(f"\n   [2f] Navigating to URL: {navigate_to_url}")
                self._navigate_to_url(navigate_to_url)

            print("\n" + "=" * 70)
            print("✅ SUCCESS: Profile browser launched and ready")
            print("=" * 70)
            return True

        except Exception as e:
            print(f"\n❌ ERROR: {e}")
            import traceback
            traceback.print_exc()
            return False
    def _navigate_to_url(self, url):
        """Navigate to URL after browser is open"""
        print(f"   ðŸŒ Navigating to {url}...")
        time.sleep(2)
        
        # If AdsPower is still visible, switch to the newly opened browser window.
        if self.template_exists('search_box', threshold=0.8, timeout=1) or self.template_exists('open_button', threshold=0.8, timeout=1):
            if self.debug:
                print("  [DEBUG] AdsPower UI visible; switching to browser window (Alt+Tab).")
            pyautogui.hotkey('alt', 'tab')
            time.sleep(1)

        # Click center to ensure browser has focus before typing URL.
        sw, sh = pyautogui.size()
        pyautogui.click(sw // 2, sh // 2)
        time.sleep(0.3)

        pyautogui.hotkey('ctrl', 'l')
        time.sleep(1)
        for char in url:
            pyautogui.write(char)
            time.sleep(0.05)
        time.sleep(0.5)
        pyautogui.press('enter')

# Template Capture Helper
def capture_templates():
    """Interactive tool to capture AdsPower UI templates."""
    print("=" * 70)
    print("ðŸ“· ADSPOWER TEMPLATE CAPTURE")
    print("=" * 70)
    print("\nPlease capture these elements in order:")
    print("  1. taskbar_icon        (AdsPower client icon on taskbar)")
    print("  2. reset_button        (The 'X' or refresh icon inside search bar)")
    print("  3. search_box          (The search input field)")
    print("  4. open_button         (The blue 'Open' button)")
    print("  5. close_button        (The red 'Close' button - NEW)")
    
    print("\nâš ï¸ HOVER MOUSE OVER CENTER OF ELEMENT & PRESS ENTER")
    print("=" * 70)
    
    templates_dir = "templates/adspower"
    os.makedirs(templates_dir, exist_ok=True)
    
    elements = [
        {'name': 'taskbar_icon', 'size': (40, 40)},
        {'name': 'reset_button', 'size': (30, 30)},
        {'name': 'search_box', 'size': (250, 35)},
        {'name': 'open_button', 'size': (80, 35)},
        {'name': 'close_button', 'size': (80, 35)}  # NEW
    ]
    
    for elem in elements:
        print(f"\nðŸ‘‰ Point at: {elem['name']}")
        input("Press Enter to capture >>> ")
        
        time.sleep(1)
        pos = pyautogui.position()
        w, h = elem['size']
        region = (max(0, pos[0] - w//2), max(0, pos[1] - h//2), pos[0] + w//2, pos[1] + h//2)
        
        pyautogui.screenshot(region=region).save(os.path.join(templates_dir, f"{elem['name']}.png"))
        print(f"âœ… Saved {elem['name']}.png")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--capture":
        capture_templates()
    elif len(sys.argv) > 2 and sys.argv[1] == "--test":
        launcher = AdsPowerLauncher(debug=True)
        launcher.open_profile_by_name(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    else:
        print("Usage: python adspower_cv_launcher.py [--capture | --test <profile_name>]")