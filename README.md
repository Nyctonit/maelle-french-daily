# Maëlle: automated AI influencer

Posts one French-phrase video a day to Instagram, with no paid tools.

| Part | Tool | Cost |
|---|---|---|
| Scripts, captions, 30-day queue | Claude (already written in `content/posts.json`) | free |
| Character picture | Pollinations classic image API, no key | free |
| Card layout | Python + Pillow (`pipeline/generate.py`) | free |
| Voice | Kokoro French voice, recorded in advance (`content/build_voice.py`, `content/voice/`) | free |
| Video | ffmpeg (`pipeline/reel.py`) | free |
| Daily schedule | GitHub Actions (`.github/workflows/daily-post.yml`) | free |
| Publishing | Official Instagram API (`pipeline/post_instagram.py`) | free |

## What runs every day (17:00 UTC)
1. Picks the next post from the queue.
2. Uses the picture in `media/` if that day already has a checked one. Otherwise it asks the image API for Maëlle in that day's scene.
3. Builds the 1080x1350 card and saves it in `media/`.
4. Turns the card and that day's voice recording into a 9:16 video (not saved in the repository).
5. Uploads the video to Instagram as a Reel, shared to the feed, then records the day in `state.json`.

If the video cannot be made or Instagram does not accept it, the picture card is posted instead and the run log shows a warning.

Until the two Instagram secrets exist it is a **dry run**: it makes the picture and video and posts nothing.

## One-time setup (only the account owner can do these)
1. Instagram professional (Creator) account with the **AI-generated profile** label on.
2. This repository must be **public**: Instagram downloads each picture by URL. No secret is stored in the files.
3. Meta for Developers app with the Instagram use case, linked to a business portfolio that owns the Instagram account.
4. In Meta Business Suite > Settings > System users: a system user with **Manage app** on the app and **Content** on the Instagram account. Generate a token for the app with `instagram_basic` and `instagram_content_publish`, expiry **Never**.
5. In this repository: Settings > Secrets and variables > Actions:
   - secret `IG_ACCESS_TOKEN` = that token
   - optional variable `IG_USER_ID`: the workflow already uses @maelle.speaks.french's ID (17841440320687934); set this only to post to another account
6. Actions tab > Daily post > Run workflow, to test.

## Checking pictures before they post
The free image model sometimes distorts her face, so pictures are made and looked at ahead of time:
1. List the days and seeds to try in `content/picture-requests.json` on a `claude/...` branch and push. The "Prepare pictures" workflow saves the results in `candidates/`. It never posts.
2. Lay out the good ones with `compose` in `pipeline/generate.py`, save them as `media/day-NNN.jpg`, and delete `candidates/` before merging.

## Good to know
- The system-user token does not expire. If it is ever revoked, generate a new one and replace the secret; until then runs fail and GitHub emails you.
- The queue holds 30 posts. On day 31 the run fails with "No post for day 31". Add posts to `content/build_posts.py` and run it, then run `content/build_voice.py` to record them.
- The free image model cannot copy a reference face, so Maëlle varies a little between pictures. The beret, glasses and stripes keep her recognisable. Pictures are about 860x684 px, upscaled and carry a small Pollinations logo.
- TikTok is not automated: its posting API only publishes privately until TikTok has audited the app. Upload the same cards there by hand, with the AI label on.
- The voice is trained on the SIWIS recordings (CC BY 4.0), so every video shows a credit line. Keep it.
- Not tested yet: the live video upload to Instagram. Its hosts are blocked where this was written; it was tested against a local stand-in.

## Test locally
```
pip install pillow
python pipeline/generate.py --day 1            # real picture
python pipeline/generate.py --day 1 --offline  # layout only
python pipeline/reel.py --day 1                # video, needs ffmpeg
```
