#!/usr/bin/env python3
"""Lint one marketing / landing page for the template tells that make AI-made pages look alike.
Not meant for app screens or dashboards, where equal columns and plain headlines are normal.

Usage: python3 lint_page.py <page.html> [--self-contained]
Exit 0 = clean, 1 = findings (each printed on its own line), 2 = bad usage.

Checks:
  external   --self-contained only: any http(s) resource (fonts, scripts, images, CSS imports)
  three      a three-equal-column grid (the feature-card row the taste rules veto)
             allow one deliberately with a CSS comment containing: lint-allow: three-columns
  emoji      emoji used as icons (check marks and arrows are fine)
  cliché     stock landing-page copy seen again and again in generated pages
  brand      product name in <title> that is an existing well-known brand
  overused   product name in <title> built the overused way (a category word plus -ly / -ify / -hub / -flow)
  formula    a stock headline shape: three or more clipped fragments ("Four flatmates. One frame. Everyone even.")
             or "Every day is a ..."
"""
import re
import sys

CLICHES = [
    "small wins", "small habits", "habits that stick", "every single day", "built for the days you almost skip",
    "unlock your potential", "unlock your full potential", "game-changer", "game changer", "supercharge",
    "level up your", "seamless", "effortlessly", "take control of your", "transform your", "like never before",
    "all in one place", "your journey starts", "made simple",
]
BRANDS = {
    "kindle", "ripple", "tally", "streaks", "notion", "slack", "stripe", "duolingo", "habitica", "headspace",
    "calm", "todoist", "fabulous", "momentum", "loop", "strava", "fitbit", "spotify", "airbnb", "figma",
    "linear", "asana", "trello", "evernote", "habitify", "productive", "done", "way of life",
}
OVERUSED = re.compile(r"^\w+(?:ly|ify|hub|flow)$", re.I)
EXTERNAL = re.compile(r"""(?:href|src)\s*=\s*["']https?://|@import\s+(?:url\()?["']?https?://|url\(\s*["']?https?://""", re.I)
THREE = re.compile(r"grid-template-columns\s*:\s*(?:repeat\(\s*3\s*,|(?:1fr\s+){2}1fr\b|(?:minmax\([^)]*\)\s*){3}(?:;|\}))", re.I)
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-⛿✀-✒✙-➿⭐⭕]")


def visible_text(page):
    page = re.sub(r"(?is)<style\b.*?</style>", " ", page)
    page = re.sub(r"(?is)<!--.*?-->", " ", page)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page))


def headline_formula(page):
    m = re.search(r"(?is)<h1\b[^>]*>(.*?)</h1>", page)
    if not m:
        return None
    h1 = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(1))).strip()
    if re.search(r"\bevery (single )?day is an? ", h1, re.I):
        return h1, '"Every day is a ..."'
    beats = [b for b in re.split(r"[.!?]+", h1) if b.strip()]
    if len(beats) >= 3 and all(len(b.split()) <= 4 for b in beats):
        return h1, "three or more clipped fragments"
    return None


def brand_of(page):
    m = re.search(r"(?is)<title>(.*?)</title>", page)
    if not m:
        return ""
    return re.split(r"\s*[—–:·|]\s*|\s+-\s+", m.group(1).strip())[0].strip()


def lint(page, self_contained):
    findings = []
    if self_contained:
        for m in EXTERNAL.finditer(page):
            line = page.count("\n", 0, m.start()) + 1
            findings.append(f"external: line {line} loads a remote resource; a self-contained page must not. "
                            "Use a system font stack and inline SVG.")
    if THREE.search(page) and "lint-allow: three-columns" not in page:
        findings.append("three: a three-equal-column grid. The taste rules veto the feature-card row; "
                        "use another layout, or justify it with a CSS comment 'lint-allow: three-columns'.")
    emoji = sorted(set(EMOJI.findall(visible_text(page) + " ".join(re.findall(r"(?is)<script\b.*?</script>", page)))))
    if emoji:
        findings.append(f"emoji: {' '.join(emoji)} used as icons. Use inline SVG icons instead.")
    text = visible_text(page).lower()
    for phrase in CLICHES:
        if phrase in text:
            findings.append(f"cliché: \"{phrase}\" is stock generated-page copy. Write a line only this product could say.")
    f = headline_formula(page)
    if f:
        findings.append(f"formula: headline \"{f[0]}\" uses a stock shape ({f[1]}). Write one plain sentence "
                        "in the drawn metaphor's own words.")
    brand = brand_of(page)
    if brand.lower() in BRANDS or brand.split(" ")[0].lower() in BRANDS:
        findings.append(f"brand: \"{brand}\" is an existing product name. Coin a name that is not a known brand.")
    elif brand and OVERUSED.match(brand.split(" ")[0]):
        findings.append(f"overused: \"{brand}\" follows the overused naming pattern (-ly, -ify, -hub, -flow). "
                        "Coin a less predictable name.")
    return findings


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    page = open(args[0], encoding="utf-8").read()
    findings = lint(page, "--self-contained" in argv)
    for f in findings:
        print(f)
    if not findings:
        print("clean")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
