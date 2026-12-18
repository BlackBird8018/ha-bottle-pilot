<!--
SPDX-FileCopyrightText: 2026 BlackBird8018
SPDX-License-Identifier: Apache-2.0
-->

<img src="custom_components/bottle_pilot/brand/icon.png" alt="BottlePilot icon" width="96" align="right">

# BottlePilot – warm the baby bottle from bed with Home Assistant

BottlePilot turns a simple water-bath bottle warmer (developed with the NUK Thermo 3in1)
on a smart plug with power metering into a bottle warmer that knows when the bottle is
ready. It also keeps a simple feeding log and predicts the next feeding.

> **Status: 0.1 – first version.** The control uses the measurements from the first
> reference runs (90 ml). Calibration runs with 30/60/120 ml and fridge-cold bottles
> follow; until then the temperature estimate can be off by a degree or two.
> Always check the temperature before feeding.

**Languages:** Deutsch · English (follows the language set in Home Assistant)

## How it works

Only the plug is needed during operation – no thermometer in the bottle or the bath:

- **The heating element is the thermometer.** While it heats, its power falls with the
  bath temperature (about P = 130 W − 0.47 W/K × T). BottlePilot reads the bath
  temperature from the plug's power.
- **The NUK cut-off is a reference point.** When the warmer's own thermostat switches
  off although the plug is on, the last power reading tells the bath temperature at
  that moment. The knob has no scale and the same mark can mean 49 °C or 63 °C, so
  BottlePilot learns the cut-off in every run and uses it for the next one.
- **An energy balance does the rest.** Heater plate, water bath and bottle are modelled
  as three heat stores. BottlePilot switches the plug off as soon as the heat already in
  the bath is enough to bring the bottle to the target – so it does not overshoot.

### Optional thermometers

Two thermometers can be added in the options; without them everything runs on the plug
alone.

- **Bath thermometer** (a probe in the NUK's water bath): replaces the estimated bath
  temperature during the run. After every run BottlePilot compares its model with the
  probe and learns how much water is in the bath and the exact power line of your
  heater. This also makes later runs without the probe more accurate.
- **Room thermometer**: the room temperature for the heat loss and as the start
  temperature of the bottle. Together with the bath thermometer the heat loss is learned
  as well.

Learning is careful: a run only counts if it heated long enough and the model fits it
well, values stay within bounds and one run moves them only part of the way. The
diagnostic sensor *Learned runs* shows the learned values, the button *Reset learned
values* goes back to the defaults.

## Modes

| Mode | What happens |
|---|---|
| **Express** | Heats as fast as possible. Push "Take the bottle out" at 37 °C, warning if it gets too warm. |
| **Precise** | Brings the bottle to 37–38 °C without overshooting, pushes "Bottle is ready" and keeps it warm (max. 20 min). |

The default is to warm **water** for formula powder. Milk works the same way.

## Feeding log and statistics

- New feeding with one button: time wheel (for logging afterwards), left/right in the
  order nursed, bottle amount.
- Tap an entry to edit it, swipe left to delete it.
- Next-feeding window from your own rhythm (day and night separately) and the side to
  start with next time.
- Nursing can be switched off completely in the options – then there are no breast
  buttons and no side suggestion, bottle only.

## Safety

- The NUK manual says not to run the warmer from a timer or remote socket unattended and
  to keep warm for at most 20 minutes. BottlePilot limits keeping warm to 20 minutes,
  stops on unusually long heating and switches the plug off after a Home Assistant
  restart during warming. **You remain responsible for the bottle: always check the
  temperature on your wrist before feeding.**
- Set the plug's *power-on behaviour* to **off**, so it does not switch on by itself
  after a power cut.
- Always fill the warmer with water before starting.

## Installation

### Marketplace / HACS

1. Open HACS → ⋮ → *Custom repositories*
2. Add `https://github.com/BlackBird8018/ha-bottle-pilot` as type **Integration**
3. Download **BottlePilot** and restart Home Assistant
4. *Settings → Devices & services → Add integration* → **BottlePilot**

### Manual

Copy `custom_components/bottle_pilot` to `<config>/custom_components/` and restart.

## Configuration

| Field | Required | Purpose |
|---|---|---|
| Plug | yes | The smart plug of the warmer |
| Power | yes | Power sensor of that plug (report interval as short as possible, ~5–10 s) |
| Log nursing | – | Off = bottle only |

Under *Configure*: amounts (default 30, 60, 90, 120 ml), push targets (Companion app),
reminder before the next feeding, target temperature, keep-warm time, room and fridge
temperature, knob cut-off temperature, optional bath and room thermometers.

## Interface

- **Sidebar:** *BottlePilot* appears in the sidebar – tabs on the phone, three columns on
  iPad and Mac.
- **Dashboard card:** *Edit → Add card → BottlePilot*.

```yaml
type: custom:bottle-pilot-card
view: all   # all | warmer | log | stats
```

- **Single cards:** each screen is also its own ready-made card in the card picker
  (*BottlePilot Wärmer*, *BottlePilot Protokoll*, *BottlePilot Statistik*). They share the
  code of the full card, so every update reaches them too.

```yaml
type: custom:bottle-pilot-stats-card   # or bottle-pilot-warmer-card, bottle-pilot-log-card
```

## Actions

`bottle_pilot.start`, `bottle_pilot.stop`, `bottle_pilot.set_preferences`,
`bottle_pilot.log_feeding`, `bottle_pilot.update_feeding`, `bottle_pilot.delete_feeding`,
`bottle_pilot.dismiss_suggestion`.

When you end a run yourself (plug off by hand, *Taken out* in the app or the notification),
BottlePilot offers the feeding for the log, prefilled with the time and the warmed amount.

## License

Copyright 2026 BlackBird8018. Licensed under the [Apache License 2.0](LICENSE).
