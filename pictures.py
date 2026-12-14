"""Bounded, self-contained raster images for Qt rich text and personal packages."""
import base64
import hashlib
from PySide6.QtCore import QByteArray, QBuffer, QIODevice
from PySide6.QtGui import QImageReader

LIMIT = 4 * 1024 * 1024
MAX_PIXELS = 8000000


def inspect_image(raw):
    if not 0 < len(raw) <= LIMIT:
        raise ValueError("Image size")
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        kind = "png"
    elif raw.startswith(b"\xff\xd8\xff"):
        kind = "jpeg"
    else:
        raise ValueError("Image type")
    buf = QBuffer()
    buf.setData(QByteArray(raw))
    buf.open(QIODevice.OpenModeFlag.ReadOnly)
    reader = QImageReader(buf, QByteArray(kind.encode()))
    reader.setAutoDetectImageFormat(False)
    size = reader.size()
    if size.isEmpty() or size.width() * size.height() > MAX_PIXELS or reader.read().isNull():
        raise ValueError("Invalid image")
    return kind, size.width(), size.height()


def uri(raw):
    kind, _, _ = inspect_image(raw)
    return f"data:image/{kind};base64," + base64.b64encode(raw).decode("ascii")


def clean(tag, budget):
    src = tag.get("src", "")
    if not src.startswith("data:"):
        tag.decompose()
        return
    prefix, _, data = src.partition(",")
    if len(data) > 4 * ((LIMIT + 2) // 3) or budget[0] <= 0:
        raise ValueError("Image limit")
    raw = base64.b64decode(data, validate=True)
    kind, w, h = inspect_image(raw)
    budget[0] -= 1
    budget[1] -= w * h
    if budget[1] < 0 or prefix != f"data:image/{kind};base64":
        raise ValueError("Invalid image")
    requested = float(tag.get("width", min(w, 640)))
    if not 0 < requested <= 100000:
        raise ValueError("Invalid image width")
    width = max(1, min(int(requested), 1200, w * 1600 // h))
    tag.attrs = {"src":src, "width":str(width), "height":str(max(1, round(width * h / w)))}


def package(soup):
    assets = {}
    for image in soup.find_all("img"):
        prefix, data = image["src"].split(",", 1)
        raw = base64.b64decode(data, validate=True)
        mime = prefix[5:].split(";")[0]
        name = "img-" + hashlib.sha256(raw).hexdigest() + (".png" if mime == "image/png" else ".jpg")
        # JW Library 15.3.1 showed placeholders for relative src alone.
        # Retain the validated data URI for display and the internal media mapping.
        image["data-resource"] = name
        assets[name] = (mime, raw)
    return assets
