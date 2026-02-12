"""
Debug script to see all open window titles
This helps diagnose why window matching might be failing
"""

import pyautogui
import re

def normalize_for_match(text):
    """Normalize strings for matching"""
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())

def window_title_matches_profile(window_title, profile_name):
    """Test if a window title matches a profile name"""
    if not window_title or not profile_name:
        return False

    window_title_l = window_title.lower()
    profile_name_l = profile_name.lower()

    if profile_name_l in window_title_l:
        return True

    normalized_title = normalize_for_match(window_title_l)
    normalized_profile = normalize_for_match(profile_name_l)
    if normalized_profile and normalized_profile in normalized_title:
        return True

    # Accept "Uploader-1" when configured profile is "Uploader-01"
    without_leading_zero = re.sub(r"0+(\d+)$", r"\1", normalized_profile)
    if without_leading_zero and without_leading_zero in normalized_title:
        return True

    return False

def main():
    print("=" * 80)
    print("WINDOW TITLE DEBUGGER")
    print("=" * 80)
    
    profile_name = input("\nEnter profile name to test (e.g., 'Uploader-01'): ").strip()
    
    if not profile_name:
        print("No profile name entered. Using 'Uploader-01' as default.")
        profile_name = "Uploader-01"
    
    print(f"\nSearching for windows matching: '{profile_name}'")
    print("=" * 80)
    
    try:
        windows = pyautogui.getAllWindows()
        print(f"\nFound {len(windows)} total windows\n")
        
        matches = []
        non_matches = []
        
        for window in windows:
            title = (getattr(window, "title", "") or "").strip()
            if not title:
                continue
            
            is_match = window_title_matches_profile(title, profile_name)
            
            if is_match:
                matches.append((title, window))
            else:
                non_matches.append(title)
        
        # Print matches
        if matches:
            print("✅ MATCHING WINDOWS:")
            print("-" * 80)
            for i, (title, window) in enumerate(matches, 1):
                is_minimized = getattr(window, "isMinimized", False)
                width = getattr(window, "width", 0)
                height = getattr(window, "height", 0)
                status = "MINIMIZED" if is_minimized else f"{width}x{height}"
                
                print(f"{i}. {title}")
                print(f"   Status: {status}")
                
                # Show why it matched
                normalized_title = normalize_for_match(title.lower())
                normalized_profile = normalize_for_match(profile_name.lower())
                
                if profile_name.lower() in title.lower():
                    print(f"   Match reason: Direct substring match")
                elif normalized_profile in normalized_title:
                    print(f"   Match reason: Normalized match")
                    print(f"   Normalized title: {normalized_title}")
                    print(f"   Normalized profile: {normalized_profile}")
                else:
                    without_zero = re.sub(r"0+(\d+)$", r"\1", normalized_profile)
                    print(f"   Match reason: Leading zero match ({without_zero})")
                
                print()
        else:
            print("❌ NO MATCHING WINDOWS FOUND")
            print()
        
        # Print some non-matching windows for reference
        if non_matches:
            print("\n📋 SAMPLE OF NON-MATCHING WINDOWS (first 10):")
            print("-" * 80)
            for i, title in enumerate(non_matches[:10], 1):
                print(f"{i}. {title}")
        
        print("\n" + "=" * 80)
        print("SUMMARY")
        print("=" * 80)
        print(f"Profile name: '{profile_name}'")
        print(f"Total windows: {len(windows)}")
        print(f"Matching windows: {len(matches)}")
        print(f"Non-matching windows: {len(non_matches)}")
        
        if matches:
            print("\n✅ Window detection should work!")
        else:
            print("\n⚠️  No matching windows found. Possible issues:")
            print("   1. Browser window might have a different title format")
            print("   2. Profile name might be spelled differently")
            print("   3. Browser might not be open")
            print("\n💡 Check the non-matching windows list above for your browser")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
