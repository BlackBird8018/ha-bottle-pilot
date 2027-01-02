<!--
SPDX-FileCopyrightText: 2026 BlackBird8018
SPDX-License-Identifier: Apache-2.0
-->

<img src="custom_components/bottle_pilot/brand/icon.png" alt="BottlePilot icon" width="96" align="right">

# BottlePilot – warm the baby bottle from bed with Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/)
[![GitHub release](https://img.shields.io/github/v/release/BlackBird8018/ha-bottle-pilot)](https://github.com/BlackBird8018/ha-bottle-pilot/releases)
[![Validate](https://github.com/BlackBird8018/ha-bottle-pilot/actions/workflows/validate.yml/badge.svg)](https://github.com/BlackBird8018/ha-bottle-pilot/actions/workflows/validate.yml)
[![Tests](https://github.com/BlackBird8018/ha-bottle-pilot/actions/workflows/tests.yml/badge.svg)](https://github.com/BlackBird8018/ha-bottle-pilot/actions/workflows/tests.yml)
[![License](https://img.shields.io/github/license/BlackBird8018/ha-bottle-pilot)](LICENSE)

It's 3 a.m., the baby is waking up, and the bottle should be ready by the time you are
downstairs. With BottlePilot you tap *Warm* on your phone while you're still in bed. Your
bottle warmer starts, and you get a push as soon as the bottle has the right temperature.
It doesn't overshoot, and it doesn't get scalding hot because the warmer kept heating.

All you need is a simple water-bath bottle warmer (developed with the NUK Thermo 3in1) on
a smart plug that measures power. BottlePilot also keeps a simple feeding log and tells
you roughly when the next feeding is due.

> **Status: 0.1.** The temperature model is calibrated with 60, 90 and 120 ml.
> Runs with 30 ml and fridge-cold bottles are still being measured, so the estimate can
> be off by a degree there. **Always check the temperature on your wrist before feeding.**

**Languages:** Deutsch · English (follows the language set in Home Assistant)

![BottlePilot on a tablet: warming the bottle, feeding log and statistics side by side](docs/images/overview.png)

<sub>Demo data. On the phone the three screens are tabs, and at night the card switches
to a dimmed warm look:</sub>

![BottlePilot on the phone: warmer, log, statistics and the night look](docs/images/phone.png)

## What you get

### Warm the bottle

- **One tap to start.** BottlePilot remembers your last amount and mode. *Adjust* lets
  you change the amount (30/60/90/120 ml, configurable), the mode and whether the bottle
  comes from the fridge.
- **Two modes:**

  | Mode | For when … | What happens |
  |---|---|---|
  | **Precise** | you're not in a hurry | Brings the bottle to 37–38 °C without overshooting, pushes *Bottle is ready* and keeps it warm (40 minutes by default, adjustable up to 60). |
  | **Express** | the baby is already crying | Heats as fast as possible, pushes *Take the bottle out* at 37 °C and warns you if it gets too warm. |

- **Change your mind mid-run.** Started *Precise* and now the baby is crying? Open
  *Adjust* and pick *Express*. BottlePilot keeps everything it has measured, heats on
  (or switches the heater on again) and sends the *Take the bottle out* push instead.
  Amount and fridge can be changed during a run the same way.
- **Starting again right after a run?** The water is still warm, and BottlePilot knows it:
  it works out how far the bath has cooled since and starts from there. If the bottle
  might still be warm too, it asks once: *Same bottle as before?* (no answer, e.g. from an
  automation: the same bottle is assumed, so a warm bottle never gets heated as a cold one).
- **You always see where it stands:** a progress ring, the estimated bottle temperature
  and when it will be ready.
- **Already switched the plug on by hand?** BottlePilot notices it and takes over the run
  with your current settings.
- By default you warm **water** for formula powder. Milk works the same way.

### Log feedings

- **New feeding** opens a small sheet: the time (with *Now*, *15* or *30 min ago*),
  the breast(s) in the order nursed, and the bottle amount.
- **No typing after warming:** when you take the bottle out, BottlePilot offers the
  feeding for the log, already filled in with the time and the amount. One tap saves it.
- Tap an entry to edit it, swipe left to delete it.
- The last seven days are open and can be folded away one by one. Older entries are sorted
  into weeks, closed until you tap them. Entries are kept for two years.
- Don't breastfeed? Switch nursing off in the options. The breast buttons and the side
  suggestion then disappear.

### See your rhythm

- **Today at a glance:** amount and number of feedings, compared with yesterday at the
  same time of day, and the average gap between feedings.
- **When is the next feeding?** A time window based on your own rhythm, with day and
  night counted separately, and an optional reminder before it.
- **Which side next?** If you nurse, BottlePilot suggests the side to start with.
- The amount per day over the last 7 days.

### Looks at home on phone, tablet or computer

Clean, in the style of Apple's apps, with a dimmed warm night look that follows the dark
mode of your phone or Home Assistant. Tabs on the phone, three columns on a larger screen.

## What you need

| | Required? | Tested with |
|---|---|---|
| Water-bath bottle warmer | yes | NUK Thermo 3in1 (100 W) |
| Smart plug with power metering (Zigbee, Wi-Fi, …) | yes | SONOFF S60ZBTPF via Zigbee2MQTT |
| Thermometer in the water bath | optional | SONOFF SNZB-02LD |
| Room thermometer | optional | any temperature sensor in Home Assistant |
| Home Assistant | 2025.2 or newer | |

Other water-bath warmers should work too, because BottlePilot learns the heater from the
plug's power reading. If you try one, please
[open an issue](https://github.com/BlackBird8018/ha-bottle-pilot/issues) and say how it went.

Details:

- A water-bath bottle warmer. BottlePilot was developed with the **NUK Thermo 3in1**.
  Leave its knob on *Babybottle*.
- A **smart plug with power metering**, set to report power as often as possible
  (every 5–10 s).
- **Optional:** a thermometer in the warmer's water bath and/or a room thermometer.
  You don't need them, but they make BottlePilot more accurate (see below).

## Installation

### HACS / Marketplace

BottlePilot is not in the default list yet, so add it by its link once:

- **Home Assistant 2026.11 or newer** (HACS is built in as the *Marketplace*):
  *Settings → Marketplace →* add a repository by link and enter
  `https://github.com/BlackBird8018/ha-bottle-pilot`.
- **Older versions with HACS:** HACS → ⋮ → *Custom repositories*, enter the same link
  and choose the type **Integration**.

Then:

1. Download **BottlePilot** and restart Home Assistant.
2. *Settings → Devices & services → Add integration* → **BottlePilot**.
3. Pick your plug and its power sensor, and choose whether you want to log nursing.

### Manual

Copy `custom_components/bottle_pilot` to `<config>/custom_components/` and restart.

### Updates

Update in HACS, then **restart Home Assistant**. Every integration with its own code
needs this, because Home Assistant only loads that code at startup. If the app still
looks the same afterwards, close the Companion app completely once or reload the browser.

## Using it

- **Sidebar:** *BottlePilot* appears in the Home Assistant sidebar.
- **Dashboard:** *Edit → Add card → BottlePilot*. Each screen is also available as its
  own card (*BottlePilot Wärmer*, *Protokoll*, *Statistik*).

```yaml
type: custom:bottle-pilot-card
view: all   # all | warmer | log | stats
```

- **Notifications:** choose your phones under *Configure*. The pushes have buttons such
  as *Taken out* and *Log*, so you don't have to open the app.

Everything else is under *Settings → Devices & services → BottlePilot → Configure*:
amounts, notification targets, reminder before the next feeding, target temperature,
keep-warm time, room and fridge temperature, and the optional thermometers.

## Getting more accurate: optional thermometers

Without extra sensors BottlePilot works with the plug alone. If you have thermometers
anyway, add them under *Configure*:

- **Bath thermometer** (a probe in the warmer's water bath): BottlePilot sees the real
  bath temperature during the run. After every run it also learns how much water is in
  your warmer and how your heater behaves. This makes later runs more accurate, even
  when the probe is no longer in.
  A bottle that is not from the fridge is taken to be as warm as the bath when you press
  start, so leave it in the water for a while before. This does not fit a cold bottle put
  into water that is already warm.
- **Room thermometer:** BottlePilot then knows how much heat gets lost and, without a bath
  thermometer, how warm the bottle is at the start. Together with the bath thermometer this is learned too.

BottlePilot only learns from runs that went normally, and it adjusts in small steps.
The sensor *Learned runs* on the device page shows how many runs it has learned from.
If you change your setup (another warmer, another bath probe), press *Reset learned
values*.

## Safety

- The NUK manual says not to run the warmer unattended from a timer or remote socket and
  to keep it warm for at most 20 minutes. BottlePilot limits keeping warm to 40 minutes (adjustable up to 60),
  stops if heating takes unusually long, and switches the plug off if Home Assistant
  restarts during warming. **You remain responsible for the bottle: always check the
  temperature on your wrist before feeding.**
- Set the plug's *power-on behaviour* to **off**, so it doesn't switch on by itself after
  a power cut.
- Always fill the warmer with water before starting.

## Automations

Entities for the status, the bottle temperature, the ready time, the next feeding and
today's amount are available for your own automations, as well as these actions:
`bottle_pilot.start`, `bottle_pilot.stop`, `bottle_pilot.set_preferences`,
`bottle_pilot.log_feeding`, `bottle_pilot.update_feeding`, `bottle_pilot.delete_feeding`,
`bottle_pilot.dismiss_suggestion`.

## How it works (for the curious)

The warmer's heating element is the thermometer: while it heats, its power falls with the
bath temperature, so the plug's power reading tells BottlePilot how warm the bath is. When
the warmer's own thermostat cuts out, that moment serves as a reference point, which is
learned again in every run because the knob has no scale. An energy balance of heater
plate, water bath and bottle then predicts the bottle temperature. BottlePilot switches
the plug off as soon as the heat already in the bath is enough to bring the bottle to the
target. If that turns out not to be enough, it heats again in short pulses.

## License

Copyright 2026 BlackBird8018. Licensed under the [Apache License 2.0](LICENSE).
