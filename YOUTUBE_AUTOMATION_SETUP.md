# Ape With WiFi — YouTube Auto-Upload Setup Guide

Everything needed for automated daily uploading is already built in this repository:
- [`youtube_uploader.py`](youtube_uploader.py) — reads `output/metadata/90_day_upload_schedule.csv`, uploads due videos, sets **Not made for kids**, Comedy category (`23`), custom thumbnail (for full 16:9 videos), posts the pinned-comment text, and saves progress to `output/metadata/youtube_upload_state.json`.
- [`get_youtube_refresh_token.py`](get_youtube_refresh_token.py) — one-time script you run on your computer to sign in and generate OAuth credentials.
- [`.github/workflows/youtube_daily_upload.yml`](.github/workflows/youtube_daily_upload.yml) — GitHub Actions workflow that runs every day at **06:15 EST** (and can be triggered manually via **Actions → YouTube Daily Auto-Upload → Run workflow**).

> **Important YouTube API Rule (Read First!)**
> Since July 2020, **unverified** Google Cloud projects created for the YouTube Data API v3 have all uploaded videos **locked as Private** until the project passes YouTube's API Compliance Audit.
>
> - **Fastest way to publish Public videos today (Recommended for Month 1):** Upload in batches of 10–15 directly in **YouTube Studio** (drag-and-drop from your Google Drive `00_ALL_FULL_VIDEOS_(16x9_Long_Form_HD)` folder) and copy titles/descriptions/tags in 1 click from the [Web Studio](https://houssemch067.github.io/ape-with-wifi-series/studio/index.html). Zero audit wait, instant Public/Scheduled publishing.
> - **Automated API way:** Follow the steps below AND submit your Google Cloud project for a [YouTube API Services Audit](https://support.google.com/youtube/contact/yt_api_form) if you want API-uploaded videos to publish publicly automatically.

---

## Step 1: Prepare Your YouTube Channel (5 min)
1. Upload your **Profile Photo** (`output/branding/ApeWithWiFi_Profile_Photo.jpg`) and **Banner** (`output/branding/ApeWithWiFi_Channel_Banner_2560x1440.jpg`) in **YouTube Studio → Customization → Branding**.
2. Go to **YouTube Studio → Settings → Channel → Feature eligibility** and verify your phone number (required to upload custom thumbnails and videos over 15 minutes).

## Step 2: Create YouTube Data API v3 Credentials
1. Open [Google Cloud Console](https://console.cloud.google.com/) using the **same Google account** that owns your YouTube channel.
2. Create a new project (e.g., `ape-with-wifi-uploader`).
3. Go to **APIs & Services → Library**, search **YouTube Data API v3**, and click **Enable**.
4. Go to **APIs & Services → OAuth consent screen**:
   - Choose **External** → fill in App name (`Ape With WiFi Uploader`) and your email.
   - Add scopes: `youtube.upload` and `youtube.force-ssl`.
   - Under **Test users**, add your own Google email.
   - *(Note: Refresh tokens in "Testing" mode expire after 7 days; publish the app or re-run Step 3 weekly if kept in testing.)*
5. Go to **APIs & Services → Credentials → Create Credentials → OAuth client ID**:
   - Application type: **Desktop app**.
   - Download the JSON file and save it as `client_secret.json` on your computer.

## Step 3: Generate Your Refresh Token (Run Once Locally)
On your own PC/Mac (never paste secrets into chats):

```bash
pip install google-auth-oauthlib
python get_youtube_refresh_token.py client_secret.json
```

A browser window opens → sign in with the Google account that owns your channel → allow access. The script prints 3 values:
- `YT_CLIENT_ID`
- `YT_CLIENT_SECRET`
- `YT_REFRESH_TOKEN`

## Step 4: Add GitHub Repository Secrets
1. Open your repo on GitHub: **Settings → Secrets and variables → Actions → Secrets**.
2. Add these 3 **Repository secrets**:
   - `YT_CLIENT_ID`
   - `YT_CLIENT_SECRET`
   - `YT_REFRESH_TOKEN`
3. *(Optional)* Under **Variables**, you can add:
   - `CHANNEL_START_DATE` (e.g., `2026-12-27`) — Day 1 of the 90-day schedule.
   - `FULL_VIDEOS_ONLY` (`1` to upload only 16:9 full videos and skip Shorts, `0` for all 300).
   - `MAX_UPLOADS_PER_RUN` (default `6`, matching YouTube's 10,000-unit daily API quota).

## Step 5: Test & Launch
1. Go to **GitHub → Actions → YouTube Daily Auto-Upload → Run workflow**.
2. Run once with `dry_run = 1` to verify the upcoming queue without uploading.
3. Run again with `dry_run = 0` — after that, GitHub Actions runs automatically every day at **06:15 EST**!
