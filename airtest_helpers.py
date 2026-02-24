"""
Airtest Helper Utilities for Social Media Automation
"""

import time
import random
import os
from airtest.core.api import *
from airtest.core.error import TargetNotFoundError
from airtest.core.cv import Template

# Try to import clipboard tool
try:
    import pyperclip
    import pyautogui  # Required for hotkeys
    HAS_CLIPBOARD = True
except ImportError:
    HAS_CLIPBOARD = False
    print("⚠️ Warning: 'pyperclip' or 'pyautogui' not installed. Pasting may fail.")

class AirtestHelper:
    """Helper class for Airtest automation"""
    
    def __init__(self, platform_name, templates_dir="templates", debug=False):
        self.platform = platform_name
        self.templates_dir = os.path.join(templates_dir, platform_name)
        self.debug = debug
        self.screenshots_dir = "screenshots"
        
        os.makedirs(self.templates_dir, exist_ok=True)
        os.makedirs(self.screenshots_dir, exist_ok=True)
        self._template_cache = {}
    
    def get_template(self, name, threshold=0.8, **kwargs):
        cache_key = f"{name}_{threshold}"
        if cache_key not in self._template_cache:
            template_path = os.path.join(self.templates_dir, f"{name}.png")
            if not os.path.exists(template_path):
                raise FileNotFoundError(f"Template not found: {template_path}")
            self._template_cache[cache_key] = Template(template_path, threshold=threshold, **kwargs)
        return self._template_cache[cache_key]
    
    def human_delay(self, min_seconds=1.5, max_seconds=4.0):
        time.sleep(random.uniform(min_seconds, max_seconds))
    
    def safe_touch(self, template_name, threshold=0.8, timeout=30, region=None):
        template = self.get_template(template_name, threshold=threshold)
        try:
            if self.debug: print(f"  [DEBUG] Looking for: {template_name}")
            pos = wait(template, timeout=timeout)
            touch(template)
            if self.debug: print(f"  [DEBUG] Clicked: {template_name}")
            return True
        except TargetNotFoundError:
            if self.debug:
                print(f"  [DEBUG] Not found: {template_name}")
                snapshot(filename=os.path.join(self.screenshots_dir, f"{self.platform}_{template_name}_not_found.png"))
            return False
    
    def safe_exists(self, template_name, threshold=0.8, timeout=5):
        try:
            wait(self.get_template(template_name, threshold=threshold), timeout=timeout)
            return True
        except TargetNotFoundError:
            return False
            
    # --- OLD TYPING METHOD (Keep for short texts like URLs) ---
    def type_text(self, content, human_like=True):
        if human_like:
            for char in content:
                keyevent(char)
                time.sleep(random.uniform(0.05, 0.15))
        else:
            text(content)

    # --- NEW: PASTE METHOD (Fixes Spaces & Emojis) ---
    def paste_text(self, content):
        """
        Copies text to clipboard and pastes it.
        Fixes issues with emojis and missing spaces.
        """
        if HAS_CLIPBOARD:
            try:
                # 1. Copy to clipboard
                pyperclip.copy(content)
                time.sleep(0.5)
                
                # 2. Paste using Ctrl+V
                # We use pyautogui for reliable hotkeys on Windows
                pyautogui.hotkey('ctrl', 'v')
                time.sleep(1.0)
                return True
            except Exception as e:
                print(f"      Paste failed: {e}. Falling back to typing.")
                self.type_text(content, human_like=False)
        else:
            print("      Clipboard tool missing. Falling back to typing.")
            self.type_text(content, human_like=False)

    def upload_file(self, file_path, button_template="select_files", method="pyautogui", **kwargs):
        if not self.safe_touch(button_template, **kwargs):
            return False
        
        print("      Waiting for file dialog...")
        self.human_delay(2, 3)
        
        try:
            pyautogui.press('backspace', presses=3) 
            pyautogui.write(file_path, interval=0.01)
            time.sleep(1.0) 
            pyautogui.press('enter')
            time.sleep(1.0)
            return True
        except Exception as e:
            print(f"Error in upload_file: {e}")
            return False
            
    def verify_success(self, success_templates, fail_templates=None, timeout=15):
        all_templates = success_templates.copy()
        if fail_templates: all_templates.extend(fail_templates)
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            for template_name in all_templates:
                if self.safe_exists(template_name, timeout=0.5):
                    if template_name in success_templates: return 'success'
                    return 'failed'
            time.sleep(0.5)
        return 'unknown'
    
    def error_screenshot(self, error_name):
        filename = os.path.join(self.screenshots_dir, f"{self.platform}_{error_name}_{int(time.time())}.png")
        snapshot(filename=filename)
        return filename
    
def human_type(text, mistake_chance=0.15):
    """Simulate human typing with randomized delays and occasional backspaces."""
    # Move imports to the top of the function to avoid local variable errors!
    import pyautogui
    import random
    import time
    
    if not HAS_CLIPBOARD:
        # Fallback if clipboard isn't available
        pyautogui.write(text, interval=0.1)
        return
        
    keyboard_chars = "abcdefghijklmnopqrstuvwxyz"
    for i, char in enumerate(text):
        if random.random() < 0.05:
            time.sleep(random.uniform(0.5, 1.2))
        if random.random() < mistake_chance and char.isalpha():
            wrong_char = random.choice(keyboard_chars)
            pyautogui.write(wrong_char)
            time.sleep(random.uniform(0.1, 0.4))
            pyautogui.press('backspace')
            time.sleep(random.uniform(0.1, 0.3))
        pyautogui.write(char)
        if char in ".:/@":
            time.sleep(random.uniform(0.2, 0.5))
        elif i > 0 and text[i-1] == char:
            time.sleep(random.uniform(0.05, 0.1))
        else:
            time.sleep(random.uniform(0.04, 0.18))