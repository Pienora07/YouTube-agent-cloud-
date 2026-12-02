"""Step 7: YouTube par upload (YouTube Data API v3). Default: private."""
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
import config

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
TOKEN = Path("token.json")
CLIENT_SECRET = Path("client_secret.json")


def _service():
    creds = None
    if TOKEN.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CLIENT_SECRET.exists():
                raise FileNotFoundError(
                    "client_secret.json nahi mili. Google Cloud Console se OAuth Desktop Client download karo."
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN.write_text(creds.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=creds)


def upload(video: Path, meta: dict, thumb: Path | None = None) -> str:
    yt = _service()
    body = {
        "snippet": {
            "title": meta["title"][:100],
            "description": meta["description"],
            "tags": meta.get("tags", []),
            "categoryId": "28",  # Science & Technology
        },
        "status": {
            "privacyStatus": config.DEFAULT_PRIVACY,
            "selfDeclaredMadeForKids": False,
            # AI se bani awaaz/visuals ka khulasa (YouTube ki policy)
            "containsSyntheticMedia": True,
        },
    }
    media = MediaFileUpload(str(video), chunksize=-1, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"  upload: {int(status.progress() * 100)}%")
    vid = resp["id"]

    if thumb and thumb.exists():
        yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumb))).execute()
    return f"https://www.youtube.com/watch?v={vid}"
