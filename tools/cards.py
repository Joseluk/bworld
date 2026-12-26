"""python tools/cards.py: draws all that is in `assets/`, from what `tools/art.py` says.

It makes the mark (`icon.svg`), the mark with the name (`lockup.svg`), the head of the README (`cover.svg`) and what others
show of a link to the repository (`social-preview.png`). Headless Chrome makes that last one: set CHROME if it is not found.
"""
import os
import pathlib
import re
import shutil
import subprocess
import tempfile

import art
import ink

LEFT, RIGHT = 96, 1504
ASSETS = ink.ROOT / "assets"


def write(path, text):
    path.write_text(text, encoding="utf-8", newline="\n")
    print(path.relative_to(ink.ROOT).as_posix())


def mark():
    """Puts the mark in the lockup, whose letters are outlines already, and alone in the icon."""
    lockup = ASSETS / "lockup.svg"
    text, found = re.subn(r'(?s)<g id="mark">.*?</g><!-- mark -->', lambda _: f'<g id="mark">{art.mark()}</g><!-- mark -->', lockup.read_text(encoding="utf-8"))
    assert found == 1
    write(lockup, text)
    write(ASSETS / "icon.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -3 106 106" role="img"><title>{art.NAME}</title>{art.mark()}</svg>\n')


def cover():
    """The picture at the head of the README."""
    image = ink.Image(1280, 520, art.TITLE, with_smoke=True)
    # A long name is made smaller, to leave the right side to the picture.
    box = [float(v) for v in re.search(r'viewBox="([^"]*)"', (ASSETS / "lockup.svg").read_text(encoding="utf-8"))[1].split()]
    height = min(156, 600 * box[3] / box[2])
    image.picture(70, round(260 - height / 2), round(height, 1), ASSETS / "lockup.svg")
    image.body.append(art.picture(972, 258, 1.0))
    return image


def social():
    image = ink.Image(1600, 800, art.TITLE, with_smoke=True)
    image.picture(LEFT - 4, 62, 112, ASSETS / "lockup.svg")
    image.body.append(art.picture(1190, 300, 1.0))
    for i, line in enumerate(art.LINES):
        image.line(LEFT, 332 + i * 84, line, 44)
    image.line(LEFT, 630, art.LAST, 44)
    image.text(LEFT, 746, f"github.com/Joseluk/{art.NAME} · MIT · pure Blood", 24, ink.GREY)
    image.text(RIGHT, 746, "in planning", 24, ink.GREY, end=True)
    return image


def find_chrome():
    """The environment's CHROME, or the first one there is."""
    names = ["chrome", "google-chrome", "chromium", "chromium-browser"]
    places = [r"C:\Program Files\Google\Chrome\Application\chrome.exe", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    return os.environ.get("CHROME") or next(filter(None, map(shutil.which, names + places)), None)


def draw_png(image, png, chrome):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as scratch:
        scratch = pathlib.Path(scratch)
        svg, page = scratch / "card.svg", scratch / "page.html"
        svg.write_text(image.svg(), encoding="utf-8", newline="\n")
        page.write_text(f'<body style="margin:0;background:#0c0c0c"><img src="{svg.as_uri()}" style="display:block">', encoding="utf-8")
        options = ["--headless=new", "--hide-scrollbars", "--no-first-run", "--disable-sync", "--allow-file-access-from-files",
                   f"--user-data-dir={scratch / 'chrome'}", "--virtual-time-budget=4000"]
        subprocess.run([chrome, *options, f"--window-size={image.width},{image.height}", f"--screenshot={png}", page.as_uri()],
                       check=True, capture_output=True, timeout=110)
    print(png.relative_to(ink.ROOT).as_posix())


def main():
    mark()
    write(ASSETS / "cover.svg", cover().svg())
    chrome = find_chrome()
    if chrome:
        draw_png(social(), ASSETS / "social-preview.png", chrome)
    else:
        print("No Chrome: social-preview.png is left as it was. Set CHROME to one.")


if __name__ == "__main__":
    main()
