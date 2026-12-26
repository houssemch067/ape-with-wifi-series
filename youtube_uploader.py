#!/usr/bin/env python3
"""Ape With WiFi — YouTube auto-uploader.

Reads output/metadata/90_day_upload_schedule.csv and uploads every video that is
due (Day <= today's channel day), scheduled to go public at its EST slot.
Progress is stored in output/metadata/youtube_upload_state.json so it can run
daily from GitHub Actions without ever double-uploading.

Env vars (GitHub secrets):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
  CHANNEL_START_DATE  (YYYY-MM-DD, Day 1 of the schedule; default = first run date)
  MAX_UPLOADS_PER_RUN (default 6 -> fits the 10,000 units/day API quota)
  FULL_VIDEOS_ONLY    ("1" to skip Shorts)
"""
import csv
import datetime as dt
import json
import os
import sys
import time
from zoneinfo import ZoneInfo

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

ROOT = os.path.dirname(os.path.abspath(__file__))
SCHEDULE = os.path.join(ROOT, "output/metadata/90_day_upload_schedule.csv")
STATE = os.path.join(ROOT, "output/metadata/youtube_upload_state.json")
EST = ZoneInfo("America/New_York")
SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl",
          "https://www.googleapis.com/auth/youtube.upload"]


def load_state():
    if os.path.exists(STATE):
        with open(STATE) as f:
            return json.load(f)
    return {"start_date": None, "uploaded": {}}


def save_state(state):
    with open(STATE, "w") as f:
        json.dump(state, f, indent=2)


def youtube_client():
    creds = Credentials(
        token=None,
        refresh_token=os.environ["YT_REFRESH_TOKEN"],
        client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
        scopes=SCOPES,
    )
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def publish_time(start, day, slot):
    hh, mm = slot.replace("EST", "").strip().split(":")
    local = dt.datetime.combine(start + dt.timedelta(days=day - 1),
                                dt.time(int(hh), int(mm)), tzinfo=EST)
    return local


def upload_one(yt, row, publish_at):
    path = os.path.join(ROOT, row["File"])
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    tags = [t.strip() for t in row["Tags"].split(",") if t.strip()][:30]
    now = dt.datetime.now(dt.timezone.utc)
    status = {"selfDeclaredMadeForKids": False, "embeddable": True,
              "license": "youtube"}
    if publish_at > now + dt.timedelta(minutes=15):
        status.update(privacyStatus="private",
                      publishAt=publish_at.astimezone(dt.timezone.utc)
                      .strftime("%Y-%m-%dT%H:%M:%SZ"))
    else:
        status["privacyStatus"] = "public"
    body = {
        "snippet": {"title": row["YouTube_Title"][:100],
                    "description": row["Description"][:4900],
                    "tags": tags, "categoryId": "23",
                    "defaultLanguage": "en", "defaultAudioLanguage": "en"},
        "status": status,
    }
    media = MediaFileUpload(path, mimetype="video/mp4", chunksize=8 * 1024 * 1024,
                            resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp, retries = None, 0
    while resp is None:
        try:
            _, resp = req.next_chunk()
        except HttpError as e:
            if e.resp.status in (500, 502, 503, 504) and retries < 6:
                retries += 1
                time.sleep(2 ** retries)
                continue
            raise
    vid = resp["id"]

    thumb = row.get("Thumbnail", "")
    if thumb and not thumb.startswith("("):
        tpath = os.path.join(ROOT, thumb)
        if os.path.exists(tpath):
            try:
                yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(
                    tpath, mimetype="image/png")).execute()
            except HttpError as e:
                # Custom thumbnails need a phone-verified channel.
                print(f"  ! thumbnail skipped: {e}")

    if row.get("Pinned_Comment"):
        try:
            yt.commentThreads().insert(part="snippet", body={"snippet": {
                "videoId": vid, "topLevelComment": {"snippet": {
                    "textOriginal": row["Pinned_Comment"]}}}}).execute()
        except HttpError as e:
            print(f"  ! comment skipped (pin it manually later): {e}")
    return vid, status["privacyStatus"]


def main():
    state = load_state()
    if not state.get("start_date"):
        state["start_date"] = os.environ.get("CHANNEL_START_DATE") or \
            dt.datetime.now(EST).date().isoformat()
    start = dt.date.fromisoformat(state["start_date"])
    max_runs = int(os.environ.get("MAX_UPLOADS_PER_RUN", "6"))
    full_only = os.environ.get("FULL_VIDEOS_ONLY") == "1"
    # Upload up to 2 days ahead so scheduled videos are always queued in time.
    horizon = (dt.datetime.now(EST).date() - start).days + 1 + 2

    with open(SCHEDULE, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    pending = [r for r in rows if r["Video_ID"] not in state["uploaded"]
               and int(r["Day"]) <= horizon
               and not (full_only and r["Format"].startswith("SHORT"))]
    print(f"Channel day horizon {horizon}; {len(pending)} pending, "
          f"{len(state['uploaded'])} already uploaded.")
    if os.environ.get("DRY_RUN") == "1":
        for r in pending[:max_runs]:
            print("  would upload", r["Video_ID"], r["YouTube_Title"])
        return

    yt = youtube_client()
    done = 0
    for r in pending:
        if done >= max_runs:
            break
        when = publish_time(start, int(r["Day"]), r["Upload_Time_EST"])
        print(f"-> {r['Video_ID']} | {r['YouTube_Title']} | {when.isoformat()}")
        try:
            vid, priv = upload_one(yt, r, when)
        except HttpError as e:
            msg = str(e)
            print(f"  x failed: {msg}")
            if "quotaExceeded" in msg or "uploadLimitExceeded" in msg:
                break
            continue
        except FileNotFoundError as e:
            print(f"  x missing file {e}")
            continue
        state["uploaded"][r["Video_ID"]] = {
            "youtube_id": vid, "url": f"https://youtu.be/{vid}",
            "publish_at": when.isoformat(), "privacy": priv,
            "uploaded_at": dt.datetime.now(dt.timezone.utc).isoformat()}
        save_state(state)
        done += 1
        print(f"  ok https://youtu.be/{vid}")
    save_state(state)
    print(f"Uploaded {done} this run. Total {len(state['uploaded'])}/{len(rows)}.")


if __name__ == "__main__":
    sys.exit(main())
