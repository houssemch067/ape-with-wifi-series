# Ape With WiFi (`@ApeWithWiFi`) — 100-Video Animated Series & 30-Day YouTube Monetization Pack

> *"300,000-year-old cave brain. 5G problems."*

Complete flagship animated comedy IP, multi-character 2D hand-drawn line-boil animation engine, neural 4-voice cast, waveform lip-sync, procedural foley SFX, and **100 ready-to-upload HD `.mp4` videos** engineered to unlock the **YouTube Partner Program (1,000 Subscribers + 4,000 Watch Hours)** within 30 days.

---

## What's Included (100 Ready-to-Upload Videos + Full Studio Kit)

| Deliverable | Count | Format & Specs | Location / Release Asset |
| :--- | :---: | :--- | :--- |
| **Vertical Animated Shorts** | **90** | `1080×1920` (9:16 Full HD), 24fps H.264/AAC, ~32–42s, infinite-loop endings | `output/shorts/S001.mp4` – `S090.mp4` (and GitHub Releases ZIPs) |
| **Widescreen Full Episodes** | **10** | `1280×720` (16:9 HD), 24fps H.264/AAC, ~5.5–6.5 min anthology episodes | `output/episodes/EP01.mp4` – `EP10.mp4` (and GitHub Releases ZIP) |
| **High-CTR Episode Thumbnails** | **10** | `1280×720` PNG custom comic thumbnails | `output/thumbnails/EP01_thumb.png` – `EP10_thumb.png` |
| **Channel Branding Kit** | **2** | `800×800` Profile Avatar + `2560×1440` YouTube Safe-Zone Banner | `output/branding/` |
| **30-Day Upload & SEO Schedule** | **100 rows** | Titles, SEO descriptions, tags, pinned comments, exact EST upload times & Related Video links | `output/metadata/30_day_upload_schedule.csv` & `catalog.json` |
| **Interactive Launch Studio** | **Web App** | Browser preview player, Day 1–30 filter, 1-click metadata copy & upload progress tracker | `studio/index.html` |

---

## The 30-Day Hybrid Monetization Strategy (Why 90 Shorts + 10 Full Episodes Beats 100 Shorts Alone)

YouTube Partner Program (Ad Revenue) requires **1,000 Subscribers** plus **either** `10,000,000` Shorts views in 90 days **or** `4,000` long-form watch hours in 12 months:
1. **90 Vertical Shorts (`3/day × 30 days` at `09:00`, `14:00`, and `19:30 EST`)** act as your top-of-funnel subscriber rocket. Every Short has a **0.0s visual + verbal hook**, **multi-character comedic cuts every ~6s**, **safe-zone kinetic pop captions**, and a **grammatical infinite-loop ending** (Beat 5 flows right back into Beat 1 to push Average Percentage Viewed above 100%).
2. **YouTube Studio "Related Video" Bridge**: On every Short (`S001`–`S009`), set YouTube Studio's **Related Video** link to `EP01` (and `S010`–`S018` -> `EP02`, etc.).
3. **10 Widescreen Full Anthology Episodes (`1 every 3 days` at `17:00 EST`)** convert your Shorts traffic into long-form watch time. At ~5.5 minutes average duration, just **~45,000 total views across all 10 Full Episodes** unlocks **4,000 Watch Hours** — ~200× easier than hitting 10,000,000 Shorts views!
4. **Tier-1 English Psychology / Money / Tech Satire RPM**: Targets US/UK/CA/AU viewers in high-paying advertiser verticals (`$6–$14` long-form RPM).

---

## Recurring 4-Character Cast & Originality Compliance

To pass YouTube's human monetization review (avoiding "Repetitious / Inauthentic Content" flags), **Ape With WiFi** uses zero stock footage, zero scraped clips, and zero template Mad-Libs:
- **Milo (Main Host)**: Deadpan realist in a sage-teal hoodie using a wooden pointer stick to dissect modern absurdities.
- **Grug (Caveman Brain)**: Lives behind an arcade console inside Milo's skull smashing `SUGAR` and `PANIC` buttons.
- **Chadwick (Corporate / Scam Guru)**: Indoor aviator sunglasses, red clip-on power tie, double finger-guns, inventor of `$14` convenience fees.
- **Chloe (Algorithm / Voice of Reason)**: Unimpressed realist who destroys Milo's delusions with behavioral economics facts.
- **100% Copyright-Free Audio**: 4 distinct local ONNX neural voices + waveform-driven 5-viseme mouth lip-sync + 9 procedural foley sound effects + original procedural pizzicato marimba groove (zero Content ID claims ever).

---

## 5-Minute Channel Launch Checklist

1. **Create / Brand Channel**:
   - Name: **Ape With WiFi** (Handle: `@ApeWithWiFi` or `@ApeWithWiFiTV`)
   - Upload `output/branding/channel_avatar_800x800.png` and `output/branding/channel_banner_2560x1440.png`.
   - Channel Settings -> **Audience**: Select **"No, set this channel as not made for kids"** (critical: selecting "Made for Kids" disables personalized ads and cuts revenue by ~80%).
2. **Follow `output/metadata/30_day_upload_schedule.csv`**:
   - Upload 3 Shorts daily (`09:00 EST`, `14:00 EST`, `19:30 EST`) using YouTube's **Schedule** feature (you can batch-schedule 7 days of uploads in 20 minutes every Sunday!).
   - Every 3rd day (`Day 3, 6, 9, ..., 30` at `17:00 EST`), publish that chapter's 16:9 Full Episode (`EP01`–`EP10`) with its matching `EPxx_thumb.png` custom thumbnail, then link that chapter's 9 Shorts to it via **Related Video**.
   - Paste the pre-written **Pinned Comment** from the CSV/Studio under every upload and heart the first 10 replies to trigger comment velocity.

---

## Rendering Season 2 Locally ($0 Cost)

Want to generate another 100 episodes next month?
```bash
sudo apt-get install -y ffmpeg libcairo2-dev fonts-liberation2 espeak-ng
pip install pycairo numpy piper-tts pillow
# Add or edit chapter JSON scripts in data/chapters/ following SCRIPT_SCHEMA.md
python3 render_all_100.py --workers 4
```
