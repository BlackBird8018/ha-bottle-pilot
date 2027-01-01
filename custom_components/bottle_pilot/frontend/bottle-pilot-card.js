// SPDX-FileCopyrightText: 2026 BlackBird8018
// SPDX-License-Identifier: Apache-2.0
/*
 * BottlePilot card and sidebar panel for Home Assistant.
 * Served and registered automatically by the integration.
 * No dependencies, no build step.
 */

const DOMAIN = "bottle_pilot";
const VERSION = "0.1.11";

const I18N = {
  en: {
    warmer: "Warmer", log: "Log", stats: "Statistics", bottle: "Bottle",
    phase_idle: "Ready", phase_heating: "Heating", phase_equalizing: "Equalizing", phase_ready: "Take out",
    phase_holding: "Keeping warm", phase_done: "Done",
    milk: "Bottle", ready_at: "Ready about {t}", min_left: "about {n} min left", take_out: "Take the bottle out now",
    warm_until: "Warm until {t}", finished: "Finished", from_fridge: "from the fridge", room_temp: "room temperature",
    bath: "Water bath {t} °C · {p} W", plug_missing: "Plug not reachable", manual: "Switched on by hand at {t}", adjust: "Adjust", adjust_done: "Done", suggest: "Log feeding?", suggest_log: "Log", suggest_edit: "Adjust", dismiss: "Dismiss", manual_hint: "Set amount and mode below, the time adjusts.",
    amount: "Amount", mode: "Mode", express: "Express", precise: "Precise",
    express_hint: "as fast as possible", precise_hint: "37–38 °C, kept warm",
    fridge: "From the fridge", start: "Warm bottle", stop: "Stop", taken_out: "Taken out",
    same_q: "Same bottle as before?", same_sub: "It is probably still about {t} °C warm.", same_yes: "Same bottle", same_no: "New bottle",
    next_meal: "Next feeding about {a}–{b}", next_meal_title: "Next feeding", next_side: "next side {s}", last_meal: "last {ml} ml at {t}",
    no_prediction: "Prediction after a few entries", left: "left", right: "right",
    meals_n: "{n}×", per_meal: "avg. {ml} ml", avg_week_title: "Last 7 days:", avg_week: "{n} feedings a day · avg. {ml} ml each",
    new_meal: "New feeding", today: "Today", yesterday: "Yesterday", hint_rows: "Tap to edit, swipe left to delete.",
    older_weeks: "Older weeks", week_n: "Week {n}", per_day_avg: "avg. {ml} ml/day", loading: "Loading…", week_failed: "Could not be loaded. Close and open again to retry.",
    empty_log: "No entries yet.", cancel: "Cancel", save: "Save", delete: "Delete", delete_entry: "Delete entry",
    now: "Now", ago: "{n} min ago", entry: "Entry {t}", nursed_hint: "Nursed – tap in order", only_bottle: "Not nursed, bottle only",
    first: "{a} first", first_then: "{a} first, then {b}", bottle_ml: "Bottle",
    feedings: "Feedings", gap: "Gap", avg7: "avg. 7 days", vs_yesterday: "{d} ml vs. yesterday", vs_yesterday_n: "{d} vs. yesterday", nursed_n: "{n} nursed",
    per_day: "Amount per day", last7: "last 7 days", gaps_text: "Nights about {n} apart, days about {d}.",
    not_set_up: "BottlePilot is not set up.", connecting: "Connecting…",
    view: "View", view_all: "All (tabs)", h: "h",
  },
  de: {
    warmer: "Wärmer", log: "Protokoll", stats: "Statistik", bottle: "Fläschchen",
    phase_idle: "Bereit", phase_heating: "Heizt", phase_equalizing: "Ausgleich", phase_ready: "Herausnehmen",
    phase_holding: "Warmhalten", phase_done: "Fertig",
    milk: "Fläschchen", ready_at: "Fertig ca. {t}", min_left: "noch etwa {n} Minuten", take_out: "Jetzt herausnehmen",
    warm_until: "Warm bis {t}", finished: "Fertig", from_fridge: "aus dem Kühlschrank", room_temp: "Raumtemperatur",
    bath: "Wasserbad {t} °C · {p} W", plug_missing: "Steckdose nicht erreichbar", manual: "Von Hand eingeschaltet um {t}", adjust: "Anpassen", adjust_done: "Fertig", suggest: "Mahlzeit eintragen?", suggest_log: "Eintragen", suggest_edit: "Anpassen", dismiss: "Verwerfen", manual_hint: "Menge und Modus unten anpassen, die Zeit rechnet sich neu.",
    amount: "Menge", mode: "Modus", express: "Express", precise: "Präzise",
    express_hint: "so schnell wie möglich", precise_hint: "37–38 °C, warmhalten",
    fridge: "Aus dem Kühlschrank", start: "Fläschchen wärmen", stop: "Stoppen", taken_out: "Herausgenommen",
    same_q: "Dasselbe Fläschchen wie eben?", same_sub: "Es ist vermutlich noch etwa {t} °C warm.", same_yes: "Dasselbe", same_no: "Neues Fläschchen",
    next_meal: "Nächste Mahlzeit ca. {a}–{b}", next_meal_title: "Nächste Mahlzeit", next_side: "nächste Seite {s}", last_meal: "zuletzt {ml} ml um {t}",
    no_prediction: "Vorhersage nach ein paar Einträgen", left: "links", right: "rechts",
    meals_n: "{n}×", per_meal: "Ø {ml} ml", avg_week_title: "Letzte 7 Tage:", avg_week: "{n} Mahlzeiten am Tag · Ø {ml} ml pro Mahlzeit",
    new_meal: "Neue Mahlzeit", today: "Heute", yesterday: "Gestern", hint_rows: "Antippen zum Bearbeiten, nach links wischen zum Löschen.",
    older_weeks: "Ältere Wochen", week_n: "KW {n}", per_day_avg: "Ø {ml} ml/Tag", loading: "Lädt…", week_failed: "Konnte nicht geladen werden. Zum Wiederholen zu- und wieder aufklappen.",
    empty_log: "Noch keine Einträge.", cancel: "Abbrechen", save: "Sichern", delete: "Löschen", delete_entry: "Eintrag löschen",
    now: "Jetzt", ago: "vor {n} Min.", entry: "Eintrag {t}", nursed_hint: "Gestillt – in der Reihenfolge antippen", only_bottle: "Nicht gestillt, nur Flasche",
    first: "{a} zuerst", first_then: "{a} zuerst, dann {b}", bottle_ml: "Flasche",
    feedings: "Mahlzeiten", gap: "Abstand", avg7: "Ø 7 Tage", vs_yesterday: "{d} ml zu gestern", vs_yesterday_n: "{d} zu gestern", nursed_n: "davon {n} gestillt",
    per_day: "Menge pro Tag", last7: "letzte 7 Tage", gaps_text: "Nachts liegen die Abstände bei Ø {n}, tagsüber bei Ø {d}.",
    not_set_up: "BottlePilot ist nicht eingerichtet.", connecting: "Verbinde…",
    view: "Ansicht", view_all: "Alles (Reiter)", h: "h",
  },
};

const ICONS = {
  warmer: '<path d="M10 2h4M10 2v3l-2 3v12a2 2 0 0 0 2 2h4a2 2 0 0 0 2-2V8l-2-3V2"/><path d="M8 13h8"/>',
  log: '<path d="M8 6h12M8 12h12M8 18h12"/><circle cx="4" cy="6" r="1"/><circle cx="4" cy="12" r="1"/><circle cx="4" cy="18" r="1"/>',
  stats: '<path d="M5 20V11M12 20V5M19 20v-7"/>',
  chevron: '<path d="M9 5l7 7-7 7"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
};
const VIEWS = ["warmer", "log", "stats"];
const ROW_H = 44;
const MIN_STEP = 5; // minute resolution of the time wheel

const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const pad = (n) => String(n).padStart(2, "0");
const hm = (d) => `${pad(d.getHours())}:${pad(d.getMinutes())}`;
const icon = (name, size = 24) =>
  `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name]}</svg>`;

