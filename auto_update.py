import os
import json
import urllib.request
import urllib.error
import subprocess
import sys

GITHUB_REPO = "DevFalconszz/aquila-tcc"
CURRENT_VERSION = "1.1.0"

def check_for_updates(timeout=5):
    url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Aquila-IA/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode())
            latest = data.get("tag_name", "").lstrip("v")
            if latest and latest != CURRENT_VERSION:
                return {
                    "available": True,
                    "version": latest,
                    "url": data.get("html_url", ""),
                    "body": data.get("body", ""),
                }
            return {"available": False, "version": CURRENT_VERSION}
    except (urllib.error.URLError, json.JSONDecodeError, Exception) as e:
        return {"available": False, "error": str(e)}

def get_latest_release_url():
    return f"https://github.com/{GITHUB_REPO}/releases/latest"
