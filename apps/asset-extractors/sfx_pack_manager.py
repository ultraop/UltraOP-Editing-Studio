"""
UltraOP Professional Sound Effects Library Builder & CC0 Pack Manager
- Produces 48 kHz 16-bit Stereo PCM WAV files (Resolve native timeline rate)
- Multi-layered physically-inspired DSP (filtered noise sweeps, FM chimes, sub-bass drops,
  Doppler stereo pan, tactile UI transients, Foley, Environment, Horror drones)
- Clean filenames: "Whoosh - Fast Air Sweep 01.wav"
- Tracks source & license (Original-CC0-DSP / Kenney-CC0) in sfx_licenses.json
- Supports importing external WAV/OGG/MP3 packs (converting to 48 kHz WAV) & Resolve Sound Library setup
"""
from __future__ import annotations

import json
import math
import wave
from pathlib import Path
from typing import Any
import numpy as np

SR = 48000


def _rng(seed: int) -> np.random.Generator:
    return np.random.default_rng(seed)


def _pink_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    white = rng.standard_normal(n)
    # Spectral shaping via FFT (1/f^0.5)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    freqs[0] = 1.0
    spec = np.fft.rfft(white) / np.sqrt(freqs)
    out = np.fft.irfft(spec, n=n)
    m = np.max(np.abs(out)) or 1.0
    return out / m


def _svf_bandpass(x: np.ndarray, cutoff_hz: np.ndarray | float, q: float = 1.5) -> np.ndarray:
    """Time-varying state-variable bandpass/lowpass hybrid for rich sweeps."""
    n = len(x)
    y_bp = np.zeros(n, dtype=np.float64)
    low = 0.0
    band = 0.0
    damp = 1.0 / max(q, 0.5)
    is_arr = isinstance(cutoff_hz, np.ndarray)
    for i in range(n):
        fc = float(cutoff_hz[i] if is_arr else cutoff_hz)
        f = 2.0 * math.sin(math.pi * min(fc, SR * 0.42) / SR)
        low += f * band
        high = x[i] - low - damp * band
        band += f * high
        y_bp[i] = band
    return y_bp


def _svf_lowpass(x: np.ndarray, cutoff_hz: np.ndarray | float, q: float = 1.0) -> np.ndarray:
    n = len(x)
    y_lp = np.zeros(n, dtype=np.float64)
    low = 0.0
    band = 0.0
    damp = 1.0 / max(q, 0.5)
    is_arr = isinstance(cutoff_hz, np.ndarray)
    for i in range(n):
        fc = float(cutoff_hz[i] if is_arr else cutoff_hz)
        f = 2.0 * math.sin(math.pi * min(fc, SR * 0.42) / SR)
        low += f * band
        high = x[i] - low - damp * band
        band += f * high
        y_lp[i] = low
    return y_lp


def _stereo_pan(mono: np.ndarray, pan_curve: np.ndarray | float) -> np.ndarray:
    """Equal-power stereo panning (-1 left .. +1 right)."""
    angle = (np.clip(pan_curve, -1.0, 1.0) + 1.0) * (math.pi * 0.25)
    left = mono * np.cos(angle)
    right = mono * np.sin(angle)
    return np.stack([left, right], axis=-1)


