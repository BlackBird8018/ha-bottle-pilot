# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""The card has one colour per purpose, defined in one place for light and dark."""

import re
from pathlib import Path

import pytest

CARD = Path(__file__).parent.parent / "custom_components/bottle_pilot/frontend/bottle-pilot-card.js"
SOURCE = CARD.read_text(encoding="utf-8")
BLOCK, REST = (lambda a, b: (b[0], a + b[1]))(
    SOURCE.split("/* colours:start")[0], SOURCE.split("/* colours:start")[1].split("/* colours:end */")
)
LIGHT, DARK = (
    dict(re.findall(r"(--bp-[\w-]+):([^;}]+)", part)) for part in BLOCK.split(":host([dark])")
)


def _hex(value):
    return re.search(r"#[0-9A-F]{6}", value).group(0)


def _contrast(a, b):
    def lum(h):
        v = [int(h[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        v = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]

    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def test_no_colour_values_outside_the_block():
    assert re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b(?=[;\s,\"}])|\brgba?\(|\bhsla?\(", REST) == []


def test_every_colour_is_defined_and_used():
    used = set(re.findall(r"var\((--bp-[\w-]+)", REST))
    assert used == set(LIGHT)
    assert set(LIGHT) - set(DARK) == {"--bp-scrim"}
    assert set(DARK) <= set(LIGHT)


@pytest.mark.parametrize("theme", [LIGHT, DARK], ids=["light", "dark"])
@pytest.mark.parametrize(
    ("text", "ground"),
    [
        ("on-fill", "action"), ("on-fill", "danger"), ("selected-text", "selected"), ("text", "neutral"),
        ("action-text", "card"), ("danger-text", "card"), ("success", "card"), ("muted", "card"),
        ("action-text", "neutral"),
    ],
)
def test_text_is_readable(theme, text, ground):
    ratio = _contrast(_hex(theme[f"--bp-{text}"]), _hex(theme[f"--bp-{ground}"]))
    assert ratio >= (4.5 if ground != "neutral" or text == "text" else 4.2), round(ratio, 2)
