"""
Shared deterministic Web Component runtime & manifest builder for DaVinci Resolve 21 OGraf templates.
Ensures 100% compliance with Resolve's OGrafLoader & lint-ograf.py:
- supportsRealTime: false, supportsNonRealTime: true
- v_bmd.duration + actionDurations (playAction + stopAction)
- Max 20 schema properties, lowercase hex patterns for colors, proper gddOptions for selects
- Deterministic _setFrame(seconds) driven exclusively by goToTime() & sorted setActionsSchedule()
- No Math.random(), no timers, no CSS animations, font preloading in load()
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

OG_SCHEMA_URL = "https://ograf.ebu.io/v1/specification/json-schemas/graphics/schema.json"

COMMON_RUNTIME_JS = r"""
function clamp(v, min, max) {
  return Math.max(min, Math.min(v, max));
}
function lerp(a, b, t) {
  return a + (b - a) * t;
}
function easeOutCubic(t) {
  const u = clamp(t, 0, 1);
  return 1 - Math.pow(1 - u, 3);
}
function easeInCubic(t) {
  const u = clamp(t, 0, 1);
  return u * u * u;
}
function easeOutBack(t, s = 1.70158) {
  const u = clamp(t, 0, 1) - 1;
  return 1 + (s + 1) * Math.pow(u, 3) + s * Math.pow(u, 2);
}
function easeOutElastic(t) {
  const u = clamp(t, 0, 1);
  if (u === 0 || u === 1) return u;
  return Math.pow(2, -10 * u) * Math.sin((u * 10 - 0.75) * ((2 * Math.PI) / 3)) + 1;
}
function seededRand(seed, idx) {
  let s = ((seed | 0) + (idx | 0) * 374761393) | 0;
  s = (s + 0x6d2b79f5) | 0;
  let t = Math.imul(s ^ (s >>> 15), 1 | s);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}
function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}
"""


def make_ograf_component_js(
    class_name: str,
    default_state: dict[str, Any],
    intro_ms: int,
    outro_ms: int,
    duration_s: float,
    css_text: str,
    html_template: str,
    apply_state_js: str,
    set_frame_js: str,
    fonts_preload: list[str] | None = None,
) -> str:
    """Assemble a compliant Resolve 21 OGraf HTMLElement module."""
    fonts_list = json.dumps(fonts_preload or ['700 32px "Segoe UI"', '800 40px "Arial"'])
    defaults_json = json.dumps(default_state, indent=2)

    return f"""// Auto-built UltraOP OGraf Web Component — Deterministic Non-Real-Time Renderer
const DEFAULT_STATE = {defaults_json};
const INTRO_SECONDS = {intro_ms / 1000.0:.3f};
const OUTRO_SECONDS = {outro_ms / 1000.0:.3f};
const DEFAULT_DURATION = {duration_s:.3f};
const PRELOAD_FONTS = {fonts_list};

{COMMON_RUNTIME_JS}

const STYLE_TEXT = `{css_text}`;

class {class_name} extends HTMLElement {{
  constructor() {{
    super();
    this._state = {{ ...DEFAULT_STATE }};
    this._initialData = {{}};
    this._currentStep = 0;
    this._schedule = [];
    this._renderCharacteristics = {{ resolution: {{ width: 1920, height: 1080 }}, frameRate: 30 }};
    this._elements = {{}};

    const root = this.attachShadow({{ mode: "open" }});
    const style = document.createElement("style");
    style.textContent = STYLE_TEXT;

    const scene = document.createElement("div");
    scene.className = "scene";
    scene.innerHTML = `{html_template}`;

    root.append(style, scene);
    this._scene = scene;
    this._root = root;
  }}

  async load(params) {{
    this._initialData = {{ ...(params?.data || {{}}) }};
    this._state = {{ ...DEFAULT_STATE, ...this._initialData }};
    if (params?.renderCharacteristics) {{
      this._renderCharacteristics = params.renderCharacteristics;
    }}
    this._schedule = [];
    this._currentStep = 1;

    if (typeof document !== "undefined" && document.fonts && document.fonts.load) {{
      await Promise.all(
        PRELOAD_FONTS.map((f) => document.fonts.load(f).catch(() => undefined))
      );
    }}

    this._applyState();
    this._setFrame(0);
    return {{ statusCode: 200 }};
  }}

  async dispose() {{
    if (this._scene && this._scene.parentNode) {{
      this._scene.remove();
    }}
    this._elements = {{}};
    return {{ statusCode: 200 }};
  }}

  async playAction(params) {{
    this._currentStep = params?.goto ?? 1;
    this._setFrame(params?.skipAnimation ? INTRO_SECONDS : 0);
    return {{ statusCode: 200, currentStep: this._currentStep }};
  }}

  async stopAction(params) {{
    this._currentStep = 0;
    this._setFrame(params?.skipAnimation ? -OUTRO_SECONDS : -0.001);
    return {{ statusCode: 200 }};
  }}

  async updateAction(params) {{
    this._state = {{ ...this._state, ...(params?.data || {{}}) }};
    this._applyState();
    const hasScheduleUpdate = this._schedule.some((e) => e?.action?.type === "updateAction");
    if (!hasScheduleUpdate) {{
      this._initialData = {{ ...this._initialData, ...(params?.data || {{}}) }};
    }}
    return {{ statusCode: 200 }};
  }}