const STYLE = `
:host{display:block;
/* colours:start - the only place with colour values, one name per purpose, same names in light and dark */
 --bp-bg:var(--primary-background-color,#F2F2F7);--bp-card:var(--card-background-color,#FFFFFF);
 --bp-text:var(--primary-text-color,#1C1C1E);--bp-muted:var(--secondary-text-color,#6B6762);--bp-sep:var(--divider-color,#E5E5EA);
 --bp-action:#A85C28;--bp-action-text:#A85C28;
 --bp-danger:#B54A3C;--bp-danger-text:#B54A3C;
 --bp-on-fill:#FFFFFF;
 --bp-selected:#F6E4D2;--bp-selected-text:#7A4317;
 --bp-success:#3F7A4C;--bp-neutral:#EFEDEB;
 --bp-chart:#E3964F;
 --bp-scrim:rgba(0,0,0,.35)}
:host([dark]){--bp-bg:#0D0A08;--bp-card:#1A1410;--bp-text:#E9DCCB;--bp-muted:#9D8C7A;--bp-sep:#2C231C;
 --bp-action:#96501F;--bp-action-text:#D08A45;
 --bp-danger:#963A29;--bp-danger-text:#D9786A;
 --bp-on-fill:#F3E6D6;
 --bp-selected:#40291A;--bp-selected-text:#E9C9A2;
 --bp-success:#93AD78;--bp-neutral:#30251C;
 --bp-chart:#C9782A}
/* colours:end */
:host{font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text",Inter,Roboto,sans-serif;color:var(--bp-text)}
*{box-sizing:border-box}
button{font:inherit;cursor:pointer;color:inherit}
button:disabled{opacity:.45;cursor:default}
button:focus-visible{outline:2px solid var(--bp-action-text);outline-offset:2px}
.app{position:relative;min-height:100%;background:var(--bp-bg)}
:host([fill]){height:100%}
:host([fill]) .app{height:100%;display:flex;flex-direction:column;overflow:hidden}
.shell{flex:1;min-height:0;display:flex;flex-direction:column}
.scroller{flex:1;min-height:0;overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch}
.pagehead{flex:none;padding:12px 16px 4px;background:var(--bp-bg)}
.pagehead h1{margin:0 4px}
.shell .tabs{position:static;flex:none}
.page{padding:16px;display:flex;flex-direction:column;gap:16px}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:20px;align-items:start;padding:24px}
.cols>.page{padding:0}
h1{margin:4px 4px 0;font-size:34px;font-weight:700;letter-spacing:-.4px}
h2{margin:0 4px;font-size:22px;font-weight:700}
.card{background:var(--bp-card);border-radius:20px;padding:16px;display:flex;flex-direction:column;gap:14px}
.sub{font-size:13px;color:var(--bp-muted)}
.cap{font-size:13px;color:var(--bp-muted);text-transform:uppercase;letter-spacing:.4px;padding:0 16px}
.status{position:relative;flex-direction:row;align-items:center;gap:20px;padding:40px 20px 20px}
.ring{position:relative;width:132px;height:132px;flex:none}
.ring .c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}
.ring .v{font-size:30px;font-weight:600;letter-spacing:-.5px}
.ring .bottle{color:var(--bp-action-text);opacity:.9}
.suggest{gap:12px;padding:14px 16px}
.suggest .acts{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.suggest .alt{border:0;border-radius:10px;height:40px;background:var(--bp-neutral);color:var(--bp-action-text);font-size:15px;font-weight:600}
.suggest .ic{width:36px;height:36px;border-radius:10px;background:var(--bp-selected);color:var(--bp-selected-text);display:flex;align-items:center;justify-content:center;flex:none}
.suggest .go{border:0;border-radius:10px;height:40px;background:var(--bp-action);color:var(--bp-on-fill);font-size:15px;font-weight:600;flex:none}
.suggest .x{border:0;background:var(--bp-neutral);width:28px;height:28px;border-radius:50%;color:var(--bp-muted);font-size:15px;line-height:28px;padding:0;flex:none}
.status .adjust{position:absolute;top:0;right:4px;height:44px;padding:0 12px;border:0;background:none;color:var(--bp-action-text);font-size:15px;font-weight:600}
.phase{font-size:13px;font-weight:600;text-transform:uppercase;letter-spacing:.4px}
.head{font-size:20px;font-weight:600;line-height:1.2}
.seg{display:grid;gap:2px;background:var(--bp-neutral);border-radius:10px;padding:2px}
.seg button{border:0;border-radius:8px;height:36px;background:transparent;font-size:15px;font-weight:600}
.seg button[aria-pressed=true]{background:var(--bp-selected);color:var(--bp-selected-text);box-shadow:inset 0 0 0 2px var(--bp-action-text)}
.sheet>.seg{background:var(--bp-card)}
.modes{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.modes button{border:2px solid transparent;border-radius:12px;background:var(--bp-neutral);padding:10px 6px;display:flex;flex-direction:column;align-items:center;gap:2px}
.modes button[aria-pressed=true]{border-color:var(--bp-action-text);background:var(--bp-selected);color:var(--bp-selected-text)}
.modes b{font-size:15px}.modes span{font-size:12px;color:var(--bp-muted)}.modes button[aria-pressed=true] span{color:inherit}
.row{display:flex;justify-content:space-between;align-items:center;gap:12px}
.toggle{width:51px;height:31px;border:0;border-radius:16px;background:var(--bp-neutral);box-shadow:inset 0 0 0 1.5px var(--bp-muted);position:relative;padding:0;flex:none}
.toggle[aria-checked=true]{background:var(--bp-success);box-shadow:none}
.toggle i{position:absolute;top:2px;left:2px;width:27px;height:27px;border-radius:50%;background:var(--bp-muted);transform:scale(.8);transition:left .15s}
.toggle[aria-checked=true] i{left:22px;background:var(--bp-card);transform:none}
.big{border:0;border-radius:14px;min-height:54px;color:var(--bp-on-fill);font-size:17px;font-weight:600;background:var(--bp-action)}
.big.stop{background:var(--bp-danger)}
.info{flex-direction:row;align-items:center;gap:12px;padding:14px 16px}
.info .ic{width:36px;height:36px;border-radius:10px;background:var(--bp-selected);color:var(--bp-selected-text);display:flex;align-items:center;justify-content:center;flex:none}
.day{display:flex;flex-direction:column;gap:8px}
.fold{width:100%;min-height:44px;display:flex;align-items:center;gap:8px;border:0;background:none;text-align:left}
.fold>span:first-child{flex:1;min-width:0}
.fold svg{flex:none;color:var(--bp-muted);transition:transform .15s}
.fold[aria-expanded=true] svg{transform:rotate(90deg)}
.cap.fold{margin:-12px 0}
.older{margin-top:8px;font-size:17px;font-weight:600}
.week{display:flex;flex-direction:column;gap:16px}
.week+.week{margin-top:-8px}
.week>.fold{background:var(--bp-card);border-radius:14px;padding:0 16px;min-height:48px;font-size:15px}
.days-in{display:flex;flex-direction:column;gap:16px;padding-bottom:12px}
.list{background:var(--bp-card);border-radius:14px;overflow:hidden}
.item{position:relative;display:flex;border-top:1px solid var(--bp-sep);touch-action:pan-y;overflow:hidden}
.item:first-child{border-top:0}
.item .main{flex:1;min-width:0;display:flex;align-items:center;gap:12px;padding:11px 16px;border:0;background:var(--bp-card);text-align:left;transition:transform .15s}
.item.swiped .main{transform:translateX(-88px)}
.item .del{position:absolute;right:0;top:0;bottom:0;width:88px;border:0;background:var(--bp-danger);color:var(--bp-on-fill);font-weight:600;transform:translateX(88px);transition:transform .15s}
.item.swiped .del{transform:none}
.t{font-size:15px;font-weight:600;width:46px;font-variant-numeric:tabular-nums}
.dots{display:flex;gap:6px;width:58px}
.dot{width:22px;height:22px;border-radius:50%;font-size:11px;font-weight:700;display:flex;align-items:center;justify-content:center;background:var(--bp-neutral);color:var(--bp-muted)}
.dot.on{background:var(--bp-selected);color:var(--bp-selected-text)}.dot.first{border:2px solid var(--bp-action-text)}
.ml{flex:1;font-size:15px;text-align:right}
.kpis{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.kpi{background:var(--bp-card);border-radius:16px;padding:12px;display:flex;flex-direction:column;gap:2px;min-width:0}
.kpi b{font-size:22px}.kpi .up{color:var(--bp-success)}
.timeline{position:relative;height:44px}
.timeline .ax{position:absolute;left:0;right:0;top:20px;height:4px;border-radius:2px;background:var(--bp-sep)}
.timeline .win{position:absolute;top:12px;height:20px;border-radius:6px;background:var(--bp-selected)}
.timeline .fd{position:absolute;top:16px;width:12px;height:12px;margin-left:-6px;border-radius:50%;background:var(--bp-chart);border:2px solid var(--bp-card)}
.timeline .now{position:absolute;top:6px;width:2px;height:32px;background:var(--bp-text)}
.ticks{display:flex;justify-content:space-between;font-size:11px;color:var(--bp-muted)}
.bars{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:10px;height:150px;align-items:end}
.bar{display:flex;flex-direction:column;align-items:center;gap:4px;justify-content:flex-end;height:100%;font-size:11px;color:var(--bp-muted)}
.bar div{width:100%;border-radius:6px 6px 2px 2px;background:var(--bp-chart);opacity:.4;min-height:2px}
.bar.today div{opacity:1}
.days{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:10px;font-size:11px;color:var(--bp-muted);text-align:center}
.tabs{position:sticky;bottom:0;display:grid;grid-template-columns:repeat(3,1fr);background:var(--bp-card);border-top:1px solid var(--bp-sep);padding:6px 0 calc(6px + env(safe-area-inset-bottom));z-index:2}
.tabs button{border:0;background:none;display:flex;flex-direction:column;align-items:center;gap:2px;font-size:10px;font-weight:500;color:var(--bp-muted)}
.tabs button[aria-current=page]{color:var(--bp-action-text)}
.cardtabs{margin:16px 16px 0}
.toolbar{flex:none;display:flex;align-items:center;height:56px;padding:0 4px;background:var(--app-header-background-color,var(--bp-bg));color:var(--app-header-text-color,var(--bp-text))}
.toolbar .title{font-size:20px;margin-left:8px}
.sheet-bg{position:fixed;inset:0;overscroll-behavior:contain;background:var(--bp-scrim);display:flex;flex-direction:column;justify-content:flex-end;align-items:center;z-index:10}
.sheet{width:100%;max-width:520px;max-height:92vh;overflow:auto;overscroll-behavior:contain;background:var(--bp-bg);border-radius:14px 14px 0 0;padding:8px 16px calc(24px + env(safe-area-inset-bottom));display:flex;flex-direction:column;gap:14px}
@media (min-width:700px){.sheet-bg{justify-content:center}.sheet{border-radius:14px}}
.grab{width:36px;height:5px;border-radius:3px;background:var(--bp-muted);opacity:.5;align-self:center}
.sheet .bar-top{display:flex;justify-content:space-between;align-items:center}
.sheet .bar-top button{border:0;background:none;color:var(--bp-action-text);font-size:17px;padding:4px 0}
.sheet .bar-top b{font-size:17px}
.wheel{position:relative;display:flex;justify-content:center;gap:0;background:var(--bp-card);border-radius:14px;padding:8px 12px}
.wheel .sel{position:absolute;left:12px;right:12px;top:calc(50% - ${ROW_H / 2}px);height:${ROW_H}px;border-radius:8px;background:var(--bp-neutral);pointer-events:none}
.wheel .col{position:relative;height:${ROW_H * 5}px;flex:1;min-width:0;overflow-y:scroll;overscroll-behavior:contain;touch-action:pan-y;scroll-snap-type:y mandatory;scrollbar-width:none;-webkit-mask-image:linear-gradient(transparent,black 30%,black 70%,transparent);mask-image:linear-gradient(transparent,black 30%,black 70%,transparent)}
.wheel .col::-webkit-scrollbar{display:none}
.wheel .col div{height:${ROW_H}px;line-height:${ROW_H}px;text-align:center;font-size:24px;font-variant-numeric:tabular-nums;scroll-snap-align:center}
.wheel .col .padd{scroll-snap-align:none}
.wheel .colon{align-self:center;flex:none;width:24px;text-align:center;font-size:24px;font-weight:600;pointer-events:none}
.breasts{display:flex;justify-content:center;gap:28px}
.breast{position:relative;width:68px;height:68px;border-radius:50%;border:3px dashed var(--bp-sep);background:var(--bp-neutral);font-size:24px;font-weight:700;color:var(--bp-muted)}
.breast.on{border:3px solid var(--bp-selected);background:var(--bp-selected);color:var(--bp-selected-text)}
.breast.first{border-color:var(--bp-action-text)}
.breast .n{position:absolute;top:-6px;right:-6px;min-width:24px;height:24px;border-radius:12px;background:var(--bp-action);color:var(--bp-on-fill);font-size:13px;line-height:24px}
.breast .n.second{background:var(--bp-neutral);color:var(--bp-text)}
.stepper{display:flex;align-items:center;gap:14px}
.stepper button{width:40px;height:40px;border:0;border-radius:50%;background:var(--bp-neutral);color:var(--bp-action-text);font-size:22px}
.stepper span{font-size:20px;font-weight:600;min-width:72px;text-align:center}
.danger{border:0;border-radius:14px;height:48px;background:var(--bp-card);color:var(--bp-danger-text);font-size:17px}
.msg{padding:24px;text-align:center;color:var(--bp-muted)}
`;