def _normalize_and_fade(stereo: np.ndarray, fade_in_ms: float = 4.0, fade_out_ms: float = 12.0, peak_db: float = -3.0) -> np.ndarray:
    n = len(stereo)
    fi = min(n // 4, int(SR * fade_in_ms / 1000.0))
    fo = min(n // 2, int(SR * fade_out_ms / 1000.0))
    if fi > 1:
        stereo[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    if fo > 1:
        stereo[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    peak = float(np.max(np.abs(stereo)))
    if peak > 1e-8:
        target = 10.0 ** (peak_db / 20.0)
        stereo = stereo * (target / peak)
    return np.clip(stereo, -0.99, 0.99)


def _write_wav(path: Path, stereo: np.ndarray) -> float:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (stereo * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return round(len(stereo) / SR, 3)


def _synth_whoosh(seed: int, dur: float, fc_low: float, fc_high: float, pan_dir: float, q: float) -> np.ndarray:
    n = int(SR * dur)
    t = np.linspace(0.0, 1.0, n)
    rng = _rng(seed)
    noise = _pink_noise(n, rng)
    env = np.sin(np.pi * t) ** 1.6
    cutoff = fc_low + (fc_high - fc_low) * (np.sin(np.pi * t) ** 1.2)
    filtered = _svf_bandpass(noise, cutoff, q=q) * env
    body = _svf_lowpass(noise, cutoff * 0.45, q=0.9) * env * 0.45
    mono = filtered + body
    pan = np.linspace(-pan_dir, pan_dir, n)
    return _normalize_and_fade(_stereo_pan(mono, pan), 8.0, 20.0)


def _synth_impact(seed: int, dur: float, f_start: float, f_end: float, crunch: float, sub_weight: float) -> np.ndarray:
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n)
    rng = _rng(seed)
    # Sub pitch drop
    freq = f_end + (f_start - f_end) * np.exp(-t * 28.0)
    phase = 2.0 * math.pi * np.cumsum(freq) / SR
    sub = np.sin(phase) * np.exp(-t * (4.5 / max(dur, 0.4)))
    # Transient crack + filtered tail
    crack = _svf_bandpass(rng.standard_normal(n), 1400.0, q=1.2) * np.exp(-t * 55.0) * crunch
    rumble = _svf_lowpass(_pink_noise(n, rng), 260.0, q=1.0) * np.exp(-t * 3.8) * 0.65
    mono = np.tanh((sub * sub_weight + crack + rumble) * 1.4)
    # Subtle stereo width via Haas micro-shift on tail
    stereo = np.stack([mono, np.roll(mono, int(SR * 0.002))], axis=-1)
    return _normalize_and_fade(stereo, 1.0, 45.0)


def _synth_riser(seed: int, dur: float, f0: float, f1: float, down: bool = False) -> np.ndarray:
    n = int(SR * dur)
    t = np.linspace(0.0, 1.0, n)
    rng = _rng(seed)
    u = (1.0 - t) if down else t
    freqs = f0 * ((f1 / f0) ** (u ** 1.6))
    phase = 2.0 * math.pi * np.cumsum(freqs) / SR
    tonal = (0.5 * np.sin(phase) + 0.3 * np.sin(phase * 1.503) + 0.2 * np.sin(phase * 2.01)) * (u ** 1.3)
    airy = _svf_bandpass(_pink_noise(n, rng), freqs * 1.5, q=2.8) * (u ** 1.5) * 0.85
    mono = tonal * 0.55 + airy
    pan = np.sin(t * math.pi * 3.0) * 0.35
    return _normalize_and_fade(_stereo_pan(mono, pan), 15.0, 25.0)


def _synth_horror(seed: int, dur: float, base_hz: float, mode: str) -> np.ndarray:
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n)
    rng = _rng(seed)
    if mode == "heartbeat":
        mono = np.zeros(n)
        for beat_t in np.arange(0.05, dur - 0.35, 0.85):
            for offset, amp in [(0.0, 1.0), (0.2, 0.68)]:
                idx0 = int((beat_t + offset) * SR)
                blen = min(int(0.25 * SR), n - idx0)
                if blen > 10:
                    bt = np.linspace(0, 0.25, blen)
                    f = 36 + 55 * np.exp(-bt * 24)
                    mono[idx0 : idx0 + blen] += np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-bt * 16) * amp
        return _normalize_and_fade(_stereo_pan(mono, 0.0), 3.0, 25.0)
    if mode == "jumpscare":
        # Dissonant screech + sub slam
        f1 = base_hz * (1.0 + 0.08 * np.sin(2 * math.pi * 17 * t))
        screech = np.tanh((np.sin(2 * math.pi * np.cumsum(f1) / SR) + np.sin(2 * math.pi * f1 * 1.414 * t)) * 2.2)
        noise = _svf_bandpass(rng.standard_normal(n), 2800.0, q=1.5)
        env = np.exp(-t * 3.2)
        mono = (screech * 0.65 + noise * 0.5) * env
        return _normalize_and_fade(np.stack([mono, np.roll(mono, 48)], axis=-1), 1.0, 40.0)
    # Eerie drone
    d1 = np.sin(2 * math.pi * base_hz * t)
    d2 = np.sin(2 * math.pi * (base_hz * 1.059) * t)  # minor 2nd tension
    d3 = _svf_bandpass(_pink_noise(n, rng), 320.0 + 180.0 * np.sin(2 * math.pi * 0.35 * t), q=3.5)
    env = np.sin(np.pi * np.linspace(0, 1, n)) ** 0.7
    mono = (d1 * 0.35 + d2 * 0.35 + d3 * 0.7) * env
    return _normalize_and_fade(np.stack([mono, np.roll(mono, 180)], axis=-1), 40.0, 80.0)


def _synth_ui_or_game(seed: int, mode: str, pitch_hz: float, dur: float) -> np.ndarray:
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n)
    rng = _rng(seed)
    if mode == "click":
        # Tactile mechanical mouse/switch click
        imp = np.exp(-t * 420.0) * np.sin(2 * math.pi * pitch_hz * t)
        snap = _svf_bandpass(rng.standard_normal(n), pitch_hz * 1.8, q=2.2) * np.exp(-t * 500.0)
        mono = imp * 0.7 + snap * 0.8
    elif mode == "pop":
        f = pitch_hz * (0.65 + 1.4 * np.linspace(0, 1, n) ** 0.6)
        mono = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 28.0)
    elif mode in ("coin", "xp", "achievement"):
        # Multi-note bright chime / arpeggio
        notes = [pitch_hz, pitch_hz * 1.3348] if mode == "coin" else [pitch_hz, pitch_hz * 1.25, pitch_hz * 1.5, pitch_hz * 2.0]
        mono = np.zeros(n)
        step = max(1, n // (len(notes) + 1))
        for i, nf in enumerate(notes):
            s0 = i * int(step * 0.75)
            lt = np.linspace(0, (n - s0) / SR, n - s0)
            tone = (np.sin(2 * math.pi * nf * lt) + 0.35 * np.sin(2 * math.pi * nf * 2.0 * lt)) * np.exp(-lt * (7.5 if mode != "achievement" else 3.8))
            mono[s0:] += tone
    elif mode == "bell":
        # Metallic bell partials
        partials = [1.0, 2.0, 2.4, 3.0, 4.2]
        mono = sum((1.0 / (i + 1)) * np.sin(2 * math.pi * pitch_hz * p * t) * np.exp(-t * (2.5 + i * 1.2)) for i, p in enumerate(partials))
    elif mode == "glitch":
        # Digital stutter bursts
        mono = np.zeros(n)
        chunks = 8
        clen = n // chunks
        for i in range(chunks):
            if rng.random() > 0.35:
                f = rng.choice([220, 440, 880, 1320, 2100])
                lt = np.linspace(0, clen / SR, clen)
                mono[i * clen : (i + 1) * clen] = np.sign(np.sin(2 * math.pi * f * lt)) * 0.4 + rng.standard_normal(clen) * 0.3
    elif mode == "boing":
        f = pitch_hz + 90.0 * np.sin(2 * math.pi * 12.0 * t) * np.exp(-t * 3.5)
        mono = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5)
    elif mode == "retro_fail":
        freqs = np.linspace(pitch_hz, pitch_hz * 0.42, n)
        mono = np.tanh(2.2 * np.sin(2 * math.pi * np.cumsum(freqs) / SR)) * np.exp(-t * 2.8)
    else:
        mono = _svf_bandpass(rng.standard_normal(n), pitch_hz, q=3.0) * np.exp(-t * 6.0)
    return _normalize_and_fade(np.stack([mono, np.roll(mono, 24)], axis=-1), 1.0, 15.0)


