"""Generate original app artwork and installer background (no external assets)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import sys

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)

def icon():
    s = 1024
    im = Image.new("RGBA", (s,s), (0,0,0,0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((64,64,960,960), radius=205, fill="#29395d")
    # Soft vertical gradient, clipped to rounded tile.
    mask = Image.new("L", (s,s))
    ImageDraw.Draw(mask).rounded_rectangle((64,64,960,960), radius=205, fill=255)
    grad=Image.new("RGBA",(s,s))
    g=ImageDraw.Draw(grad)
    for y in range(s):
        t=y/s
        g.line((0,y,s,y),fill=(int(66-37*t),int(91-42*t),int(143-62*t),255))
    im.paste(grad,(0,0),mask)
    d=ImageDraw.Draw(im)
    # Open book, generous silhouette and a central fold.
    d.polygon([(195,338),(310,307),(415,321),(512,365),(609,321),(714,307),(829,338),(829,746),(710,720),(608,730),(512,771),(416,730),(314,720),(195,746)],fill="#162743")
    d.polygon([(205,309),(310,283),(414,298),(512,342),(512,729),(414,686),(310,675),(205,700)],fill="#f7f5ee")
    d.polygon([(512,342),(610,298),(714,283),(819,309),(819,700),(714,675),(610,686),(512,729)],fill="#e1e9f4")
    d.line([(512,343),(512,727)],fill="#b1c1d9",width=10)
    for dy in (0,64,128):
        d.line([(267,392+dy),(323,385+dy),(405,397+dy),(463,421+dy)],fill="#a9b5c8",width=14,joint="curve")
    for dy in (0,64):
        d.line([(562,420+dy),(616,398+dy),(700,385+dy),(756,392+dy)],fill="#a9b5c8",width=14,joint="curve")
    # Distinctive teal pencil overlay.
    d.polygon([(590,638),(761,467),(817,523),(646,694),(568,716)],fill="#142f46")
    d.polygon([(576,616),(749,443),(807,501),(634,674)],fill="#65d5c6")
    d.polygon([(749,443),(779,413),(801,413),(837,449),(837,471),(807,501)],fill="#dcf9f2")
    d.polygon([(576,616),(634,674),(555,695)],fill="#f2d5a5")
    d.polygon([(555,695),(563,662),(588,687)],fill="#253753")
    d.line([(603,627),(770,460)],fill="#b8f3e8",width=9)
    im.save(ASSETS/"icon.png")
    im.save(ASSETS/"icon.ico", sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])
    iconset=ASSETS/"AppIcon.iconset"
    iconset.mkdir(exist_ok=True)
    for n in (16,32,128,256,512):
        for scale in (1,2):
            suffix="@2x" if scale==2 else ""
            im.resize((n*scale,n*scale),Image.Resampling.LANCZOS).save(iconset/f"icon_{n}x{n}{suffix}.png")

def font(size,bold=False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
    ]
    for p in candidates:
        try: return ImageFont.truetype(p,size)
        except OSError: pass
    return ImageFont.load_default(size=size)

def background():
    # Coordinates match the 660 x 400 Finder window in dmg_settings.py.
    im=Image.new("RGB",(660,400),"#f3f6fa")
    d=ImageDraw.Draw(im)
    for y in range(400):
        t=y/400
        d.line((0,y,660,y),fill=(int(248-14*t),int(250-10*t),int(253-5*t)))
    d.rounded_rectangle((32,28,628,110),radius=18,fill="#283b60")
    d.text((330,54),"JWPUB Studio",font=font(27,True),fill="#ffffff",anchor="mm")
    d.text((330,86),"Drag the app into Applications",font=font(15),fill="#dbe8f9",anchor="mm")
    # Finder draws both icons over the blank areas.
    d.rounded_rectangle((277,207,383,230),radius=11,fill="#b9c9de")
    d.polygon([(368,190),(398,218),(368,247)],fill="#b9c9de")
    d.text((330,350),"Personal writing  •  Bible references  •  JWPUB export",font=font(13),fill="#415676",anchor="mm")
    im.save(ASSETS/"dmg-background.png")

if __name__ == "__main__":
    icon()
    background()