class BottlePilotView extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._data = null;
    this._tab = "warmer";
    this._sheet = null;
    this._swiped = null;
    this._folds = new Map(); // day or week -> opened or closed by the user
    this._weekLogs = new Map(); // entries of opened older weeks
    this._layout = "tabs"; // tabs | wide | card-tabs | single
    this._single = "warmer";
    this._toolbar = false;
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    this._updateDark();
    if (first) this._subscribe();
    if (this._menu) { this._menu.hass = hass; }
  }

  set narrow(v) { this._narrow = v; if (this._menu) this._menu.narrow = v; }

  configure({ layout, single, toolbar, entryId }) {
    this._layout = layout || "tabs";
    this._single = single || "warmer";
    this._toolbar = !!toolbar;
    this._entryId = entryId;
    this._render();
  }

  connectedCallback() {
    this._updateDark();
    if (this._hass && !this._unsub && !this._subscribing) this._subscribe();
    this._render();
  }

  disconnectedCallback() {
    if (this._unsub) { this._unsub.then((u) => u()).catch(() => {}); this._unsub = null; }
  }

  get _lang() {
    const l = (this._hass?.locale?.language || this._hass?.language || "en").split("-")[0];
    return I18N[l] ? l : "en";
  }

  _t(key, vars = {}) {
    let s = I18N[this._lang][key] ?? I18N.en[key] ?? key;
    for (const [k, v] of Object.entries(vars)) s = s.replace(`{${k}}`, v);
    return s;
  }

  _subscribe() {
    if (!this._hass?.connection || this._unsub) return;
    this._subscribing = true;
    const msg = { type: `${DOMAIN}/subscribe` };
    if (this._entryId) msg.config_entry_id = this._entryId;
    this._unsub = this._hass.connection.subscribeMessage((data) => {
      this._data = data;
      this._error = null;
      this._render();
    }, msg);
    this._unsub.catch((err) => {
      this._error = err?.code === "not_found" ? this._t("not_set_up") : String(err?.message || err);
      this._unsub = null;
      this._render();
    }).finally(() => { this._subscribing = false; });
  }

  _call(service, data = {}) {
    const payload = { ...data };
    if (this._data?.entry_id) payload.config_entry_id = this._data.entry_id;
    return this._hass.callService(DOMAIN, service, payload).catch((err) => {
      // eslint-disable-next-line no-alert
      console.error("BottlePilot", err);
      this._toast(err?.message || String(err));
    });
  }

  _toast(message) {
    this.dispatchEvent(new CustomEvent("hass-notification", { detail: { message }, bubbles: true, composed: true }));
  }

  // ---------- rendering ----------
  _render() {
    const root = this.shadowRoot;
    if (!root.querySelector("style")) {
      root.innerHTML = `<style>${STYLE}</style><div class="app"></div><div class="sheet-host"></div>`;
      root.addEventListener("click", (e) => this._onClick(e));
      root.addEventListener("pointerdown", (e) => this._onDown(e));
      root.addEventListener("pointermove", (e) => this._onMove(e));
      root.addEventListener("pointerup", (e) => this._onUp(e));
      root.addEventListener("pointercancel", () => { this._drag = null; });
      root.addEventListener("touchmove", (e) => this._blockBackgroundScroll(e), { passive: false });
      root.addEventListener("wheel", (e) => this._blockBackgroundScroll(e), { passive: false });
    }
    const app = root.querySelector(".app");
    const msg = this._error ? esc(this._error) : !this._data ? this._t("connecting") : null;
    if (msg != null) { app.dataset.key = ""; app.innerHTML = `<div class="msg">${msg}</div>`; return; }

    const fill = this.hasAttribute("fill") && (this._layout === "tabs" || this._layout === "wide");
    const key = `${this._layout}|${this._toolbar}|${fill}`;
    if (app.dataset.key !== key) {
      // Build the static frame once; data updates only refresh the content inside it,
      // so scrolling (incl. iOS momentum) is never interrupted by a re-render.
      app.dataset.key = key;
      const toolbar = this._toolbar ? `<div class="toolbar"><span class="menu"></span><span class="title">BottlePilot</span></div>` : "";
      if (fill && this._layout === "tabs") {
        app.innerHTML = `<div class="shell">${toolbar}<div class="pagehead"><h1></h1></div><div class="scroller"><div class="page"></div></div><nav class="tabs"></nav></div>`;
      } else if (fill) {
        app.innerHTML = `<div class="shell">${toolbar}<div class="scroller"><div class="cols"></div></div></div>`;
      } else {
        app.innerHTML = `${toolbar}<div class="content"></div>`;
      }
      if (this._toolbar) {
        if (!this._menu) this._menu = document.createElement("ha-menu-button");
        this._menu.hass = this._hass;
        this._menu.narrow = this._narrow;
        app.querySelector(".menu").appendChild(this._menu);
      }
      this._shownTab = null;
    }

    const title = (v) => this._t(v === "warmer" ? "bottle" : v);
    const view = (v, withTitle) => `<div class="page">${withTitle ? `<h1>${title(v)}</h1>` : ""}${this[`_${v}`]()}</div>`;
    if (fill && this._layout === "tabs") {
      const scroller = app.querySelector(".scroller");
      app.querySelector(".pagehead h1").textContent = title(this._tab);
      app.querySelector(".scroller .page").innerHTML = this[`_${this._tab}`]();
      app.querySelector(".tabs").innerHTML = VIEWS.map((v) =>
        `<button data-a="tab" data-v="${v}" ${this._tab === v ? 'aria-current="page"' : ""}>${icon(v, 26)}${this._t(v)}</button>`).join("");
      if (this._shownTab !== this._tab) { scroller.scrollTop = 0; this._shownTab = this._tab; }
    } else if (fill) {
      app.querySelector(".cols").innerHTML = VIEWS.map((v) => view(v, true)).join("");
    } else {
      let body;
      if (this._layout === "wide") {
        body = `<div class="cols">${VIEWS.map((v) => view(v, true)).join("")}</div>`;
      } else if (this._layout === "card-tabs") {
        body = `<div class="seg cardtabs" style="grid-template-columns:repeat(3,1fr)">${VIEWS.map((v) =>
          `<button data-a="tab" data-v="${v}" aria-pressed="${this._tab === v}">${this._t(v)}</button>`).join("")}</div>${view(this._tab, false)}`;
      } else if (this._layout === "single") {
        body = view(this._single, false);
      } else {
        body = `<div class="tabbed">${view(this._tab, true)}<nav class="tabs">${VIEWS.map((v) =>
          `<button data-a="tab" data-v="${v}" ${this._tab === v ? 'aria-current="page"' : ""}>${icon(v, 26)}${this._t(v)}</button>`).join("")}</nav></div>`;
      }
      app.querySelector(".content").innerHTML = body;
    }
  }

  // While the sheet is open, swipes must never scroll the page behind it.
  _blockBackgroundScroll(e) {
    if (!this._sheet) return;
    const path = e.composedPath();
    const inCol = path.some((n) => n.classList?.contains("col"));
    if (inCol) return;
    const sheet = this.shadowRoot.querySelector(".sheet");
    if (sheet && path.includes(sheet) && sheet.scrollHeight > sheet.clientHeight + 1) return;
    if (e.cancelable) e.preventDefault();
  }

  // The row hint is shown until the rows have been used once.
  _hintSeen(set = false) {
    const key = "bottle-pilot-hint-seen";
    try {
      if (set) localStorage.setItem(key, "1");
      return localStorage.getItem(key) === "1";
    } catch (_e) { return set; }
  }

  // The dark colours follow the dark mode of Home Assistant, which in turn follows the phone
  // (iOS "Automatic" switches at sunset and sunrise): warm, dimmed colours.
  _updateDark() {
    const dark = this._hass?.themes?.darkMode ?? window.matchMedia?.("(prefers-color-scheme: dark)").matches;
    this.toggleAttribute("dark", !!dark);
  }

  _fmtTime(iso) { return iso ? hm(new Date(iso)) : "–"; }

  _num(v, digits = 1) {
    return v == null ? "–" : Number(v).toLocaleString(this._hass?.locale?.language || this._lang, { minimumFractionDigits: digits, maximumFractionDigits: digits });
  }

  _dur(min) {
    if (min == null) return "–";
    const h = Math.floor(min / 60), m = Math.round(min % 60);
    return `${h} ${this._t("h")} ${pad(m)}`;
  }

  _warmer() {
    const d = this._data, w = d.warmer, run = w.running;
    const C = 2 * Math.PI * 56;
    const frac = run ? w.progress || 0 : 0;
    const phase = w.phase || "idle";
    const color = phase === "idle" || phase === "done" ? "var(--bp-muted)" : phase === "ready" || phase === "holding" ? "var(--bp-success)" : "var(--bp-chart)";
    let headline, sub;
    if (!run) {
      headline = `${d.volume} ml · ${this._t(d.mode)}`;
      sub = d.fridge ? this._t("from_fridge") : this._t("room_temp");
    } else if (phase === "ready") {
      headline = this._t("take_out"); sub = `${w.ml} ml · ${this._t(w.mode)}`;
    } else if (phase === "holding") {
      headline = this._t("warm_until", { t: this._fmtTime(w.done_at) }); sub = `${w.ml} ml · ${this._t(w.mode)}`;
    } else {
      headline = w.eta ? this._t("ready_at", { t: this._fmtTime(w.eta) }) : this._t(`phase_${phase}`);
      const left = w.eta ? Math.max(0, Math.round((new Date(w.eta) - Date.now()) / 60000)) : null;
      sub = left != null ? this._t("min_left", { n: left }) : "";
    }
    const plugLine = !w.plug_available ? this._t("plug_missing")
      : run ? this._t("bath", { t: this._num(w.bath), p: this._num(w.power, 0) })
      : "";
    // one-tap start: settings stay folded away unless asked for (or a hand-started run needs them)
    const showSettings = this._showSettings || (run && w.manual);
    // settings stay editable during a run: the integration recalculates it
    const dis = "";
    const n = d.volumes.length;
    const stats = d.stats;
    let nextLine = this._t("no_prediction"), nextSub = "";
    if (stats.next) nextLine = this._t("next_meal", { a: this._fmtTime(stats.next.start), b: this._fmtTime(stats.next.end) });
    if (d.nursing && stats.next_breast) nextSub = this._t("next_side", { s: this._t(stats.next_breast === "L" ? "left" : "right") });
    else if (stats.last) nextSub = this._t("last_meal", { ml: stats.last.ml, t: this._fmtTime(stats.last.time) });
    const warm = phase === "ready" || phase === "holding"; // taking the bottle out is the normal end, not a stop
    const sug = !run ? d.suggestion : null;
    // right after a run the water is still warm: only the user knows whether the bottle is new
    const ask = !run && this._askBottle && d.leftover;
    return `
      ${sug ? `<div class="card suggest" role="group" aria-label="${this._t("suggest")}">
        <div class="row" style="gap:12px">
          <div class="ic">${icon("log", 20)}</div>
          <div style="display:flex;flex-direction:column;gap:2px;flex:1;min-width:0">
            <span style="font-size:15px;font-weight:600">${this._t("suggest")}</span>
            <span class="sub">${this._fmtTime(sug.time)} · ${sug.ml} ml</span>
          </div>
          <button class="x" data-a="sug-x" aria-label="${this._t("dismiss")}">✕</button>
        </div>
        <div class="acts">
          <button class="alt" data-a="sug-edit">${this._t("suggest_edit")}</button>
          <button class="go" data-a="sug-log">${this._t("suggest_log")}</button>
        </div>
      </div>` : ""}
      <div class="card status">
        <div class="ring">
          <svg width="132" height="132" viewBox="0 0 132 132" aria-hidden="true">
            <circle cx="66" cy="66" r="56" fill="none" stroke="var(--bp-selected)" stroke-width="12"/>
            <circle cx="66" cy="66" r="56" fill="none" stroke="${color}" stroke-opacity="${frac > 0 ? 1 : 0}" stroke-width="12" stroke-linecap="round" stroke-dasharray="${(C * frac).toFixed(1)} ${C.toFixed(1)}" transform="rotate(-90 66 66)"/>
          </svg>
          <div class="c">${run ? `<span class="v">≈${this._num(w.bottle)}°</span><span class="sub">${this._t("milk")}</span>`
            : `<svg class="bottle" width="56" height="56" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS.warmer}</svg>`}</div>
        </div>
        <div style="display:flex;flex-direction:column;gap:6px;min-width:0">
          <span class="phase" style="color:${phase === "idle" || phase === "done" ? "var(--bp-muted)" : phase === "ready" || phase === "holding" ? "var(--bp-success)" : "var(--bp-action-text)"}">${this._t(`phase_${phase}`)}</span>
          <span class="head">${esc(headline)}</span>
          ${sub ? `<span class="sub" style="font-size:14px">${esc(sub)}</span>` : ""}
          ${plugLine ? `<span class="sub">${esc(plugLine)}</span>` : ""}
        </div>
        ${run && w.manual ? "" : `<button class="adjust" data-a="settings" aria-expanded="${!!showSettings}">${this._t(showSettings ? "adjust_done" : "adjust")}</button>`}
      </div>
      ${run && w.manual ? `<div class="card info">
        <div class="ic" style="background:var(--bp-selected);color:var(--bp-selected-text)">${icon("warmer", 20)}</div>
        <div style="display:flex;flex-direction:column;gap:2px;flex:1">
          <span style="font-size:15px;font-weight:600">${esc(this._t("manual", { t: this._fmtTime(w.started) }))}</span>
          <span class="sub">${this._t("manual_hint")}</span>
        </div>
      </div>` : ""}
      ${showSettings ? `<div class="card">
        <div style="display:flex;flex-direction:column;gap:8px">
          <span class="sub">${this._t("amount")}</span>
          <div class="seg" style="grid-template-columns:repeat(${n},minmax(0,1fr))">
            ${d.volumes.map((v) => `<button data-a="volume" data-v="${v}" aria-pressed="${(run ? w.ml : d.volume) === v}" ${dis}>${v} ml</button>`).join("")}
          </div>
        </div>
        <div style="display:flex;flex-direction:column;gap:8px">
          <span class="sub">${this._t("mode")}</span>
          <div class="modes">
            ${["express", "precise"].map((m) => `<button data-a="mode" data-v="${m}" aria-pressed="${(run ? w.mode : d.mode) === m}" ${dis}><b>${this._t(m)}</b><span>${this._t(`${m}_hint`)}</span></button>`).join("")}
          </div>
        </div>
        <div class="row" style="border-top:1px solid var(--bp-sep);padding-top:12px">
          <span style="font-size:16px">${this._t("fridge")}</span>
          <button class="toggle" role="switch" aria-label="${this._t("fridge")}" aria-checked="${d.fridge}" data-a="fridge" ${dis}><i></i></button>
        </div>
      </div>` : ""}
      ${run
        ? `<button class="big ${warm ? "" : "stop"}" data-a="stop">${this._t(warm ? "taken_out" : "stop")}</button>`
        : ask ? `<div class="card suggest" role="group" aria-label="${this._t("same_q")}">
        <div class="row" style="gap:12px">
          <div class="ic">${icon("warmer", 20)}</div>
          <div style="display:flex;flex-direction:column;gap:2px;flex:1;min-width:0">
            <span style="font-size:15px;font-weight:600">${this._t("same_q")}</span>
            <span class="sub">${esc(this._t("same_sub", { t: this._num(d.leftover.bottle, 0) }))}</span>
          </div>
          <button class="x" data-a="ask-x" aria-label="${this._t("cancel")}">✕</button>
        </div>
        <div class="acts">
          <button class="alt" data-a="start-same" ${w.plug_available ? "" : "disabled"}>${this._t("same_yes")}</button>
          <button class="go" data-a="start-new" ${w.plug_available ? "" : "disabled"}>${this._t("same_no")}</button>
        </div>
      </div>`
        : `<button class="big" data-a="start" ${w.plug_available ? "" : "disabled"}>${this._t("start")}</button>`}
      <div class="card info">
        <div class="ic">${icon("clock", 20)}</div>
        <div style="display:flex;flex-direction:column;gap:2px;flex:1">
          <span style="font-size:15px;font-weight:600">${esc(nextLine)}</span>
          ${nextSub ? `<span class="sub">${esc(nextSub)}</span>` : ""}
        </div>
      </div>`;
  }

  _dots(breasts) {
    if (!this._data.nursing) return "";
    if (!breasts) return `<span class="dots"></span>`; // not nursed: nothing to show
    return `<span class="dots">${["L", "R"].map((k) => {
      const i = breasts.indexOf(k);
      return `<span class="dot ${i >= 0 ? "on" : ""} ${i === 0 ? "first" : ""}">${k}</span>`;
    }).join("")}</span>`;
  }

  // average bottle amount per feeding; nursing-only entries (0 ml) do not count
  _perMeal(entries) {
    const bottles = entries.filter((e) => e.ml > 0);
    return bottles.length ? Math.round(bottles.reduce((a, e) => a + e.ml, 0) / bottles.length) : null;
  }

  // 6.7 feedings a day reads "6–7"; close to a whole number just that number
  _range(x) {
    const lo = Math.floor(x), f = x - lo;
    if (f < 0.15) return String(lo);
    if (f > 0.85) return String(lo + 1);
    return `${lo}–${lo + 1}`;
  }

  _log() {
    const d = this._data;
    const groups = new Map();
    const today = new Date(); today.setHours(0, 0, 0, 0);
    for (const e of d.log) {
      const t = new Date(e.time);
      const day = new Date(t); day.setHours(0, 0, 0, 0);
      const key = day.getTime();
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push(e);
    }
    const label = (key) => {
      const diff = Math.round((today.getTime() - key) / 86400000);
      if (diff === 0) return this._t("today");
      if (diff === 1) return this._t("yesterday");
      return new Date(key).toLocaleDateString(this._hass?.locale?.language || this._lang, { weekday: "long", day: "numeric", month: "numeric" });
    };
    let html = `<button class="big" data-a="new"><span style="font-size:24px;font-weight:500">+</span> ${this._t("new_meal")}</button>`;
    if (!d.log.length && !d.weeks?.length) return `${html}<div class="msg">${this._t("empty_log")}</div>`;
    // average of the last 7 complete days that have entries (today is not over yet)
    const week = [...groups].filter(([key]) => key < today.getTime() && key >= today.getTime() - 7 * 86400000);
    if (week.length) {
      const all = week.flatMap(([, e]) => e);
      const avg = this._perMeal(all);
      html += `<div class="sub" style="padding:0 16px;font-size:13px;display:flex;flex-direction:column;gap:2px">
        <span>${this._t("avg_week_title")}</span>
        <span style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(this._t("avg_week", { n: this._range(all.length / week.length), ml: avg ?? "–" }))}</span>
      </div>`;
    }
    let first = true;
    for (const [key, entries] of groups) {
      const hint = first && !this._hintSeen();
      html += this._logDay(key, entries, label(key), { fold: key < today.getTime(), open: true, hint });
      first = false;
    }
    if (d.weeks?.length) {
      html += `<h2 class="older">${this._t("older_weeks")}</h2>${d.weeks.map((w) => this._logWeek(w, label)).join("")}`;
    }
    return html;
  }

  // What the user opened or closed stays that way until the page is left.
  _isOpen(key, byDefault) { return this._folds.get(key) ?? byDefault; }

  _logDay(key, entries, label, { fold, open, hint }) {
    const total = entries.reduce((a, e) => a + e.ml, 0);
    const avg = this._perMeal(entries);
    const unit = (t) => esc(t).replace(/ ml\b/g, ' <span style="text-transform:none">ml</span>');
    const parts = [esc(label), unit(`${total} ml`), esc(this._t("meals_n", { n: entries.length }))];
    if (avg != null && entries.length > 1) parts.push(unit(this._t("per_meal", { ml: avg })));
    const shown = !fold || this._isOpen(`d${key}`, open);
    const head = `<span>${parts.join(" · ")}</span>`;
    return `<div class="day">
      ${fold ? `<button class="cap fold" data-a="fold" data-v="d${key}" data-open="${shown}" aria-expanded="${shown}">${head}${icon("chevron", 18)}</button>`
        : `<div class="cap">${head}</div>`}
      ${shown ? `<div class="list">${entries.map((e) => `
        <div class="item ${this._swiped === e.id ? "swiped" : ""}" data-id="${esc(e.id)}">
          <button class="main" data-a="edit" data-id="${esc(e.id)}">
            <span class="t">${this._fmtTime(e.time)}</span>${this._dots(e.breasts)}<span class="ml">${e.ml} ml</span>
          </button>
          <button class="del" data-a="delete" data-id="${esc(e.id)}" tabindex="${this._swiped === e.id ? 0 : -1}">${this._t("delete")}</button>
        </div>`).join("")}</div>` : ""}
      ${shown && hint ? `<span class="sub" style="padding:0 16px;font-size:12px">${this._t("hint_rows")}</span>` : ""}
    </div>`;
  }

  _logWeek(w, label) {
    const open = this._isOpen(`w${w.start}`, false);
    const from = new Date(`${w.start}T12:00:00`), to = new Date(`${w.end}T12:00:00`);
    const range = new Intl.DateTimeFormat(this._hass?.locale?.language || this._lang, { day: "numeric", month: "numeric" }).formatRange(from, to);
    // ISO week number: the week belongs to the year of its Thursday
    const thu = new Date(from); thu.setDate(thu.getDate() + 3);
    const no = 1 + Math.floor(Math.round((thu - new Date(thu.getFullYear(), 0, 1, 12)) / 86400000) / 7);
    let body = "";
    if (open) {
      const c = this._weekLog(w);
      const days = new Map();
      for (const e of c.log || []) {
        const day = new Date(e.time); day.setHours(0, 0, 0, 0);
        if (!days.has(day.getTime())) days.set(day.getTime(), []);
        days.get(day.getTime()).push(e);
      }
      body = c.log ? [...days].map(([key, entries]) => this._logDay(key, entries, label(key), { fold: true, open: false })).join("")
        : `<div class="msg">${this._t(c.failed ? "week_failed" : "loading")}</div>`;
    }
    return `<div class="week">
      <button class="fold" data-a="fold" data-v="w${w.start}" data-open="${open}" aria-expanded="${open}">
        <span><b>${this._t("week_n", { n: no })}</b> · ${esc(range)}</span>
        <span class="sub">${this._t("per_day_avg", { ml: Math.round(w.ml / w.days) })}</span>${icon("chevron", 18)}
      </button>${body ? `<div class="days-in">${body}</div>` : ""}
    </div>`;
  }

  // Entries of an opened week: loaded once, and again when something in it changed (rev).
  _weekLog(w) {
    const old = this._weekLogs.get(w.start);
    const same = old && old.rev === w.rev && old.end === w.end;
    if (same) return old;
    const c = { rev: w.rev, end: w.end, log: old?.log }; // keep showing the old entries meanwhile
    this._weekLogs.set(w.start, c);
    const msg = { type: `${DOMAIN}/log`, start: w.start, end: w.end };
    if (this._data.entry_id) msg.config_entry_id = this._data.entry_id;
    this._hass.connection.sendMessagePromise(msg)
      .then((log) => { c.log = log; })
      .catch((err) => { console.error("BottlePilot", err); c.failed = true; c.log = undefined; })
      .finally(() => { if (this._weekLogs.get(w.start) === c) this._render(); });
    return c;
  }

  _findEntry(id) {
    return [this._data.log, ...[...this._weekLogs.values()].map((c) => c.log || [])].flat().find((x) => x.id === id);
  }

  _stats() {
    const d = this._data, s = d.stats;
    // compare with yesterday up to the same time of day, not the whole day
    const diff = s.today_ml - (s.yesterday_same_time_ml ?? s.yesterday_ml);
    const cdiff = s.today_count - (s.yesterday_same_time_count ?? 0);
    const days = s.days;
    const max = Math.max(100, ...days.map((x) => x.ml));
    const wk = (iso) => new Date(`${iso}T12:00:00`).toLocaleDateString(this._hass?.locale?.language || this._lang, { weekday: "short" }).replace(".", "");
    // timeline: 18 h back, 6 h ahead
    const now = Date.now(), from = now - 18 * 3600e3, span = 24 * 3600e3;
    const x = (t) => `${(((t - from) / span) * 100).toFixed(1)}%`;
    const dots = d.log.map((e) => new Date(e.time).getTime()).filter((t) => t >= from && t <= now);
    let win = "";
    if (s.next) {
      const a = Math.max(from, new Date(s.next.start).getTime()), b = Math.min(from + span, new Date(s.next.end).getTime());
      if (b > a) win = `<div class="win" style="left:${x(a)};width:${(((b - a) / span) * 100).toFixed(1)}%"></div>`;
    }
    const ticks = [0, 6, 12, 18, 24].map((h) => `<span>${hm(new Date(from + h * 3600e3))}</span>`).join("");
    return `
      <div class="kpis">
        <div class="kpi"><span class="sub" style="font-size:12px">${this._t("today")}</span><b>${s.today_ml} ml</b>
          <span class="sub ${diff >= 0 ? "up" : ""}" style="font-size:12px">${this._t("vs_yesterday", { d: (diff >= 0 ? "+" : "") + diff })}</span></div>
        <div class="kpi"><span class="sub" style="font-size:12px">${this._t("feedings")}</span><b>${s.today_count}</b>
          <span class="sub" style="font-size:12px">${d.nursing ? this._t("nursed_n", { n: s.today_nursed }) : this._t("vs_yesterday_n", { d: (cdiff >= 0 ? "+" : "") + cdiff })}</span></div>
        <div class="kpi"><span class="sub" style="font-size:12px">${this._t("gap")}</span><b>${this._dur(s.gap_avg_min)}</b>
          <span class="sub" style="font-size:12px">${this._t("avg7")}</span></div>
      </div>
      <div class="card">
        <div class="row" style="align-items:baseline">
          <span style="font-size:17px;font-weight:600">${this._t("next_meal_title")}</span>
          <span style="font-size:15px;font-weight:600;color:var(--bp-action-text)">${s.next ? `${this._fmtTime(s.next.start)}–${this._fmtTime(s.next.end)}` : "–"}</span>
        </div>
        <div class="timeline"><div class="ax"></div>${win}${dots.map((t) => `<div class="fd" style="left:${x(t)}"></div>`).join("")}<div class="now" style="left:${x(now)}"></div></div>
        <div class="ticks">${ticks}</div>
        ${s.gap_night_min && s.gap_day_min ? `<span class="sub">${this._t("gaps_text", { n: this._dur(s.gap_night_min), d: this._dur(s.gap_day_min) })}</span>` : ""}
      </div>
      <div class="card">
        <div class="row" style="align-items:baseline"><span style="font-size:17px;font-weight:600">${this._t("per_day")}</span><span class="sub">${this._t("last7")}</span></div>
        <div class="bars">${days.map((x2, i) => `<div class="bar ${i === days.length - 1 ? "today" : ""}"><span>${x2.ml || ""}</span><div style="height:${Math.round((x2.ml / max) * 120)}px"></div></div>`).join("")}</div>
        <div class="days">${days.map((x2) => `<span>${esc(wk(x2.date))}</span>`).join("")}</div>
      </div>`;
  }

  // ---------- sheet (new / edit entry) ----------
  _openSheet(entry) {
    const step = MIN_STEP * 60000;
    // New entries start at "now", rounded to the minute grid.
    const t = entry ? new Date(entry.time) : new Date(Math.round(Date.now() / step) * step);
    const mi = Math.min(60 / MIN_STEP - 1, Math.round(t.getMinutes() / MIN_STEP));
    this._sheet = {
      id: entry?.id || null,
      base: t,
      h: t.getHours(),
      mi,
      // Keep an existing entry's exact minute unless the minute wheel is moved.
      m0: t.getMinutes(),
      mi0: mi,
      order: entry ? entry.breasts.split("") : (this._data.nursing && this._data.stats.next_breast ? [this._data.stats.next_breast] : []),
      ml: entry ? entry.ml : (this._data.log[0]?.ml ?? this._data.volume),
    };
    this._renderSheet(true);
  }

  _closeSheet() {
    this._sheet = null;
    this.shadowRoot.querySelector(".sheet-host").innerHTML = "";
  }

  _readWheel() {
    const s = this._sheet;
    const host = this.shadowRoot.querySelector(".sheet-host");
    const hc = host.querySelector('.col[data-col="h"]'), mc = host.querySelector('.col[data-col="m"]');
    if (hc) s.h = Math.min(23, Math.max(0, Math.round(hc.scrollTop / ROW_H)));
    if (mc) s.mi = Math.min(60 / MIN_STEP - 1, Math.max(0, Math.round(mc.scrollTop / ROW_H)));
  }

  _renderSheet(first = false) {
    const s = this._sheet;
    if (!first) this._readWheel();
    const host = this.shadowRoot.querySelector(".sheet-host");
    const nm = { L: this._t("left"), R: this._t("right") };
    const o = s.order;
    const hint = o.length === 0 ? this._t("only_bottle") : o.length === 1 ? this._t("first", { a: nm[o[0]] }) : this._t("first_then", { a: nm[o[0]], b: nm[o[1]] });
    const col = (name, count, mul = 1) => `<div class="col" data-col="${name}"><div class="padd"></div><div class="padd"></div>${
      Array.from({ length: count }, (_, i) => `<div data-a="pick" data-col="${name}" data-v="${i}">${pad(i * mul)}</div>`).join("")}<div class="padd"></div><div class="padd"></div></div>`;
    const title = s.id ? this._t("entry", { t: `${pad(s.h)}:${pad(this._sheetMin())}` }) : this._t("new_meal");
    host.innerHTML = `
      <div class="sheet-bg" data-a="sheet-bg">
        <div class="sheet" role="dialog" aria-modal="true" aria-label="${esc(title)}">
          <div class="grab"></div>
          <div class="bar-top"><button data-a="cancel">${this._t("cancel")}</button><b>${esc(title)}</b><button data-a="save" style="font-weight:600">${this._t("save")}</button></div>
          <div class="seg" style="grid-template-columns:repeat(3,1fr)">${[0, 15, 30].map((n) =>
            `<button data-a="quick" data-v="${n}">${n ? this._t("ago", { n }) : this._t("now")}</button>`).join("")}</div>
          <div class="wheel"><div class="sel"></div>${col("h", 24)}<span class="colon">:</span>${col("m", 60 / MIN_STEP, MIN_STEP)}</div>
          ${this._data.nursing ? `
          <div class="card" style="align-items:center;gap:10px">
            <span class="sub">${this._t("nursed_hint")}</span>
            <div class="breasts">${["L", "R"].map((k) => {
              const i = o.indexOf(k);
              return `<button class="breast ${i >= 0 ? "on" : ""} ${i === 0 ? "first" : ""}" data-a="breast" data-v="${k}" aria-pressed="${i >= 0}" aria-label="${nm[k]}">${k}${i >= 0 ? `<span class="n ${i === 1 ? "second" : ""}">${i + 1}</span>` : ""}</button>`;
            }).join("")}</div>
            <span class="sub">${esc(hint)}</span>
          </div>` : ""}
          <div class="card row" style="flex-direction:row;padding:10px 16px">
            <span style="font-size:15px">${this._t("bottle_ml")}</span>
            <div class="stepper"><button data-a="ml" data-v="-10" aria-label="-10 ml">−</button><span>${s.ml} ml</span><button data-a="ml" data-v="10" aria-label="+10 ml">+</button></div>
          </div>
          ${s.id ? `<button class="danger" data-a="delete-sheet">${this._t("delete_entry")}</button>` : ""}
        </div>
      </div>`;
    const hc = host.querySelector('.col[data-col="h"]'), mc = host.querySelector('.col[data-col="m"]');
    hc.scrollTop = s.h * ROW_H;
    mc.scrollTop = s.mi * ROW_H;
  }

  _sheetMin() {
    const s = this._sheet;
    return s.mi === s.mi0 ? s.m0 : s.mi * MIN_STEP;
  }

  _sheetTime() {
    const s = this._sheet;
    const t = new Date(s.base);
    t.setHours(s.h, this._sheetMin(), 0, 0);
    if (!s.id && t.getTime() - Date.now() > 5 * 60000) t.setDate(t.getDate() - 1); // logged after midnight
    return t;
  }

  async _saveSheet() {
    this._readWheel();
    const s = this._sheet;
    const data = { time: this._sheetTime().toISOString(), ml: s.ml };
    if (this._data.nursing) data.breasts = s.order.join("");
    this._closeSheet();
    if (s.id) await this._call("update_feeding", { id: s.id, ...data });
    else await this._call("log_feeding", data);
  }

  // ---------- events ----------
  _onClick(e) {
    const el = e.target.closest("[data-a]");
    if (!el || el.disabled) return;
    if (this._suppressClick) { this._suppressClick = false; return; }
    const a = el.dataset.a, v = el.dataset.v, id = el.dataset.id;
    switch (a) {
      case "tab": this._tab = v; this._swiped = null; this._render(); break;
      case "volume": this._call("set_preferences", { volume: Number(v) }); break;
      case "mode": this._call("set_preferences", { mode: v }); break;
      case "fridge": this._call("set_preferences", { fridge: !this._data.fridge }); break;
      case "start":
        this._showSettings = false;
        if (this._data.leftover && !this._data.fridge) { this._askBottle = true; this._render(); break; }
        this._call("start"); break;
      case "start-same": case "start-new":
        this._askBottle = false; this._call("start", { bottle: a === "start-same" ? "same" : "new" }); break;
      case "ask-x": this._askBottle = false; this._render(); break;
      case "sug-log": { const g = this._data.suggestion; this._call("log_feeding", { time: g.time, ml: g.ml, breasts: "" }); break; }
      case "sug-edit": { const g = this._data.suggestion; this._openSheet({ id: null, time: g.time, ml: g.ml, breasts: "" }); break; }
      case "sug-x": this._call("dismiss_suggestion"); break;
      case "settings": this._showSettings = !this._showSettings; this._render(); break;
      case "stop": this._call("stop"); break;
      case "new": this._swiped = null; this._openSheet(null); break;
      case "edit":
        this._hintSeen(true);
        if (this._swiped) { this._swiped = null; this._render(); break; }
        { const entry = this._findEntry(id); if (entry) this._openSheet(entry); }
        break;
      case "fold": {
        this._swiped = null;
        const open = el.dataset.open !== "true";
        this._folds.set(v, open);
        const c = this._weekLogs.get(v.slice(1));
        if (open && c?.failed) this._weekLogs.delete(v.slice(1)); // opening again tries again
        this._render();
        break;
      }
      case "delete": this._swiped = null; this._call("delete_feeding", { id }); break;
      case "sheet-bg": if (e.target === el) this._closeSheet(); break;
      case "cancel": this._closeSheet(); break;
      case "pick": el.parentElement.scrollTo({ top: Number(v) * ROW_H, behavior: "smooth" }); break;
      case "save": this._saveSheet(); break;
      case "quick": {
        const step = MIN_STEP * 60000;
        const t = new Date(Math.round((Date.now() - Number(v) * 60000) / step) * step);
        Object.assign(this._sheet, { base: t, h: t.getHours(), mi: t.getMinutes() / MIN_STEP, mi0: -1 });
        this._renderSheet(true);
        break;
      }
      case "delete-sheet": { const sid = this._sheet.id; this._closeSheet(); this._call("delete_feeding", { id: sid }); break; }
      case "breast": {
        const o = this._sheet.order;
        this._sheet.order = o.includes(v) ? o.filter((x) => x !== v) : o.concat(v);
        this._renderSheet();
        break;
      }
      case "ml": this._sheet.ml = Math.max(0, Math.min(500, this._sheet.ml + Number(v))); this._renderSheet(); break;
      default: break;
    }
  }

  _onDown(e) {
    const item = e.target.closest(".item");
    if (!item || e.target.closest(".del")) return;
    this._drag = { id: item.dataset.id, x: e.clientX, y: e.clientY, el: item.querySelector(".main"), moved: false };
  }

  _onMove(e) {
    const d = this._drag;
    if (!d) return;
    const dx = e.clientX - d.x, dy = e.clientY - d.y;
    if (!d.moved && Math.abs(dx) > 8 && Math.abs(dx) > Math.abs(dy)) d.moved = true;
    if (d.moved) d.el.style.transform = `translateX(${Math.min(0, Math.max(-120, dx + (this._swiped === d.id ? -88 : 0)))}px)`;
  }

  _onUp(e) {
    const d = this._drag;
    this._drag = null;
    if (!d || !d.moved) return;
    const dx = e.clientX - d.x;
    d.el.style.transform = "";
    this._suppressClick = true;
    setTimeout(() => { this._suppressClick = false; }, 50);
    if (dx < -40) { this._swiped = d.id; this._hintSeen(true); }
    else if (dx > 30 && this._swiped === d.id) this._swiped = null;
    this._render();
  }
}