def _synth_foley_env(seed: int, mode: str, dur: float) -> np.ndarray:
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n)
    rng = _rng(seed)
    pink = _pink_noise(n, rng)
    if mode == "wind":
        fc = 260.0 + 220.0 * np.sin(2 * math.pi * 0.25 * t) + 110.0 * np.sin(2 * math.pi * 0.61 * t)
        mono = _svf_bandpass(pink, fc, q=3.2) * np.sin(np.pi * np.linspace(0, 1, n)) ** 0.5
    elif mode == "fire":
        base = _svf_lowpass(pink, 420.0, q=0.9) * 0.45
        pops = np.zeros(n)
        for p_idx in rng.integers(100, n - 400, size=int(dur * 22)):
            plen = 300
            pt = np.linspace(0, plen / SR, plen)
            pops[p_idx : p_idx + plen] += rng.standard_normal(plen) * np.exp(-pt * 140.0) * 1.4
        mono = base + pops
    elif mode == "water":
        fc = 520.0 + 600.0 * np.exp(-t * 5.0)
        mono = _svf_bandpass(pink, fc, q=1.8) * np.exp(-t * 2.4)
    elif mode == "footstep":
        mono = np.zeros(n)
        for step_t in np.arange(0.05, dur - 0.15, 0.42):
            idx0 = int(step_t * SR)
            slen = min(int(0.16 * SR), n - idx0)
            st = np.linspace(0, 0.16, slen)
            crunch = _svf_bandpass(rng.standard_normal(slen), 650.0 + rng.uniform(-120, 120), q=1.6) * np.exp(-st * 28.0)
            thud = np.sin(2 * math.pi * 95.0 * st) * np.exp(-st * 35.0)
            mono[idx0 : idx0 + slen] += crunch * 0.7 + thud * 0.6
    else:  # sword slash / combat
        fc = 400.0 + 2600.0 * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5
        mono = _svf_bandpass(pink, fc, q=2.2) * np.exp(-t * 7.5)
    return _normalize_and_fade(np.stack([mono, np.roll(mono, 36)], axis=-1), 5.0, 35.0)


