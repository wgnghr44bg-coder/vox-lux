"""Lijst alle video's van Market Doodle (ook ingepland) met views en duur."""
import json, os, sys, re
sys.path.insert(0, "tools")
os.environ["YT_REFRESH_TOKEN"] = os.environ["YT_REFRESH_TOKEN_ALTERAQON"]
import requests, youtube_upload as yu
tok = yu.access_token(); H = {"Authorization": f"Bearer {tok}"}
ch = requests.get("https://www.googleapis.com/youtube/v3/channels", params={"part": "contentDetails,snippet", "mine": "true"}, headers=H).json()["items"][0]
up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
ids, page = [], None
while True:
    r = requests.get("https://www.googleapis.com/youtube/v3/playlistItems", params={"part": "contentDetails", "playlistId": up, "maxResults": 50, "pageToken": page}, headers=H).json()
    ids += [i["contentDetails"]["videoId"] for i in r["items"]]
    page = r.get("nextPageToken")
    if not page: break
out = []
for k in range(0, len(ids), 50):
    r = requests.get("https://www.googleapis.com/youtube/v3/videos", params={"part": "snippet,status,statistics,contentDetails", "id": ",".join(ids[k:k+50])}, headers=H).json()
    for v in r["items"]:
        d = v["contentDetails"]["duration"]; m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d)
        s = int(m[1] or 0)*3600 + int(m[2] or 0)*60 + int(m[3] or 0)
        out.append(dict(id=v["id"], titel=v["snippet"]["title"], kanaal=v["snippet"]["channelTitle"], pub=v["snippet"]["publishedAt"], status=v["status"]["privacyStatus"], publishAt=v["status"].get("publishAt"), views=int(v["statistics"].get("viewCount", 0)), sec=s, ai=v["status"].get("containsSyntheticMedia")))
json.dump(out, open("kanalen/marketdoodle/video-verzamel1/kanaal.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(ch["snippet"]["title"])
for o in sorted(out, key=lambda o: o["pub"], reverse=True):
    print(o["pub"][:16], o["status"], o["publishAt"], o["id"], o["views"], o["sec"], o["ai"], o["titel"])