customElements.define("bottle-pilot-view", BottlePilotView);

class BottlePilotCard extends HTMLElement {
  static getStubConfig() { return { view: "all" }; }

  static getConfigForm() {
    return {
      schema: [{
        name: "view",
        selector: { select: { mode: "dropdown", options: [
          { value: "all", label: "Wärmer · Protokoll · Statistik" },
          { value: "warmer", label: "Wärmer / Warmer" },
          { value: "log", label: "Protokoll / Log" },
          { value: "stats", label: "Statistik / Statistics" },
        ] } },
      }],
    };
  }

  setConfig(config) {
    this._config = { view: "all", ...config };
    if (!this._view) {
      this._card = document.createElement("ha-card");
      this._card.style.overflow = "hidden";
      this._view = document.createElement("bottle-pilot-view");
      this._card.appendChild(this._view);
      this.appendChild(this._card);
    }
    const v = this._config.view;
    this._view.configure({
      layout: v === "all" ? "card-tabs" : "single",
      single: VIEWS.includes(v) ? v : "warmer",
      entryId: this._config.config_entry_id,
    });
  }

  set hass(hass) { this._view.hass = hass; }

  getCardSize() { return 8; }

  getGridOptions() { return { columns: 12, rows: "auto", min_columns: 6 }; }
}

