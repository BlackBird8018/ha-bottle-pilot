# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

from conftest import texts as t


def test_languages_have_same_keys():
    assert set(t.TEXTS["de"]) == set(t.TEXTS["en"])


def test_fallback_and_format():
    assert "90 ml" in t.text("de-DE", "ready_express", ml=90, temp="37")
    assert t.text("xx", "hold_end_title") == t.TEXTS["en"]["hold_end_title"]
