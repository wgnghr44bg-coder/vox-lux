"""Lijst de laatste 30 uploads van Market Doodle (titel, status, publishAt, AI-label). YT_REFRESH_TOKEN moet het Doodle-token zijn."""
import sys, requests
sys.path.insert(0, r"C:/Users/rane/Documents/vox-lux-routine/tools")
from youtube_upload import access_token
T = access_token(); H = {"Authorization": f"Bearer {T}"}
ch = requests.get("https://www.googleapis.com/youtube/v3/channels", params={"part": "snippet,contentDetails", "mine": "true"}, headers=H).json()["items"][0]
print("KANAAL:", ch["snippet"]["title"])
up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
ids = [i["contentDetails"]["videoId"] for i in requests.get("https://www.googleapis.com/youtube/v3/playlistItems", params={"part": "contentDetails", "playlistId": up, "maxResults": 50}, headers=H).json()["items"]]
v = requests.get("https://www.googleapis.com/youtube/v3/videos", params={"part": "snippet,status,statistics", "id": ",".join(ids)}, headers=H).json()["items"]
for x in v[: int(sys.argv[1]) if len(sys.argv) > 1 else 50]:
    s = x["status"]; print(x["id"], s["privacyStatus"], s.get("publishAt", "-"), x["snippet"]["publishedAt"][:16], "AI=" + str(s.get("containsSyntheticMedia")), x["statistics"].get("viewCount"), "|", x["snippet"]["title"])
