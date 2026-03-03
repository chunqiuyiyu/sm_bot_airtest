# Reddit Templates

UI template images for `reddit_poster.py` (Airtest). Capture these from **Reddit's submit page** (new Reddit, 100% zoom, same resolution when running the bot).

## Required templates

| Filename | Description |
|----------|-------------|
| `title_input.png` | Title input field on the submit form |
| `body_input.png` | Body/content text area (text posts) |
| `url_input.png` | URL input field (link posts) |
| `submit_button.png` | "Post" / "Submit" button at bottom |
| `post_type_link.png` | "Link" tab (if you use link posts) |
| `post_type_text.png` | "Text" tab (optional) |

## Optional (if starting from Reddit home)

| Filename | Description |
|----------|-------------|
| `create_post_button.png` | "Create Post" on Reddit home |
| `community_search.png` | Community search when creating post |
| `community_option.png` | First/subreddit option in dropdown |
| `submit_confirm.png` | Final "Post" in confirmation modal |

## How to capture

1. Open Reddit in the same browser/AdsPower profile and go to `https://www.reddit.com/r/YOUR_SUBREDDIT/submit`.
2. Take screenshots of each element (crop to the element + a little context, roughly 80–200 px).
3. Save as the filenames above in `templates/reddit/`.

Minimum to run: `title_input.png`, `body_input.png` (or `url_input.png` for link), `submit_button.png`.
