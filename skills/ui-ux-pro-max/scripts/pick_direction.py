#!/usr/bin/env python3
"""Draw a random design direction for a new brand surface (landing, marketing, portfolio), so separate
sessions given the same brief don't converge. Not for app UI or projects with an existing design system.

Usage: python3 pick_direction.py [--self-contained] [--seed N] [--json]
Each run draws a layout, a type family (with a font stack), a colour scheme and a visual
metaphor at random. Build from what you draw; don't re-roll to reach a style you already
had in mind. Re-roll only if the metaphor makes no sense for the product (at most twice).
"""
import json
import random
import sys

LAYOUTS = [
    "single editorial column, long-read rhythm, hero piece set into the text like a figure",
    "full-bleed split: hero piece fills one half edge to edge, copy on a solid field in the other",
    "poster: one enormous headline filling the first screen, hero piece overlapping its lower edge",
    "product-first: the product visual or demo spans the full width at the top, copy below it",
    "offset asymmetric grid: narrow copy column far left, hero piece pushed right and lower",
    "stacked bands: each section a full-width colour band with its own scale",
    "centered card on a large plain field, everything else in a quiet footer strip",
    "sidebar layout: sticky narrow rail with name and nav, content scrolling beside it",
    "magazine spread: two unequal columns with a big pull quote between them",
    "instrument panel: the product and supporting readouts arranged like a control surface",
]

# (family, Google font pair for normal pages, system stack for self-contained pages)
TYPES = [
    ("geometric sans", "'Jost', sans-serif", "Futura, 'Century Gothic', 'URW Gothic', 'Avenir Next', sans-serif"),
    ("neo-grotesk", "'Archivo', sans-serif", "'Helvetica Neue', Helvetica, 'Nimbus Sans', Arial, sans-serif"),
    ("humanist sans", "'Source Sans 3', sans-serif", "Seravek, 'Gill Sans', 'Gill Sans MT', Optima, Candara, sans-serif"),
    ("condensed display", "'Oswald', sans-serif", "'Arial Narrow', 'Nimbus Sans Narrow', 'Roboto Condensed', 'Liberation Sans Narrow', sans-serif"),
    ("transitional serif", "'Libre Caslon Text', serif", "Charter, 'Bitstream Charter', 'Iowan Old Style', Georgia, serif"),
    ("didone (high-contrast serif)", "'Bodoni Moda', serif", "Didot, 'Bodoni 72', 'Bodoni MT', 'Noto Serif Display', serif"),
    ("slab serif", "'Zilla Slab', serif", "Rockwell, 'Roboto Slab', 'DejaVu Serif Condensed', 'Courier New', serif"),
    ("monospace", "'JetBrains Mono', monospace", "ui-monospace, 'SF Mono', 'Cascadia Mono', Menlo, Consolas, monospace"),
    ("rounded sans", "'Nunito', sans-serif", "ui-rounded, 'SF Pro Rounded', 'Arial Rounded MT Bold', 'Comfortaa', sans-serif"),
    ("system UI", "system-ui, sans-serif", "system-ui, -apple-system, 'Segoe UI', Ubuntu, Cantarell, sans-serif"),
]

COLOURS = [
    "dark and warm: near-black brown base, one hot accent (vermilion or saffron)",
    "dark and cool: deep navy or petrol base, one icy accent",
    "light and cool: white or pale grey-blue, one saturated cobalt accent",
    "light and warm: off-white, terracotta and olive",
    "one hue only: every colour a tint or shade of a single strong hue",
    "black and white plus one spot colour used for the computed number only",
    "saturated field: the whole background one bold colour, text in black or white",
    "muted earth: sage, clay and sand with dark charcoal text",
    "high-key pastel: two soft pastels with very dark text for contrast",
    "duotone: two colours only (pick an unexpected pair, such as teal and coral)",
]

METAPHORS = [
    "train departure board", "weather forecast", "sports scoreboard", "seed packet", "botanical field guide",
    "transit map", "vinyl record sleeve", "arcade cabinet", "architect's blueprint", "postcard",
    "broadsheet front page", "gym whiteboard", "recipe card", "museum wall label", "nautical chart",
    "thermostat dial", "tide table", "boarding pass", "cassette insert", "mission control console",
    "plant nursery tag", "chess clock", "film slate", "library card catalogue", "tram ticket punch",
    "lighthouse log", "stamp collection album", "trail map with waymarks", "rowing stroke counter", "beehive frames",
    "sundial", "constellation chart", "garden allotment plan", "bus stop timetable", "jukebox",
    "luggage tag", "pinball playfield", "kitchen timer", "ferry route", "ski run signage",
    "radio tuner dial", "periodic table", "subway tile signage", "bowling score sheet", "seed-drill rows",
    "bird-watching tally", "orienteering control card", "tea tin label", "theatre programme", "relay baton handover",
]


def draw(rng, self_contained):
    family, gfont, stack = rng.choice(TYPES)
    return {
        "layout": rng.choice(LAYOUTS),
        "type": family,
        "font_stack": stack if self_contained else f"{gfont} (load from Google Fonts), fallback {stack}",
        "colour": rng.choice(COLOURS),
        "metaphor": rng.choice(METAPHORS),
    }


def main(argv):
    seed = None
    if "--seed" in argv:
        seed = int(argv[argv.index("--seed") + 1])
    d = draw(random.Random(seed), "--self-contained" in argv)
    if "--json" in argv:
        print(json.dumps(d))
    else:
        for k, v in d.items():
            print(f"{k}: {v}")
        print("Build from this draw. The metaphor shapes the hero piece and the signature element; it does not change any computed rule.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
