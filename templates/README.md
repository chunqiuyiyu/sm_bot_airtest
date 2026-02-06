# Templates Directory

This directory contains **pre-captured** UI element screenshots used by Airtest for image-based automation.

## ⚠️ Important Note

**Templates are already included in this repository.** You do NOT need to capture them yourself. The bots will work with the provided templates.

If platform UIs change and templates stop working, you may need to recapture them manually using screen capture tools.

## 📁 Structure

```
templates/
├── youtube/          # YouTube Shorts UI elements
├── linkedin/         # LinkedIn Video UI elements
├── tiktok/          # TikTok UI elements
├── pinterest/       # Pinterest Idea Pins UI elements
└── twitter/         # Twitter/X UI elements
```

## 📸 Included Templates

Templates are already captured and committed to this repository. Each platform has the following UI elements:

**YouTube Shorts:**
- `create_button.png` - The "Create" button
- `upload_videos_menu.png` - "Upload videos" menu item
- `select_files_button.png` - File selection button
- `title_box.png` - Video title input field
- `description_box.png` - Description input field
- `not_for_kids_radio.png` - "Not made for kids" radio button
- `next_button.png` - Next button
- `public_radio.png` - Public visibility option
- `publish_button.png` - Final publish button
- `video_published_text.png` - Success confirmation

**LinkedIn Video:**
- `video_button.png` - Video post button
- `file_input_trigger.png` - File upload trigger
- `next_button_preview.png` - Next on preview screen
- `caption_editor.png` - Caption text area
- `post_button.png` - Post/Share button
- `post_successful_text.png` - Success message

**TikTok:**
- `upload_button_home.png` - Upload button on home
- `file_input.png` - File selection area
- `caption_editor.png` - Caption text field
- `post_button.png` - Post button
- `upload_another.png` - Upload another confirmation
- `copyright_check.png` - Copyright notice (optional)

**Pinterest:**
- `file_input.png` - File upload area
- `title_field.png` - Pin title field
- `description_field.png` - Pin description
- `board_dropdown.png` - Board selection dropdown
- `board_search_field.png` - Board search input
- `publish_button.png` - Publish button
- `saved_text.png` - Success confirmation

**Twitter/X:**
- `tweet_compose_button.png` - Compose tweet button
- `tweet_text_area.png` - Tweet text field
- `file_input.png` - Media upload button
- `post_button.png` - Post/Tweet button
- `toast_notification.png` - Success notification

## 🎯 Template Quality

### Included Templates Are:
- **Clear & Unique**: Each screenshot is distinct and recognizable
- **Optimized Size**: 50x50 to 300x300 pixels for best recognition
- **Well-Contextualized**: Include surrounding area for accurate matching
- **Non-Overlapping**: Each element is unique

### When Templates Might Not Work
- Platform UI has changed significantly
- You're using different screen resolution
- Browser zoom level is different
- Different theme/appearance settings

### If Templates Fail
Contact the repository maintainer or manually update templates using screenshot tools.

## 🔍 How It Works

The automation uses **image recognition** to find and click UI elements:

1. **Template Matching**: Airtest searches the screen for your captured image
2. **Threshold**: Default 0.8 (80% similarity required)
3. **Click**: When found, simulates a mouse click at that location

## 🛠️ Troubleshooting

### Template Not Found
**Causes:**
- Templates folder not properly cloned
- Files missing from download

**Solutions:**
1. Re-clone/re-download the repository
2. Check `templates/{platform}/` folders exist
3. Verify .png files are present in each folder

### Template Not Recognized
**Causes:**
- UI has changed since templates were captured
- Different screen resolution
- Browser zoom level different

**Solutions:**
1. Ensure browser is at 100% zoom
2. Use standard 1920x1080 resolution (or similar)
3. Check debug screenshots in `screenshots/` folder
4. Contact maintainer for updated templates

## 📝 Notes

- Template images (.png files) are **included in the repository**
- Templates are pre-captured and tested
- Should work on most standard setups (1920x1080, 100% zoom)
- If UI changes, templates may need updating

## ✅ Verification

Templates are ready to use if you see .png files in:
- `templates/youtube/`
- `templates/linkedin/`
- `templates/tiktok/`
- `templates/pinterest/`
- `templates/twitter/`

All bots should work immediately with these pre-captured templates! 🎉