customElements.define("bottle-pilot-card", BottlePilotCard);

// One ready-made card per screen (same code as the full card, fixed view).
const SINGLE_CARDS = {
  warmer: { tag: "bottle-pilot-warmer-card", name: "BottlePilot Wärmer", description: "Warmer: amount, mode, start and status", rows: 8 },
  log: { tag: "bottle-pilot-log-card", name: "BottlePilot Protokoll", description: "Feeding log: add, edit and delete feedings", rows: 6 },
  stats: { tag: "bottle-pilot-stats-card", name: "BottlePilot Statistik", description: "Statistics: today, gaps and next feeding", rows: 6 },
};
for (const [view, def] of Object.entries(SINGLE_CARDS)) {
  customElements.define(def.tag, class extends BottlePilotCard {
    static getStubConfig() { return {}; }
    static getConfigForm() { return { schema: [] }; }
    setConfig(config) { super.setConfig({ ...config, view }); }
    getCardSize() { return def.rows; }
  });
}

class BottlePilotPanel extends HTMLElement {
  connectedCallback() {
    if (!this._view) {
      this.style.display = "block";
      this.style.overflow = "hidden";
      this.style.background = "var(--primary-background-color)";
      this._view = document.createElement("bottle-pilot-view");
      this._view.setAttribute("fill", "");
      this.appendChild(this._view);
      this._ro = new ResizeObserver(() => this._layout());
      this._ro.observe(this);
      this._onResize = () => this._fit();
      window.addEventListener("resize", this._onResize);
      window.visualViewport?.addEventListener("resize", this._onResize);
    }
    if (this._hass) this._view.hass = this._hass;
    if (this._narrow !== undefined) this._view.narrow = this._narrow;
    this._layout();
    this._fit();
    // the app shell may still be settling (safe areas, toolbar): measure again
    requestAnimationFrame(() => this._fit());
    setTimeout(() => this._fit(), 300);
  }

