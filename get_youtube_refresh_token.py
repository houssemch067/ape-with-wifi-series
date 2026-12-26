#!/usr/bin/env python3
"""Run ONCE on your own computer:  pip install google-auth-oauthlib
   python get_youtube_refresh_token.py client_secret.json
Sign in with the Google account that owns the YouTube channel, then copy the
printed values into GitHub -> Settings -> Secrets and variables -> Actions.
Never paste them in chats or commit them."""
import sys
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl",
          "https://www.googleapis.com/auth/youtube.upload"]

flow = InstalledAppFlow.from_client_secrets_file(
    sys.argv[1] if len(sys.argv) > 1 else "client_secret.json", SCOPES)
creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
print("\nAdd these 3 GitHub secrets:\n")
print("YT_CLIENT_ID     =", creds.client_id)
print("YT_CLIENT_SECRET =", creds.client_secret)
print("YT_REFRESH_TOKEN =", creds.refresh_token)