  async customAction(params) {{
    return {{ statusCode: 200 }};
  }}

  async setActionsSchedule(payload) {{
    this._schedule = (payload?.schedule || []).slice().sort((a, b) => a.timestamp - b.timestamp);
    return {{ statusCode: 200 }};
  }}

  async goToTime(payload) {{
    const timestamp = payload?.timestamp ?? 0;
    this._state = {{ ...DEFAULT_STATE, ...this._initialData }};
    this._currentStep = 1;

    let lastPlayTimestamp = 0;
    let lastStopTimestamp = null;
    let hasExplicitPlay = false;

    for (const event of this._schedule) {{
      if (event.timestamp > timestamp) break;
      const type = event?.action?.type;
      const params = event?.action?.params;
      if (type === "updateAction") {{
        this._state = {{ ...this._state, ...(params?.data || {{}}) }};
      }} else if (type === "playAction") {{
        hasExplicitPlay = true;
        lastPlayTimestamp = event.timestamp;
        lastStopTimestamp = null;
        this._currentStep = 1;
      }} else if (type === "stopAction") {{
        lastStopTimestamp = event.timestamp;
        this._currentStep = 0;
      }}
    }}

    this._applyState();

    if (lastStopTimestamp !== null) {{
      const elapsed = Math.max(0, (timestamp - lastStopTimestamp) / 1000);
      const outTime = -Math.min(elapsed, OUTRO_SECONDS) - 1e-6;
      this._setFrame(outTime, timestamp / 1000);
    }} else if (hasExplicitPlay) {{
      const elapsed = Math.max(0, (timestamp - lastPlayTimestamp) / 1000);
      this._setFrame(elapsed, timestamp / 1000);
    }} else {{
      this._setFrame(timestamp / 1000, timestamp / 1000);
    }}
    return {{ statusCode: 200 }};
  }}

  _applyState() {{
    const s = this._state;
    const r = this._root;
    {apply_state_js}
  }}

  _setFrame(seconds, absSeconds = seconds) {{
    const s = this._state;
    const scene = this._scene;
    const r = this._root;
    {set_frame_js}
  }}
}}

export default {class_name};
"""


def make_ograf_manifest(
    gid: str,
    name: str,
    description: str,
    main_js: str,
    duration_s: float,
    play_ms: int,
    stop_ms: int,
    properties: dict[str, Any],
    required: list[str] | None = None,
) -> dict[str, Any]:
    if len(properties) > 20:
        raise ValueError(f"{gid}: OGraf allows max 20 properties, got {len(properties)}")

    return {
        "$schema": OG_SCHEMA_URL,
        "id": gid,
        "version": "1.0.0",
        "name": name,
        "description": description,
        "author": {"name": "UltraOP Editing Studio"},
        "main": main_js,
        "v_bmd": {"duration": duration_s},
        "stepCount": 1,
        "supportsRealTime": False,
        "supportsNonRealTime": True,
        "actionDurations": [
            {"type": "playAction", "duration": play_ms},
            {"type": "updateAction", "duration": 0},
            {"type": "stopAction", "duration": stop_ms},
        ],
        "schema": {
            "type": "object",
            "additionalProperties": False,
            "properties": properties,
            "required": required or [],
        },
        "renderRequirements": [
            {
                "resolution": {"width": {"ideal": 1920}, "height": {"ideal": 1080}},
                "frameRate": {"ideal": 60},
                "accessToPublicInternet": False,
            }
        ],
    }


def prop_str(title: str, default: str, multiline: bool = False) -> dict[str, Any]:
    return {
        "type": "string",
        "title": title,
        "gddType": "multi-line" if multiline else "single-line",
        "default": default,
    }


def prop_color(title: str, default_hex: str, alpha: bool = False) -> dict[str, Any]:
    hx = default_hex.lower()
    return {
        "type": "string",
        "title": title,
        "gddType": "color-rrggbbaa" if alpha else "color-rrggbb",
        "pattern": "^#[0-9a-f]{8}$" if alpha else "^#[0-9a-f]{6}$",
        "default": hx,
    }


def prop_select(title: str, options: list[tuple[str, str]], default: str) -> dict[str, Any]:
    values = [o[0] for o in options]
    labels = {o[0]: o[1] for o in options}
    return {
        "type": "string",
        "title": title,
        "gddType": "select",
        "enum": values,
        "gddOptions": {"labels": labels},
        "default": default,
    }


def prop_num(title: str, default: float, min_v: float, max_v: float, integer: bool = False) -> dict[str, Any]:
    return {
        "type": "integer" if integer else "number",
        "title": title,
        "minimum": min_v,
        "maximum": max_v,
        "default": default,
    }


def prop_bool(title: str, default: bool) -> dict[str, Any]:
    return {
        "type": "boolean",
        "title": title,
        "default": default,
    }


def prop_image(title: str, default: str = "") -> dict[str, Any]:
    return {
        "type": "string",
        "title": title,
        "gddType": "file-path/image-path",
        "default": default,
    }


def write_ograf_bundle(
    out_dir: Path,
    slug: str,
    manifest: dict[str, Any],
    js_code: str,
) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    m_path = out_dir / f"{slug}.ograf.json"
    j_path = out_dir / f"{slug}.js"
    m_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    j_path.write_text(js_code, encoding="utf-8")
    return m_path, j_path
