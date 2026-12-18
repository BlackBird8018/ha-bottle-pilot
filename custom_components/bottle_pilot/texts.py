# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""Notification texts (German and English; English is the fallback)."""

from __future__ import annotations

TEXTS: dict[str, dict[str, str]] = {
    "en": {
        "ready_express_title": "Take the bottle out",
        "ready_express": "{ml} ml are at about {temp} °C. Take the bottle out now, the bath keeps heating it.",
        "ready_precise_title": "Bottle is ready",
        "ready_precise": "{ml} ml at about {temp} °C. Kept warm for {hold} minutes.",
        "overheat_title": "Bottle getting too warm",
        "overheat": "The bottle is at about {temp} °C. Take it out and let it cool down.",
        "hold_end_title": "Keeping warm ended",
        "hold_end": "BottlePilot switched the warmer off.",
        "timeout_title": "Warming stopped",
        "timeout": "Heating took unusually long and was stopped for safety. Please check the water level.",
        "error_title": "Warming stopped",
        "error": "The plug did not respond. BottlePilot stopped warming.",
        "restart_title": "Warming stopped",
        "restart": "Home Assistant restarted during warming, so the warmer was switched off.",
        "prewarm_title": "Next feeding soon",
        "prewarm": "Expected around {time}. Start warming?",
        "action_taken_out": "Taken out",
        "action_off": "Switch off",
        "action_start": "Start warming",
        "suggest_title": "Log feeding?",
        "suggest": "{ml} ml at {time}.",
        "action_log": "Log",
    },
    "de": {
        "ready_express_title": "Fläschchen herausnehmen",
        "ready_express": "{ml} ml haben etwa {temp} °C. Jetzt herausnehmen, das Wasserbad heizt sonst weiter.",
        "ready_precise_title": "Fläschchen ist fertig",
        "ready_precise": "{ml} ml mit etwa {temp} °C. Wird {hold} Minuten warmgehalten.",
        "overheat_title": "Fläschchen wird zu warm",
        "overheat": "Das Fläschchen hat etwa {temp} °C. Bitte herausnehmen und abkühlen lassen.",
        "hold_end_title": "Warmhalten beendet",
        "hold_end": "BottlePilot hat den Wärmer ausgeschaltet.",
        "timeout_title": "Wärmen abgebrochen",
        "timeout": "Das Heizen hat ungewöhnlich lange gedauert und wurde zur Sicherheit beendet. Bitte den Wasserstand prüfen.",
        "error_title": "Wärmen abgebrochen",
        "error": "Die Steckdose hat nicht reagiert. BottlePilot hat das Wärmen beendet.",
        "restart_title": "Wärmen abgebrochen",
        "restart": "Home Assistant wurde während des Wärmens neu gestartet, deshalb wurde der Wärmer ausgeschaltet.",
        "prewarm_title": "Bald nächste Mahlzeit",
        "prewarm": "Erwartet gegen {time}. Fläschchen wärmen?",
        "action_taken_out": "Herausgenommen",
        "action_off": "Ausschalten",
        "action_start": "Wärmen starten",
        "suggest_title": "Mahlzeit eintragen?",
        "suggest": "{ml} ml um {time}.",
        "action_log": "Eintragen",
    },
}


def text(language: str | None, key: str, **kwargs: object) -> str:
    lang = (language or "en").split("-")[0].lower()
    table = TEXTS.get(lang, TEXTS["en"])
    return table.get(key, TEXTS["en"][key]).format(**kwargs)
