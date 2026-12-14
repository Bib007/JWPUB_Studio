"""Stable GitHub Releases only. Never execute downloaded files."""
import json
from http.client import HTTPException
import platform
import re
import time
from urllib.request import Request, build_opener, HTTPRedirectHandler

VERSION = "0.1.1"
INTRO = "0.1.1"
SITE = "https://github.com/Bib007/JWPUB_Studio/releases"
API = "https://api.github.com/repos/Bib007/JWPUB_Studio/releases/latest"


def needs_intro(store):
    return not store.value("intro/0.1.1", False, type=bool)


def finish(store, language):
    store.setValue("interfaceLanguage", language)
    store.setValue("onboarding_completed_version", INTRO)
    store.setValue("intro/0.1.1", True)
    store.remove("wizard")
    store.sync()


def version(tag):
    if isinstance(tag, str) and re.fullmatch(r"v?(?:0|[1-9]\d{0,7})(?:\.(?:0|[1-9]\d{0,7})){2}", tag, re.ASCII):
        return tuple(map(int, tag.lstrip("v").split(".")))


def installer(data, system=None, machine=None):
    tag = data["tag_name"]
    if not version(tag):
        return SITE
    page = SITE + "/tag/" + tag
    cpu = (machine or platform.machine()).lower()
    arch = {"amd64":"x64", "x86_64":"x64", "arm64":"arm64", "aarch64":"arm64"}.get(cpu)
    os_name = system or platform.system()
    if not arch or os_name not in ("Windows", "Darwin"):
        return page
    if os_name == "Windows":
        name = f"JWPUB-Studio-Windows-{arch}-Setup.exe"
    else:
        name = "JWPUB-Studio-macOS-" + ("x86_64" if arch == "x64" else arch) + ".dmg"
    url = f"{SITE}/download/{tag}/{name}"
    if not isinstance(data.get("assets"), list):
        return page
    for asset in data["assets"]:
        if isinstance(asset, dict) and asset.get("name") == name and asset.get("browser_download_url") == url:
            return url
    return page


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def check():
    try:
        req = Request(API, headers={"User-Agent": "JWPUB-Studio/" + VERSION})
        with build_opener(NoRedirect).open(req, timeout=5) as reply:
            data = json.loads(reply.read(1048576))
        if data.get("prerelease") is not False or data.get("draft") is not False:
            return None
        if version(data.get("tag_name")) and isinstance(data.get("body") or "", str):
            return data
    except (HTTPException, OSError, ValueError, AttributeError, RecursionError):
        pass
    return None


def due(store):
    elapsed = time.time() - store.value("checked", 0, type=int)
    return store.value("automatic", True, type=bool) and (elapsed < 0 or elapsed >= 86400)


def available(data, skipped="", manual=False):
    return bool(data and version(data["tag_name"]) > version(VERSION)
                and (manual or data["tag_name"] != skipped))