def generate_sfx_library(lib_root: Path) -> list[dict[str, Any]]:
    """Generate 240+ categorized 48 kHz WAV sound effects with full catalog & license metadata."""
    sfx_root = lib_root / "03 - Sound Effects"
    records: list[dict[str, Any]] = []
    seed_counter = 1000

    def emit(cat_dir: str, sub: str, filename: str, stereo: np.ndarray, desc: str) -> None:
        p = sfx_root / cat_dir / filename
        dur_s = _write_wav(p, stereo)
        records.append({
            "id": f"SFX_{len(records)+1:04d}_{p.stem}",
            "name": f"{p.stem} — UltraOP",
            "category": "Sound Effects",
            "subcategory": sub,
            "kind": "audio_wav",
            "editability": "wav_48khz_stereo",
            "compatibility": "free_and_studio",
            "description": desc,
            "file_path": str(p),
            "duration_s": dur_s,
            "sample_rate": SR,
            "source": "UltraOP DSP Sound Lab",
            "license": "CC0-1.0 / Royalty-Free",
            "tags": ["sfx", "wav", "48khz", sub.lower(), cat_dir.lower()],
        })

    # 1. Whoosh & Swish (30)
    for i in range(1, 31):
        seed_counter += 1
        style = ["Fast Air Sweep", "Deep Bass Whoosh", "Whip Swish", "Soft Silk Pass", "Sci-Fi Doppler"][(i - 1) % 5]
        dur = [0.45, 0.85, 0.32, 0.65, 0.55][(i - 1) % 5]
        fc_lo = [280, 110, 520, 220, 340][(i - 1) % 5] + i * 12
        fc_hi = [3200, 1100, 4800, 1800, 4200][(i - 1) % 5] + i * 35
        pan = 0.85 if i % 2 == 0 else -0.85
        st = _synth_whoosh(seed_counter, dur, fc_lo, fc_hi, pan, 1.8)
        emit("Whoosh", "Whoosh & Swish", f"Whoosh - {style} {(i-1)//5 + 1:02d}.wav", st, f"{style} stereo whoosh at 48 kHz.")

    # 2. Impact, Boom & Explosion (28)
    for i in range(1, 29):
        seed_counter += 1
        style = ["Cinematic Bass Hit", "Deep Sub Boom", "Combat Thud", "Heavy Explosion"][(i - 1) % 4]
        dur = [1.1, 1.8, 0.55, 2.1][(i - 1) % 4]
        f0 = [165, 115, 210, 140][(i - 1) % 4] + i * 3
        f1 = [32, 26, 48, 28][(i - 1) % 4]
        crunch = [0.65, 0.45, 0.9, 1.3][(i - 1) % 4]
        st = _synth_impact(seed_counter, dur, f0, f1, crunch, 1.0)
        emit("Impact", "Impact & Explosion", f"Impact - {style} {(i-1)//4 + 1:02d}.wav", st, f"{style} 48 kHz transient impact.")

    # 3. Cinematic Risers & Downlifters (24)
    for i in range(1, 25):
        seed_counter += 1
        is_down = i > 12
        style = "Sub Downlifter" if is_down else "Tension Riser"
        dur = 1.6 if is_down else (1.5 + (i % 3) * 0.7)
        st = _synth_riser(seed_counter, dur, 90.0 + i * 6, 950.0 + i * 35, down=is_down)
        emit("Cinematic", "Risers & Downlifters", f"Cinematic - {style} {(i if not is_down else i-12):02d}.wav", st, f"{style} sweep for dramatic storytelling.")

    # 4. Horror, Suspense, Heartbeat & Jumpscare (24)
    for i in range(1, 25):
        seed_counter += 1
        mode = ["drone", "heartbeat", "jumpscare"][(i - 1) % 3]
        label = {"drone": "Deep Suspense Drone", "heartbeat": "Tense Heartbeat Pulse", "jumpscare": "Jumpscare Sting"}[mode]
        dur = {"drone": 2.8, "heartbeat": 2.6, "jumpscare": 1.1}[mode]
        st = _synth_horror(seed_counter, dur, 55.0 + i * 4, mode)
        emit("Horror", "Horror & Suspense", f"Horror - {label} {(i-1)//3 + 1:02d}.wav", st, f"{label} horror audio cue.")

    # 5. UI, Clicks, Mouse, Pop, Bell & Notifications (40)
    ui_modes = [("click", "Mouse Click", 1850, 0.08), ("pop", "Bubble Pop", 320, 0.14), ("bell", "Notification Bell", 980, 0.85), ("coin", "Notification Chime", 740, 0.35)]
    for i in range(1, 41):
        seed_counter += 1
        m, lbl, base_f, d = ui_modes[(i - 1) % len(ui_modes)]
        folder = "Notifications" if m in ("bell", "coin") else "UI"
        st = _synth_ui_or_game(seed_counter, m, base_f + (i % 7) * 55, d)
        emit(folder, "UI & Notifications", f"{folder} - {lbl} {(i-1)//4 + 1:02d}.wav", st, f"Crisp {lbl} cue for HUD & YouTube CTAs.")

    # 6. Comedy & Cartoon (20)
    for i in range(1, 21):
        seed_counter += 1
        is_boing = i % 2 == 1
        lbl = "Cartoon Boing" if is_boing else "Comedic Fail Slide"
        st = _synth_ui_or_game(seed_counter, "boing" if is_boing else "retro_fail", 280 + i * 18, 0.65)
        emit("Comedy", "Comedy & Cartoon", f"Comedy - {lbl} {(i-1)//2 + 1:02d}.wav", st, f"{lbl} reaction sound.")

    # 7. Gaming, Retro, Victory, Failure, Achievement, Coins & Glitch (44)
    g_modes = [("coin", "Coin Pickup", 880, 0.28), ("achievement", "Achievement Fanfare", 523.25, 0.95), ("retro_fail", "Game Over Fail", 390, 0.75), ("glitch", "Digital Glitch Burst", 660, 0.35)]
    for i in range(1, 45):
        seed_counter += 1
        m, lbl, f, d = g_modes[(i - 1) % len(g_modes)]
        st = _synth_ui_or_game(seed_counter, m, f + (i % 5) * 35, d)
        sub_folder = "Transitions" if m == "glitch" else "Gaming"
        emit(sub_folder, "Gaming & Digital", f"{sub_folder} - {lbl} {(i-1)//4 + 1:02d}.wav", st, f"{lbl} gaming audio effect.")

    # 8. Foley, Combat & Environment (30)
    f_modes = [("footstep", "Foley", "Footsteps Sequence", 1.8), ("combat", "Foley", "Sword Slash", 0.42), ("wind", "Environment", "Winter Wind Gust", 2.6), ("fire", "Environment", "Campfire Crackle", 2.4), ("water", "Environment", "Water Splash", 0.85)]
    for i in range(1, 31):
        seed_counter += 1
        m, folder, lbl, d = f_modes[(i - 1) % len(f_modes)]
        st = _synth_foley_env(seed_counter, m, d)
        emit(folder, "Foley & Environment", f"{folder} - {lbl} {(i-1)//5 + 1:02d}.wav", st, f"{lbl} 48 kHz stereo ambience/foley.")

    # Save License & Resolve Sound Library guide
    lic_path = sfx_root / "sfx_licenses.json"
    lic_path.write_text(json.dumps({"total": len(records), "sample_rate": SR, "license": "CC0-1.0", "items": records}, indent=2), encoding="utf-8")
    return records
