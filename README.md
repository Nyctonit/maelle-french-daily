# Maëlle: automated AI influencer

Posts one French-phrase card a day to Instagram, with no paid tools.

| Part | Tool | Cost |
|---|---|---|
| Scripts, captions, 30-day queue | Claude (already written in `content/posts.json`) | free |
| Character picture | Pollinations classic image API, no key | free |
| Card layout | Python + Pillow (`pipeline/generate.py`) | free |
| Daily schedule | GitHub Actions (`.github/workflows/daily-post.yml`) | free |
| Publishing | Official Instagram API (`pipeline/post_instagram.py`) | free |

## What runs every day (17:00 UTC)
1. Picks the next post from the queue.
2. Asks the image API for Maëlle in that day's scene (same description and seed every time).
3. Builds the 1080x1350 card and saves it in `media/`.
4. Publishes it with the caption and alt text, then records the day in `state.json`.

Until the two Instagram secrets exist it is a **dry run**: it makes the picture and posts nothing.

## One-time setup (only the account owner can do these)
1. Create the Instagram account, switch it to a **professional (Creator)** account and turn on the **AI-generated profile** label.
2. Put this folder in a **public** GitHub repository. Instagram downloads each picture by URL, so `media/` must be publicly readable. No secret is stored in the files.
3. At developers.facebook.com create an app, add **Instagram > API setup with Instagram login**, add your account and generate a long-lived token with `instagram_business_basic` and `instagram_business_content_publish`. Official guide: https://developers.facebook.com/docs/instagram-platform/content-publishing/
4. In the repository: Settings > Secrets and variables > Actions, add `IG_USER_ID` and `IG_ACCESS_TOKEN`.
5. Actions tab > Daily post > Run workflow, to test.

## Good to know
- The long-lived token expires after about 60 days. Generate a new one and replace the secret, or the posts stop (the run fails and GitHub emails you).
- The queue holds 30 posts. On day 31 the run fails with "No post for day 31". Add posts to `content/build_posts.py` and run it.
- The free image model cannot copy a reference face, so Maëlle varies a little between pictures. The beret, glasses and stripes keep her recognisable. Pictures are about 860x684 px, upscaled and carry a small Pollinations logo.
- TikTok is not automated: its posting API only publishes privately until TikTok has audited the app. Upload the same cards there by hand, with the AI label on.
- Not tested yet: the live image call and the live Instagram call. Both hosts are blocked where this was written. The layout, queue and dry run were tested.

## Test locally
```
pip install pillow
python pipeline/generate.py --day 1            # real picture
python pipeline/generate.py --day 1 --offline  # layout only
```
