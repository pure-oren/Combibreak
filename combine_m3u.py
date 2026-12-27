import re
import requests

OUTPUT_FILE = "combined_playlist.m3u"

M3U_SOURCES = [
    "https://raw.githubusercontent.com/pure-oren/activeuser.json/refs/heads/main/Neroflix.m3u",
    "https://roxie-playlist.kkt01.workers.dev/b780242e14038d64f01ff482/roxie.m3u",
    "https://n-b-a.hellohayahay.workers.dev",
]


def fetch_m3u(url):
    """Fetch M3U content with timeout and basic error handling."""
    try:
        res = requests.get(url, timeout=25)
        if res.status_code == 200 and "#EXTM3U" in res.text:
            print(f"✅ Loaded {url}")
            return res.text
        else:
            print(f"⚠️ Invalid playlist: {url}")
    except Exception as e:
        print(f"❌ Failed to fetch {url}: {e}")
    return ""


def extract_epg(first_line):
    """Pull url-tvg (or x-tvg-url) value out of a playlist's #EXTM3U header line."""
    match = re.search(r'(?:url-tvg|x-tvg-url)="([^"]*)"', first_line)
    return match.group(1) if match else ""


def main():
    combined = []
    main_epg = ""

    for i, src in enumerate(M3U_SOURCES):
        print(f"📡 Fetching → {src}")
        text = fetch_m3u(src)
        if not text:
            continue

        lines = text.splitlines()

        # Grab EPG URL from the first source's own #EXTM3U line
        if i == 0 and lines and lines[0].strip().startswith("#EXTM3U"):
            main_epg = extract_epg(lines[0])

        for line in lines:
            line = line.strip()
            if line and not line.startswith("#EXTM3U"):
                combined.append(line)

    header = f'#EXTM3U url-tvg="{main_epg}"' if main_epg else "#EXTM3U"
    combined.insert(0, header)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(combined))

    print(f"🎉 Combined playlist saved to: {OUTPUT_FILE}")
    print(f"📺 Total lines: {len(combined)}")
    print(f"📅 EPG used: {main_epg or '(none)'}")


if __name__ == "__main__":
    main()
