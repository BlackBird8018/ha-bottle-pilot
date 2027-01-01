# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""Constants for BottlePilot."""

from datetime import timedelta

DOMAIN = "bottle_pilot"

# Configuration (entities)
CONF_SWITCH = "switch_entity"
CONF_POWER = "power_entity"
CONF_BATH_TEMPERATURE = "bath_temperature_entity"
CONF_ROOM_TEMPERATURE = "room_temperature_entity"

# Options
CONF_NURSING = "nursing"
CONF_VOLUMES = "volumes"
CONF_ROOM_DEFAULT = "room_temperature"
CONF_FRIDGE_TEMPERATURE = "fridge_temperature"
CONF_TARGET = "target_temperature"
CONF_EXPRESS_PEAK = "express_peak"
CONF_HOLD_MINUTES = "hold_minutes"
CONF_KNOB_CUTOFF = "knob_cutoff"
CONF_NOTIFY_TARGETS = "notify_targets"
CONF_PREWARM_MINUTES = "prewarm_minutes"

DEFAULT_VOLUMES = "30, 60, 90, 120"
DEFAULT_ROOM = 21.0
DEFAULT_FRIDGE = 6.0
DEFAULT_TARGET = 37.5
DEFAULT_EXPRESS_PEAK = 45.0
DEFAULT_HOLD_MINUTES = 40  # NUK manual says 20; 40 is what a feeding really takes
MAX_HOLD_MINUTES = 60
DEFAULT_KNOB_CUTOFF = 49.0  # bath temperature at the NUK cut-off, knob on "Babyflasche"
DEFAULT_PREWARM_MINUTES = 0  # 0 = off

TICK = timedelta(seconds=5)
# a plug switched on within this many seconds of our own command is ours
OWN_SWITCH_GRACE = 10.0
# a plug switched on by hand longer ago than this is not taken over
MAX_ADOPT_AGE = timedelta(minutes=10)
# a suggested feeding (after taking the bottle out) is offered this long
SUGGESTION_TTL = timedelta(hours=2)
# below this progress a stop by hand counts as cancelled, not as taken out
SUGGEST_MIN_PROGRESS = 0.5
STORAGE_VERSION = 1
LOG_KEEP_DAYS = 2 * 366

SERVICE_START = "start"
SERVICE_STOP = "stop"
SERVICE_LOG_FEEDING = "log_feeding"
SERVICE_UPDATE_FEEDING = "update_feeding"
SERVICE_DELETE_FEEDING = "delete_feeding"
SERVICE_SET_PREFERENCES = "set_preferences"
SERVICE_DISMISS_SUGGESTION = "dismiss_suggestion"

ATTR_CONFIG_ENTRY_ID = "config_entry_id"
ATTR_VOLUME = "volume"
ATTR_MODE = "mode"
ATTR_FRIDGE = "fridge"
ATTR_BOTTLE = "bottle"
BOTTLE_SAME = "same"  # the bottle of the last run, possibly still warm
BOTTLE_NEW = "new"
ATTR_ID = "id"
ATTR_TIME = "time"
ATTR_BREASTS = "breasts"
ATTR_ML = "ml"

ACTION_STOP = "BOTTLE_PILOT_STOP"
ACTION_START = "BOTTLE_PILOT_START"
ACTION_LOG = "BOTTLE_PILOT_LOG"
