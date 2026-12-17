# Flat white UI glyphs (tinted in UMG): padlock for locked sites, dashed box for an empty room.
# python make_ui_icons.py  -> T_Icon_Lock.png, T_Icon_RoomEmpty.png next to this script
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
S = 4            # supersampling
N = 128 * S


def save(img, name):
    img.resize((128, 128), Image.LANCZOS).save(os.path.join(HERE, name))


def lock():
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w = (255, 255, 255, 255)
    # shackle
    d.arc([34 * S, 10 * S, 94 * S, 74 * S], 180, 360, fill=w, width=12 * S)
    d.rectangle([34 * S, 40 * S, 46 * S, 62 * S], fill=w)
    d.rectangle([82 * S, 40 * S, 94 * S, 62 * S], fill=w)
    # body
    d.rounded_rectangle([20 * S, 56 * S, 108 * S, 120 * S], radius=12 * S, fill=w)
    # keyhole
    d.ellipse([56 * S, 72 * S, 72 * S, 88 * S], fill=(0, 0, 0, 0))
    d.polygon([(60 * S, 84 * S), (68 * S, 84 * S), (71 * S, 106 * S), (57 * S, 106 * S)], fill=(0, 0, 0, 0))
    save(img, "T_Icon_Lock.png")


def room_empty():
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w = (255, 255, 255, 255)
    lo, hi, t, dash = 16 * S, 112 * S, 8 * S, 16 * S
    for a in range(lo, hi, dash * 2):
        b = min(a + dash, hi)
        d.rectangle([a, lo, b, lo + t], fill=w)
        d.rectangle([a, hi - t, b, hi], fill=w)
        d.rectangle([lo, a, lo + t, b], fill=w)
        d.rectangle([hi - t, a, hi, b], fill=w)
    # plus sign: "add furniture"
    d.rectangle([58 * S, 40 * S, 70 * S, 88 * S], fill=w)
    d.rectangle([40 * S, 58 * S, 88 * S, 70 * S], fill=w)
    save(img, "T_Icon_RoomEmpty.png")


if __name__ == "__main__":
    lock()
    room_empty()


def roof():
    """Coloured roof glyph for the room tags: terracotta gable over a cream wall, with a chimney."""
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([84 * S, 18 * S, 98 * S, 50 * S], fill=(120, 70, 50, 255))
    d.rectangle([28 * S, 64 * S, 100 * S, 116 * S], fill=(236, 226, 206, 255))
    d.polygon([(8 * S, 70 * S), (64 * S, 18 * S), (120 * S, 70 * S), (108 * S, 78 * S), (64 * S, 38 * S), (20 * S, 78 * S)], fill=(205, 96, 66, 255))
    d.rectangle([54 * S, 84 * S, 74 * S, 116 * S], fill=(110, 75, 45, 255))
    save(img, "T_Icon_TagRoof.png")


if __name__ == "__main__" and os.environ.get("ONLY") == "roof":
    roof()