  disconnectedCallback() {
    this._ro?.disconnect(); this._ro = null;
    window.removeEventListener("resize", this._onResize);
    window.visualViewport?.removeEventListener("resize", this._onResize);
    this._view = null; this.innerHTML = "";
  }

  // Fill exactly the space Home Assistant leaves for the panel. 100vh/100dvh is too tall
  // in the companion app (status bar and safe areas), so the whole page scrolled and the
  // tab bar sat below the screen. Measure where the panel starts and what overflows.
  _fit() {
    if (!this._view || !this.isConnected) return;
    const vh = window.visualViewport?.height || window.innerHeight;
    const doc = document.scrollingElement || document.documentElement;
    const top = this.getBoundingClientRect().top + doc.scrollTop;
    let h = Math.max(320, Math.round(vh - top));
    this.style.height = `${h}px`;
    // whatever still makes the page scroll (padding of the app shell) comes off as well
    const extra = doc.scrollHeight - vh;
    if (extra > 0) { h = Math.max(320, h - extra); this.style.height = `${h}px`; }
    if (doc.scrollTop) doc.scrollTop = 0;
  }

  _layout() {
    if (!this._view) return;
    const wide = this.clientWidth >= 1000;
    const mode = wide ? "wide" : "tabs";
    if (mode !== this._mode) {
      this._mode = mode;
      this._view.configure({ layout: mode, toolbar: true });
    }
  }

  set hass(hass) { this._hass = hass; if (this._view) this._view.hass = hass; }
  set narrow(v) { this._narrow = v; if (this._view) this._view.narrow = v; }
  set panel(p) { this._panel = p; }
  set route(r) { this._route = r; }
}

customElements.define("bottle-pilot-panel", BottlePilotPanel);

window.customCards = window.customCards || [];
window.customCards.push({
  type: "bottle-pilot-card",
  name: "BottlePilot",
  description: "Bottle warmer, feeding log and statistics",
  preview: false,
  documentationURL: "https://github.com/BlackBird8018/ha-bottle-pilot",
});
for (const def of Object.values(SINGLE_CARDS)) {
  window.customCards.push({
    type: def.tag,
    name: def.name,
    description: def.description,
    preview: true,
    documentationURL: "https://github.com/BlackBird8018/ha-bottle-pilot",
  });
}

console.info(`%c BottlePilot ${VERSION} `, "font-weight:bold");
