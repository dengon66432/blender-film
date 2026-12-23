# -*- coding: utf-8 -*-
"""Original procedural score + sound design + mix for 《成都 · 烟火与雪山》 (75s, 48kHz stereo).
All sounds are synthesized from scratch with numpy; no third-party samples or copyrighted music.
Outputs: audio/premix.wav, audio/stems/music.wav, audio/stems/sfx.wav, output/audio_mix.wav (-14 LUFS, -1 dBTP).
"""
import numpy as np, wave, math, random, subprocess, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SR = 48000
DUR = 75.0
N = int(SR * DUR)
FFMPEG = str(ROOT / "tools" / "ffmpeg.exe")
rng = np.random.default_rng(20261222)

# ----------------------------------------------------------------------------- utils
def midi(n):
    return 440.0 * (2.0 ** ((n - 69) / 12.0))

def env_ar(t, a=0.01, r=0.1, total=None):
    total = total if total is not None else float(t[-1] + 1.0 / SR)
    e = np.minimum(1.0, t / max(a, 1e-4))
    e *= np.minimum(1.0, np.maximum(0.0, (total - t) / max(r, 1e-4)))
    return e

def fft_filter(x, lo=None, hi=None, sr=SR):
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1.0 / sr)
    mask = np.ones_like(f)
    if lo is not None:
        mask *= 1.0 / (1.0 + (lo / np.maximum(f, 1e-6)) ** 4)
    if hi is not None:
        mask *= 1.0 / (1.0 + (f / max(hi, 1e-6)) ** 4)
    return np.fft.irfft(X * mask, n).astype(np.float32)

def stereo_pan(sig, pan=0.0):
    """mono -> stereo equal-power pan (-1..1)"""
    a = (pan + 1.0) * 0.25 * math.pi
    return np.stack([sig * math.cos(a), sig * math.sin(a)], axis=1).astype(np.float32)

def place(buf, sig, t0, gain=1.0, pan=0.0):
    """Add mono or stereo signal into stereo buffer at time t0 (seconds)."""
    i0 = int(round(t0 * SR))
    if i0 >= len(buf):
        return
    if sig.ndim == 1:
        s = stereo_pan(sig, pan)
    else:
        s = sig
    if i0 < 0:
        s = s[-i0:]; i0 = 0
    n = min(len(s), len(buf) - i0)
    if n <= 0:
        return
    buf[i0:i0 + n] += s[:n] * gain

def fade_buf(buf, t_in=0.05, t_out=0.05):
    n_in = int(t_in * SR); n_out = int(t_out * SR)
    if n_in > 0: buf[:n_in] *= np.linspace(0, 1, n_in)[:, None]
    if n_out > 0: buf[-n_out:] *= np.linspace(1, 0, n_out)[:, None]
    return buf

# ----------------------------------------------------------------------------- instruments
def pluck(freq, dur, amp=0.2, decay=1.4, bright=1.0, bend=0.006, vib=0.0, seed=0):
    r = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    f = freq * (1.0 + bend * np.exp(-t * 28.0)) * (1.0 + vib * np.sin(2 * np.pi * 5.0 * t) * np.minimum(1, t * 3))
    ph = 2 * np.pi * np.cumsum(f) / SR
    sig = np.zeros_like(t)
    for k in range(1, 10):
        if freq * k > SR * 0.42: break
        sig += (1.0 / (k ** bright)) * np.sin(k * ph + 0.31 * k * (seed % 3 + 1)) * np.exp(-t * (1.7 + 0.55 * k) / decay)
    env = (1 - np.exp(-t * 420.0)) * np.exp(-t / decay) * np.minimum(1.0, np.maximum(0.0, (dur - t) / 0.03))
    sig = sig * env
    click = fft_filter(r.standard_normal(len(t)), 1400, 7000) * np.exp(-t * 70.0) * 0.10
    return (amp * (sig + click)).astype(np.float32)

def flute(freq, dur, amp=0.16, vib=0.006, breath=0.08, attack=0.07, release=0.16, kind='dizi', seed=0):
    r = np.random.default_rng(seed + int(freq))
    t = np.arange(int(dur * SR)) / SR
    vd = vib * (1 - np.exp(-t * 3.2))
    f = freq * (1.0 + vd * np.sin(2 * np.pi * 5.1 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    if kind == 'dizi':
        sig = np.sin(ph) + 0.34 * np.sin(2 * ph + 0.3) + 0.16 * np.sin(3 * ph) + 0.07 * np.sin(4 * ph) + 0.03 * np.sin(5 * ph)
    else:
        sig = np.sin(ph) + 0.18 * np.sin(2 * ph + 0.2) + 0.06 * np.sin(3 * ph)
    noise = fft_filter(r.standard_normal(len(t)), 900 if kind == 'dizi' else 500, 5200) * breath * 2.2
    env = env_ar(t, attack, release, dur) * (0.86 + 0.14 * np.sin(2 * np.pi * 5.1 * t + 0.6))
    return (amp * env * (sig * 0.62 + noise)).astype(np.float32)

def erhu(freq, dur, amp=0.14, prev=None, vib=0.011, port=0.07, seed=0):
    r = np.random.default_rng(seed + int(freq))
    t = np.arange(int(dur * SR)) / SR
    glide = (prev / freq - 1.0) * np.exp(-t / port) if prev else 0.0
    f = freq * (1.0 + glide) * (1.0 + vib * np.sin(2 * np.pi * 6.0 * t) * (1 - np.exp(-t * 4)))
    ph = 2 * np.pi * np.cumsum(f) / SR
    sig = np.zeros_like(t)
    for k in range(1, 12):
        if freq * k > 5000: break
        sig += (1.0 / (k ** 1.05)) * np.sin(k * ph + 0.15 * k)
    sig = fft_filter(sig, 320, 3200)
    env = env_ar(t, 0.05, 0.16, dur)
    return (amp * env * sig * 0.75).astype(np.float32)

def epiano(freq, dur, amp=0.12, seed=0):
    t = np.arange(int(dur * SR)) / SR
    idx = 1.8 * np.exp(-t * 5.0)
    ph = 2 * np.pi * freq * t + idx * np.sin(2 * np.pi * freq * 2.0 * t)
    sig = np.sin(ph) + 0.2 * np.sin(2 * np.pi * freq * t + 0.2)
    env = (1 - np.exp(-t * 200)) * np.exp(-t * 1.3) * np.minimum(1.0, np.maximum(0.0, (dur - t) / 0.12))
    sig *= env * (0.85 + 0.15 * np.sin(2 * np.pi * 4.6 * t))
    return (amp * sig).astype(np.float32)

def pad(freqs, dur, amp=0.09, cutoff=1200.0, attack=0.9, release=1.4, detune=0.006, seed=0):
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros((n, 2), dtype=np.float32)
    for i, f in enumerate(freqs):
        for j, dt in enumerate((-detune, 0.0, detune)):
            ff = f * (1.0 + dt)
            ph = 2 * np.pi * ff * t + r.uniform(0, 6.28)
            s = np.zeros(n, dtype=np.float32)
            for k in range(1, 9):
                if ff * k > cutoff * 2.2: break
                s += (1.0 / k ** 1.15) * np.sin(k * ph + 0.2 * k)
            pan = (-0.55 + 0.55 * j) if i % 2 == 0 else (0.55 - 0.55 * j)
            out += stereo_pan(s, pan) * 0.33
    out = np.stack([fft_filter(out[:, 0], 60, cutoff), fft_filter(out[:, 1], 60, cutoff)], axis=1)
    env = env_ar(t, attack, release, dur)
    return (out * env[:, None] * amp).astype(np.float32)

def strings(freqs, dur, amp=0.1, cutoff=2600.0, attack=0.8, release=1.3, seed=0):
    r = np.random.default_rng(seed)
    n = int(dur * SR); t = np.arange(n) / SR
    out = np.zeros((n, 2), dtype=np.float32)
    for i, f in enumerate(freqs):
        for j, dt in enumerate((-0.008, -0.003, 0.003, 0.008)):
            ff = f * (1.0 + dt)
            vib = 1.0 + 0.0025 * np.sin(2 * np.pi * 5.2 * t + i + j)
            ph = 2 * np.pi * np.cumsum(ff * vib) / SR + r.uniform(0, 6.28)
            s = np.zeros(n, dtype=np.float32)
            for k in range(1, 11):
                if ff * k > cutoff * 2.0: break
                s += (1.0 / k ** 1.0) * np.sin(k * ph + 0.17 * k)
            pan = -0.7 + 1.4 * ((i * 4 + j) % 7) / 6.0
            out += stereo_pan(s, pan) * 0.25
    out = np.stack([fft_filter(out[:, 0], 80, cutoff), fft_filter(out[:, 1], 80, cutoff)], axis=1)
    env = env_ar(t, attack, release, dur)
    return (out * env[:, None] * amp).astype(np.float32)

def bass(freq, dur, amp=0.2, cutoff=260.0, seed=0):
    t = np.arange(int(dur * SR)) / SR
    sig = 0.65 * np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(2 * np.pi * 2 * freq * t)
    for k in range(1, 8):
        if freq * k > cutoff * 3: break
        sig += (0.45 / k) * np.sin(2 * np.pi * freq * k * t + 0.1 * k)
    sig = fft_filter(sig, 35, cutoff)
    env = (1 - np.exp(-t * 300)) * np.exp(-t * 1.8) * np.minimum(1.0, np.maximum(0.0, (dur - t) / 0.04))
    return (amp * sig * env).astype(np.float32)

def hum(freq, dur, amp=0.15, attack=0.25, release=0.5, seed=0):
    r = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    vib = 1.0 + 0.008 * np.sin(2 * np.pi * 5.0 * t) * (1 - np.exp(-t * 2.5))
    ph = 2 * np.pi * np.cumsum(freq * vib) / SR
    sig = np.sin(ph) + 0.38 * np.sin(2 * ph + 0.2) + 0.16 * np.sin(3 * ph + 0.4) + 0.06 * np.sin(4 * ph)
    sig = fft_filter(sig, 300, 1600)
    air = fft_filter(r.standard_normal(len(t)), 1200, 4500) * 0.05
    env = env_ar(t, attack, release, dur)
    return (amp * env * (sig * 0.8 + air)).astype(np.float32)

def gong(freq=105.0, dur=2.6, amp=0.28, seed=0):
    r = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    sig = np.zeros_like(t)
    ratios = [1.0, 1.47, 2.03, 2.56, 3.17, 3.86, 4.72, 5.71, 6.9]
    for i, ra in enumerate(ratios):
        f = freq * ra
        d = 0.75 + 0.35 * i
        sig += (1.0 / (1.0 + 0.55 * i)) * (np.sin(2 * np.pi * f * t + 0.2 * i) + 0.55 * np.sin(2 * np.pi * f * 1.006 * t + 0.7 * i)) * np.exp(-t * d)
    sig += fft_filter(r.standard_normal(len(t)), 300, 3500) * np.exp(-t * 18.0) * 0.5
    env = (1 - np.exp(-t * 80.0)) * np.minimum(1.0, np.maximum(0.0, (dur - t) / 0.3))
    return (amp * sig * env * 0.5).astype(np.float32)

def cymbal(dur=0.5, amp=0.18, seed=0):
    r = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    noise = fft_filter(r.standard_normal(len(t)), 2800, 12000)
    sig = noise * np.exp(-t * 9.0) * 0.8
    for i, f in enumerate((3100, 4050, 5230, 6680, 8120)):
        sig += 0.25 * np.sin(2 * np.pi * f * t + i) * np.exp(-t * (10 + i * 2.0))
    env = (1 - np.exp(-t * 500)) * np.minimum(1.0, np.maximum(0.0, (dur - t) / 0.03))
    return (amp * sig * env * 0.6).astype(np.float32)

def drum_low(amp=0.4, f0=115.0, dur=0.7, seed=0):
    r = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    f = 46.0 + (f0 - 46.0) * np.exp(-t * 16.0)
    ph = 2 * np.pi * np.cumsum(f) / SR
    sig = np.sin(ph) * np.exp(-t * 5.5) + 0.25 * fft_filter(r.standard_normal(len(t)), 80, 600) * np.exp(-t * 28.0)
    env = (1 - np.exp(-t * 350)) * np.minimum(1.0, np.maximum(0.0, (dur - t) / 0.08))
    return (amp * sig * env).astype(np.float32)

def kick(amp=0.38, seed=0):
    r = np.random.default_rng(seed)
    t = np.arange(int(0.45 * SR)) / SR
    f = 46.0 + 105.0 * np.exp(-t * 30.0)
    ph = 2 * np.pi * np.cumsum(f) / SR
    sig = np.sin(ph) * np.exp(-t * 9.5)
    sig += fft_filter(r.standard_normal(len(t)), 800, 5000) * np.exp(-t * 150.0) * 0.18
    return (amp * sig * (1 - np.exp(-t * 800))).astype(np.float32)

def snare(amp=0.22, seed=0):
    r = np.random.default_rng(seed)
    t = np.arange(int(0.32 * SR)) / SR
    sig = fft_filter(r.standard_normal(len(t)), 1100, 7500) * np.exp(-t * 18.0) * 0.85
    sig += 0.5 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 22.0)
    return (amp * sig * (1 - np.exp(-t * 600))).astype(np.float32)

def clap(amp=0.22, seed=0):
    r = np.random.default_rng(23 + seed)
    t = np.arange(int(0.35 * SR)) / SR
    sig = np.zeros_like(t)
    for d in (0.0, 0.011, 0.023):
        td = np.maximum(0.0, t - d)
        sig += fft_filter(r.standard_normal(len(t)), 900, 4500) * np.exp(-td * 65.0) * (t >= d)
    sig += fft_filter(r.standard_normal(len(t)), 900, 4000) * np.exp(-t * 14.0) * 0.35
    return (amp * sig * 0.55).astype(np.float32)

def hat(amp=0.1, open_=False, seed=0):
    r = np.random.default_rng(seed)
    dur = 0.22 if open_ else 0.07
    t = np.arange(int(dur * SR)) / SR
    sig = fft_filter(r.standard_normal(len(t)), 6500, 14000) * np.exp(-t * (14.0 if open_ else 55.0))
    return (amp * sig * (1 - np.exp(-t * 900))).astype(np.float32)

def shaker(amp=0.08, seed=0):
    r = np.random.default_rng(seed)
    t = np.arange(int(0.09 * SR)) / SR
    sig = fft_filter(r.standard_normal(len(t)), 3500, 11000) * np.sin(np.pi * np.minimum(1, t / 0.09)) ** 1.5
    return (amp * sig).astype(np.float32)

def woodblock(freq=880.0, amp=0.15, seed=0):
    t = np.arange(int(0.09 * SR)) / SR
    sig = (np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(2 * np.pi * freq * 1.63 * t)) * np.exp(-t * 55.0)
    return (amp * sig).astype(np.float32)

def clink(partials=(1850, 2680, 4120), dur=0.7, amp=0.14, seed=0):
    t = np.arange(int(dur * SR)) / SR
    sig = np.zeros_like(t)
    for i, f in enumerate(partials):
        sig += (1.0 / (1 + 0.6 * i)) * np.sin(2 * np.pi * f * t + i) * np.exp(-t * (7.0 + 3.5 * i))
    return (amp * sig * (1 - np.exp(-t * 1200))).astype(np.float32)

def bubble(f0=220.0, dur=0.09, amp=0.2, rise=2.2):
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (1.0 + rise * t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = (1 - np.exp(-t * 400)) * np.exp(-t * (4.5 / dur))
    return (amp * np.sin(ph) * env).astype(np.float32)

def pop(f0=150.0, dur=0.22, amp=0.45, seed=0):
    r = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (1.0 + 2.8 * (t / dur) ** 0.7)
    ph = 2 * np.pi * np.cumsum(f) / SR
    sig = np.sin(ph) * np.exp(-t * 18.0)
    sig += fft_filter(r.standard_normal(len(t)), 500, 3500) * np.exp(-t * 55.0) * 0.35
    return (amp * sig * (1 - np.exp(-t * 1500))).astype(np.float32)

def chirp(f0=2800.0, f1=3800.0, dur=0.12, amp=0.1):
    t = np.arange(int(dur * SR)) / SR
    f = f0 + (f1 - f0) * (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.sin(np.pi * np.minimum(1, t / dur)) ** 1.2
    return (amp * np.sin(ph) * env).astype(np.float32)

def whoosh(dur=0.6, amp=0.2, f_lo=300, f_hi=6000, seed=0):
    r = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    noise = r.standard_normal(len(t)).astype(np.float32)
    # sweeping band approx: crossfade low and high passed noises
    lo = fft_filter(noise, f_lo, f_lo * 3)
    hi = fft_filter(noise, f_hi * 0.4, f_hi)
    x = t / dur
    sig = lo * (1 - x) + hi * x
    env = np.sin(np.pi * np.minimum(1, x)) ** 1.6
    return (amp * sig * env).astype(np.float32)

# ----------------------------------------------------------------------------- chords / motif
CHORDS = {
    'Dm': [50, 57, 62, 65], 'F': [53, 60, 65, 69], 'C': [48, 55, 60, 64],
    'G': [55, 62, 67, 71], 'Am': [45, 52, 57, 60], 'Bb': [46, 53, 58, 62],
    'Dm_hi': [57, 62, 65, 69], 'F_hi': [60, 65, 69, 72],
}
BASS = {'Dm': 38, 'F': 41, 'C': 36, 'G': 43, 'Am': 45, 'Bb': 34}
MOTIF = [62, 64, 67, 69]  # D4 E4 G4 A4
MOTIF_VARS = [[62, 64, 67, 69], [69, 67, 64, 62], [62, 64, 69, 72], [67, 69, 74, 72], [69, 67, 64, 67], [62, 67, 69, 74]]

# ----------------------------------------------------------------------------- buffers
music = np.zeros((N, 2), dtype=np.float32)
sfx = np.zeros((N, 2), dtype=np.float32)

def pad_chord(chord, t0, dur, amp=0.085, cutoff=1100, attack=0.8, release=1.2, seed=0, src=None):
    place(src if src is not None else music, pad([midi(n) for n in CHORDS[chord]], dur, amp, cutoff, attack, release, seed=seed), t0)

def bass_note(note, t0, dur, amp=0.2, cutoff=260, src=None):
    place(src if src is not None else music, bass(midi(note), dur, amp, cutoff), t0)

def add_pluck(note, t0, amp=0.2, decay=1.4, bright=1.1, kind='guzheng', dur=None, pan=0.0, src=None, bend=0.006):
    f = midi(note)
    dur = dur or min(2.2, decay * 2.2)
    sig = pluck(f, dur, amp, decay, bright, bend=bend, seed=int(t0 * 100) + note)
    place(src if src is not None else music, sig, t0, 1.0, pan)

def add_flute(note, t0, dur, amp=0.14, kind='dizi', pan=0.15, src=None, vib=0.006):
    place(src if src is not None else music, flute(midi(note), dur, amp, vib=vib, kind=kind, seed=int(t0 * 10) + note), t0, 1.0, pan)

def add_erhu(note, t0, dur, amp=0.14, prev=None, pan=-0.1, src=None):
    place(src if src is not None else music, erhu(midi(note), dur, amp, midi(prev) if prev else None, seed=int(t0 * 10)), t0, 1.0, pan)

def add_epiano(note, t0, dur, amp=0.1, pan=0.0, src=None):
    place(src if src is not None else music, epiano(midi(note), dur, amp), t0, 1.0, pan)

def add_bass(note, t0, dur, amp=0.22, cutoff=260, src=None):
    place(src if src is not None else music, bass(midi(note), dur, amp, cutoff), t0, 1.0, 0.0)

def add_kick(t, amp=0.38, src=None):
    place(src if src is not None else music, kick(amp, seed=int(t * 50)), t, 1.0, 0.0)

def add_snare(t, amp=0.2, src=None, pan=0.05):
    place(src if src is not None else music, snare(amp, seed=int(t * 50)), t, 1.0, pan)

def add_clap(t, amp=0.2, src=None, pan=-0.05):
    place(src if src is not None else music, clap(amp, seed=int(t * 50)), t, 1.0, pan)

def add_hat(t, amp=0.09, open_=False, src=None, pan=0.25):
    place(src if src is not None else music, hat(amp, open_, seed=int(t * 70)), t, 1.0, pan)

def add_shaker(t, amp=0.07, src=None, pan=-0.3):
    place(src if src is not None else music, shaker(amp, seed=int(t * 60)), t, 1.0, pan)

def add_drum_low(t, amp=0.35, f0=110, src=None):
    place(src if src is not None else music, drum_low(amp, f0, seed=int(t * 30)), t, 1.0, 0.0)

def add_gong(t, amp=0.22, freq=105, dur=2.4, src=None):
    place(src if src is not None else music, gong(freq, dur, amp, seed=int(t * 20)), t, 1.0, 0.1)

def add_cymbal(t, amp=0.15, dur=0.5, src=None, pan=-0.15):
    place(src if src is not None else music, cymbal(dur, amp, seed=int(t * 40)), t, 1.0, pan)

def add_wood(t, amp=0.12, freq=880, src=None, pan=0.2):
    place(src if src is not None else music, woodblock(freq, amp, seed=int(t * 50)), t, 1.0, pan)

def add_pad_prog(prog, t0, t1, chord_dur, amp=0.085, cutoff=1100, attack=0.7, release=1.1, src=None, seed=0):
    t = t0; i = 0
    while t < t1 - 0.05:
        d = min(chord_dur, t1 - t + 0.25)
        pad_chord(prog[i % len(prog)], t, d, amp, cutoff, attack, release, seed=seed + i)
        t += chord_dur; i += 1

def add_strings_prog(prog, t0, t1, chord_dur, amp=0.1, cutoff=2600, attack=0.7, release=1.1, src=None, seed=0):
    t = t0; i = 0
    while t < t1 - 0.05:
        d = min(chord_dur, t1 - t + 0.3)
        place(src if src is not None else music, strings([midi(n) for n in CHORDS[prog[i % len(prog)]]], d, amp, cutoff, attack, release, seed=seed + i), t)
        t += chord_dur; i += 1

def add_bass_line(prog, t0, t1, step, amp=0.22, cutoff=260, pattern='root', octave_jump=False, src=None):
    t = t0; i = 0
    while t < t1 - 0.02:
        ch = prog[int((t - t0) / (t1 - t0 + 1e-9) * 1000) % len(prog)] if False else prog[i % len(prog)]
        root = BASS[ch]
        if pattern == 'pulse':
            note = root + (12 if (octave_jump and i % 2 == 1) else 0)
        elif pattern == 'eighths':
            note = root + (12 if (octave_jump and i % 4 == 2) else 0)
        else:
            note = root
        add_bass(note, t, step * 0.92, amp, cutoff)
        t += step; i += 1

# ----------------------------------------------------------------------------- arrangement helpers
def bass_seg(ch, t0, dur, step, amp=0.22, cutoff=260, octave=False):
    root = BASS[ch]
    n = max(1, int(round(dur / step)))
    for i in range(n):
        note = root + (12 if (octave and i % 2 == 1) else 0)
        add_bass(note, t0 + i * step, step * 0.9, amp, cutoff)

def drum_groove(t0, t1, bpm, kick_on=(0, 2), snare_on=(1, 3), clap_on=(), hat_step=0.5, open_hats=False,
                shaker_step=None, kick_amp=0.36, snare_amp=0.2, clap_amp=0.18, hat_amp=0.075, shaker_amp=0.06,
                four_floor=False, skip_hat=False):
    beat = 60.0 / bpm
    nb = int(math.floor((t1 - t0) / beat + 1e-6))
    for b in range(nb):
        t = t0 + b * beat
        if four_floor or (b % 4) in kick_on:
            add_kick(t, kick_amp)
        if (b % 4) in snare_on:
            add_snare(t, snare_amp)
        if (b % 4) in clap_on:
            add_clap(t, clap_amp)
    if not skip_hat:
        nstep = int(math.floor((t1 - t0) / (beat * hat_step) + 1e-6))
        for i in range(nstep):
            t = t0 + i * beat * hat_step
            if open_hats and i % 4 == 2:
                add_hat(t, hat_amp * 1.15, True)
            else:
                add_hat(t, hat_amp * (0.65 if i % 2 else 1.0), False, pan=0.25)
    if shaker_step:
        nstep = int(math.floor((t1 - t0) / (beat * shaker_step) + 1e-6))
        for i in range(nstep):
            add_shaker(t0 + i * beat * shaker_step, shaker_amp * (0.75 if i % 2 else 1.0))

def melody_seq(notes, t0, step, amp=0.16, kind='guzheng', decay=1.4, bright=1.1, pan=0.0, dur=None, octave=0):
    t = t0
    for n in notes:
        if kind == 'guzheng':
            add_pluck(n + octave, t, amp, decay, bright, pan=pan)
        elif kind == 'pipa':
            add_pluck(n + octave, t, amp, decay, bright, kind='pipa', pan=pan, bend=0.002)
        elif kind == 'dizi':
            add_flute(n + octave, t, dur or step * 1.6, amp, 'dizi', pan)
        elif kind == 'xiao':
            add_flute(n + octave, t, dur or step * 1.6, amp, 'xiao', pan, vib=0.004)
        elif kind == 'epiano':
            add_epiano(n + octave, t, dur or step * 1.5, amp, pan)
        t += step

def arp_pluck(chord, t0, dur, step, amp=0.08, pattern=(0, 2, 1, 3), octave=12, pan_spread=0.3):
    notes = [n + octave for n in CHORDS[chord]]
    n = int(round(dur / step))
    for i in range(n):
        note = notes[pattern[i % len(pattern)] % len(notes)]
        add_pluck(note, t0 + i * step, amp * (0.85 + 0.15 * math.sin(i * 0.7)), 0.9, 1.25, pan=pan_spread * math.sin(i * 1.3))

# ============================================================================= MUSIC ARRANGEMENT
# ---------------- S01 0–5s : 72 BPM, dawn, guzheng + pad
pad_chord('Dm', 0.0, 5.2, 0.1, 900, 1.6, 1.2, seed=1)
add_bass(38, 0.0, 2.5, 0.16, 180); add_bass(38, 2.5, 2.6, 0.13, 180)
melody_seq([62, 64, 67, 69], 0.55, 0.62, 0.23, 'guzheng', 1.8, 1.15, pan=-0.15)
melody_seq([69, 67, 64, 62], 3.05, 0.56, 0.17, 'guzheng', 1.5, 1.2, pan=0.2)
add_pluck(50, 0.2, 0.12, 2.2, 1.3, pan=-0.3); add_pluck(57, 2.6, 0.1, 2.2, 1.3, pan=0.3)
place(music, pad([midi(74), midi(81)], 3.0, 0.05, 1600, 1.2, 1.0, seed=2), 2.2)

# ---------------- S02 5–9s : 78 BPM, gold / metallic resonance
add_gong(5.0, 0.24, 96, 3.0); add_gong(8.25, 0.16, 110, 2.2)
pad_chord('Dm', 5.0, 2.3, 0.075, 1000, 0.6, 0.8, seed=3)
pad_chord('C', 7.2, 2.1, 0.075, 1000, 0.5, 1.0, seed=4)
add_drum_low(5.0, 0.28, 105); add_drum_low(6.54, 0.22, 100); add_drum_low(8.08, 0.3, 105); add_drum_low(8.72, 0.16, 100)
for i, t in enumerate((5.15, 5.45, 5.8, 6.1, 6.45, 6.9, 7.3, 7.7, 8.0, 8.45, 8.75)):
    add_pluck([86, 81, 84, 89, 86, 81, 84, 86, 81, 84, 86][i], t, 0.055, 1.9, 1.35, pan=0.45 * math.sin(i * 1.7))
melody_seq([62, 64, 67, 69], 5.35, 0.62, 0.2, 'guzheng', 1.5, 1.2, pan=-0.1)
melody_seq([69, 67, 64, 62], 7.85, 0.44, 0.13, 'guzheng', 1.2, 1.25, pan=0.2)
add_bass(38, 5.0, 2.0, 0.14, 190); add_bass(36, 7.2, 1.8, 0.14, 190)

# ---------------- S03 9–13s : 84 BPM, red wall, low drum + xiao + guzheng
pad_chord('Dm', 9.0, 2.3, 0.085, 950, 0.7, 0.8, seed=5)
pad_chord('F', 11.2, 2.1, 0.085, 1000, 0.5, 1.0, seed=6)
for t, a in ((9.0, 0.34), (10.43, 0.26), (11.86, 0.3), (12.6, 0.18)):
    add_drum_low(t, a, 108)
add_flute(62, 9.15, 1.5, 0.14, 'xiao', pan=0.2, vib=0.004)
add_flute(65, 10.7, 1.3, 0.14, 'xiao', pan=0.15, vib=0.004)
add_flute(69, 12.0, 1.0, 0.14, 'xiao', pan=0.1, vib=0.005)
melody_seq([50, 57, 62, 65, 57, 62, 65, 69], 9.25, 0.35, 0.11, 'guzheng', 1.5, 1.25, pan=-0.25)
melody_seq([64, 67, 69, 72], 11.55, 0.36, 0.12, 'guzheng', 1.3, 1.2, pan=0.25)
add_bass(38, 9.0, 2.2, 0.15, 190); add_bass(41, 11.2, 1.9, 0.15, 190)

# ---------------- S04 13–17s : 86 BPM, Sichuan opera, gongs/cymbals + erhu call
bpm = 86.0; beat = 60 / bpm; t0 = 13.0
pad_chord('Dm', 13.0, 4.2, 0.075, 1100, 0.3, 0.8, seed=7)
bass_seg('Dm', 13.0, 4.0, beat * 0.5, 0.18, 300, octave=True)
# opera percussion
for t, a in ((13.0, 0.34), (13.0 + beat * 2, 0.22), (13.0 + beat * 4, 0.26), (13.0 + beat * 6, 0.3), (15.8, 0.3), (16.35, 0.34), (16.8, 0.24)):
    add_gong(t, a, 130, 1.4)
for t, a, f in ((13.0, 0.2, 760), (13.35, 0.14, 900), (13.7, 0.2, 820), (14.4, 0.18, 880), (15.0, 0.22, 760), (15.35, 0.15, 920), (15.7, 0.2, 800), (16.2, 0.18, 860), (16.55, 0.22, 780), (16.9, 0.18, 900)):
    add_wood(t, a, f)
for t in (13.0, 13.0 + beat * 2, 13.0 + beat * 4, 13.0 + beat * 6, 15.8, 16.3, 16.8):
    add_drum_low(t, 0.3, 118)
for start, dur in ((13.0, 0.6), (15.0, 0.65), (16.25, 0.8)):
    k = 0; t = start
    while t < start + dur:
        add_cymbal(t, 0.12 + 0.04 * (k % 2), 0.3)
        t += 0.115; k += 1
add_erhu(74, 13.3, 0.95, 0.15, prev=69, pan=-0.1)
add_erhu(69, 14.15, 0.7, 0.12, prev=74, pan=-0.1)
add_erhu(81, 15.15, 0.7, 0.15, prev=74, pan=-0.05)
add_erhu(74, 15.85, 0.55, 0.14, prev=81, pan=-0.05)
add_erhu(79, 16.35, 0.6, 0.15, prev=74, pan=0.0)
add_pluck(62, 14.45, 0.15, 1.1, 1.0, pan=0.2); add_pluck(67, 14.85, 0.15, 1.1, 1.0, pan=0.25)
add_pluck(69, 15.55, 0.16, 1.1, 1.0, pan=-0.2); add_pluck(74, 16.05, 0.17, 1.2, 1.0, pan=-0.15)
add_pluck(69, 16.6, 0.18, 1.4, 1.0, pan=0.0)

# ---------------- S05 17–22s : 98 BPM, Heming Teahouse lo-fi
bpm = 98.0; beat = 60 / bpm; t0 = 17.0; t1 = 22.0
prog5 = ['F', 'C', 'Dm', 'G']; seg = 1.25
for i, ch in enumerate(prog5):
    ts = t0 + i * seg
    pad_chord(ch, ts, seg + 0.3, 0.07, 1000, 0.3, 0.5, seed=10 + i)
    bass_seg(ch, ts, seg, beat * 0.5, 0.19, 230, octave=(i % 2 == 1))
    for k, n in enumerate(CHORDS[ch]):
        add_epiano(n + 12, ts + beat * (0.5 if k % 2 == 0 else 1.0) * 0.5, 0.55, 0.085, pan=-0.25 + 0.15 * k)
drum_groove(t0, t1, bpm, kick_on=(0, 2), snare_on=(1, 3), hat_step=0.5, shaker_step=0.25, kick_amp=0.3, snare_amp=0.14, hat_amp=0.065, shaker_amp=0.055)
melody_seq([62, 64, 67, 69], 17.25, 0.6, 0.17, 'pipa', 0.6, 1.0, pan=0.25)
melody_seq([69, 67, 64, 62], 19.55, 0.55, 0.15, 'pipa', 0.6, 1.0, pan=0.2)
add_flute(69, 18.55, 1.3, 0.12, 'dizi', pan=0.05)
add_flute(67, 19.9, 0.8, 0.11, 'dizi', pan=0.05)
add_flute(64, 20.75, 0.7, 0.11, 'dizi', pan=0.05)
add_flute(62, 21.45, 0.55, 0.11, 'dizi', pan=0.05)
for i, (t, n) in enumerate([(17.8, 74), (18.4, 69), (19.0, 72), (20.3, 74), (21.2, 69), (21.75, 67)]):
    add_pluck(n, t, 0.09, 1.2, 1.25, pan=-0.35 + 0.15 * (i % 3))

# ---------------- S06 22–27s : 100 BPM, alley + dandan noodles
bpm = 100.0; beat = 60 / bpm; t0 = 22.0; t1 = 27.0
prog6 = ['F', 'C', 'G']; seg = 1.7
for i, ch in enumerate(prog6):
    ts = t0 + i * seg
    pad_chord(ch, ts, seg + 0.2, 0.065, 1000, 0.3, 0.5, seed=20 + i)
    bass_seg(ch, ts, seg, beat * 0.5, 0.19, 240, octave=(i % 2 == 1))
    for k, n in enumerate(CHORDS[ch]):
        add_epiano(n + 12, ts + beat * 0.5 * (k % 3), 0.5, 0.075, pan=-0.3 + 0.18 * k)
drum_groove(t0, t1, bpm, kick_on=(0, 2), snare_on=(1, 3), hat_step=0.5, shaker_step=0.25, kick_amp=0.31, snare_amp=0.15, hat_amp=0.065, shaker_amp=0.055)
# pipa tremolo motif (16th notes)
def pipa_tremolo(notes, t0, step, reps=2, amp=0.095, pan=0.2):
    t = t0
    for n in notes:
        for r in range(reps):
            add_pluck(n, t, amp * (1.0 if r == 0 else 0.72), 0.4, 0.85, kind='pipa', pan=pan, bend=0.002, dur=0.5)
            t += step
pipa_tremolo([62, 64, 67, 69], 22.2, 0.15, 2, 0.1, 0.22)
pipa_tremolo([69, 67, 64, 62], 24.6, 0.15, 2, 0.095, 0.22)
add_flute(69, 23.4, 1.1, 0.11, 'dizi', pan=0.0)
add_flute(74, 24.5, 0.9, 0.11, 'dizi', pan=0.0)
add_flute(72, 25.5, 0.7, 0.1, 'dizi', pan=0.0)
add_flute(69, 26.25, 0.65, 0.1, 'dizi', pan=0.0)

# ---------------- S07 27–32s : 96 BPM, Anshun Bridge blue hour
bpm = 96.0; beat = 60 / bpm; t0 = 27.0; t1 = 32.0
prog7 = ['Dm', 'C', 'G', 'Dm']; seg = 1.25
for i, ch in enumerate(prog7):
    ts = t0 + i * seg
    pad_chord(ch, ts, seg + 0.35, 0.095, 1250, 0.35, 0.7, seed=30 + i)
    bass_seg(ch, ts, seg, beat * 0.5, 0.19, 250, octave=(i % 2 == 1))
    for k, n in enumerate(CHORDS[ch]):
        add_epiano(n + 12, ts + beat * 0.5 * k, 0.6, 0.06, pan=-0.3 + 0.2 * k)
drum_groove(t0, t1, bpm, four_floor=True, snare_on=(1, 3), clap_on=(1, 3), hat_step=0.25, open_hats=True, kick_amp=0.3, snare_amp=0.13, clap_amp=0.12, hat_amp=0.06)
for i, (t, n) in enumerate([(27.25, 69), (28.1, 67), (28.95, 64), (29.8, 62), (30.6, 69), (31.3, 67), (31.75, 69)]):
    add_pluck(n, t, 0.13, 1.3, 1.15, pan=-0.3 + 0.15 * (i % 3))
for i, t in enumerate((27.0, 29.5, 31.0)):
    add_cymbal(t, 0.07, 0.9)
# riser into S08
place(music, whoosh(0.9, 0.1, 400, 5000, seed=71), 31.2)

# ---------------- S08 32–37s : 84 BPM, pandas, dizi theme
bpm = 84.0; beat = 60 / bpm; t0 = 32.0; t1 = 37.0
prog8 = ['F', 'C', 'Dm', 'G']; seg = 1.25
for i, ch in enumerate(prog8):
    ts = t0 + i * seg
    pad_chord(ch, ts, seg + 0.35, 0.085, 1200, 0.5, 0.8, seed=40 + i)
    bass_seg(ch, ts, seg, beat * 0.5, 0.15, 220, octave=False)
    arp_pluck(ch, ts, seg, 0.18, 0.075, pattern=(0, 2, 1, 3), octave=12, pan_spread=0.35)
melody_seq([62, 64, 67, 69], 32.25, 0.7, 0.155, 'dizi', pan=0.12, dur=0.82)
melody_seq([69, 67, 64, 62], 34.95, 0.52, 0.14, 'dizi', pan=0.12, dur=0.68)
drum_groove(t0, t1, bpm, kick_on=(0, 2), snare_on=(), hat_step=0.5, shaker_step=0.25, kick_amp=0.2, hat_amp=0.045, shaker_amp=0.05)
for b in range(7):
    if b % 2 == 1:
        add_wood(t0 + b * beat, 0.08, 920, pan=0.3)

# ---------------- S09 37–41s : 84 BPM, Qingcheng, guqin + xiao + strings
t0 = 37.0; t1 = 41.0
pad_chord('Dm', 37.0, 1.6, 0.085, 1000, 0.8, 1.0, seed=50)
pad_chord('F', 38.5, 1.4, 0.085, 1050, 0.6, 0.9, seed=51)
pad_chord('C', 39.8, 1.5, 0.085, 1000, 0.6, 1.1, seed=52)
place(music, strings([midi(50), midi(57), midi(62), midi(69)], 4.2, 0.07, 2000, 1.2, 1.2, seed=53), 37.0)
for t, n, a in ((37.0, 38, 0.28), (38.35, 45, 0.22), (39.3, 38, 0.24), (40.35, 43, 0.2)):
    add_pluck(n, t, a, 2.6, 1.35, pan=-0.15, dur=3.0, bend=0.01)
    add_pluck(n + 12, t + 0.02, a * 0.45, 2.2, 1.4, pan=0.15, dur=2.8, bend=0.008)
add_flute(69, 37.55, 1.35, 0.135, 'xiao', pan=0.1, vib=0.004)
add_flute(67, 38.95, 0.95, 0.13, 'xiao', pan=0.08, vib=0.004)
add_flute(64, 39.95, 0.75, 0.125, 'xiao', pan=0.06, vib=0.004)
add_flute(62, 40.65, 0.5, 0.12, 'xiao', pan=0.04, vib=0.004)
for t, a in ((37.0, 0.26), (39.25, 0.18), (40.75, 0.24)):
    add_drum_low(t, a, 92)

# ---------------- S10 41–45s : accelerating electronic pulse + dizi
t0 = 41.0; t1 = 45.0
prog10 = ['Dm', 'G', 'C', 'F']
for i, ch in enumerate(prog10):
    ts = t0 + i * 1.0
    pad_chord(ch, ts, 1.15, 0.08, 1300, 0.2, 0.4, seed=60 + i)
    bass_seg(ch, ts, 1.0, 0.25, 0.17, 300, octave=True)
# accelerating pulse (8ths to 16ths)
t = t0
step = 0.32
while t < t1 - 0.05:
    x = (t - t0) / (t1 - t0)
    st = 0.32 * (1 - x) + 0.13 * x
    if t + st > t1: break
    add_pluck(62 + (12 if int((t - t0) / st) % 4 == 2 else 0), t, 0.075 + 0.05 * x, 0.3, 1.0, kind='pipa', pan=0.3 * math.sin(t * 5))
    t += st
# drums build
for b, tt in enumerate(np.arange(41.0, 44.0, 0.652)):
    if b % 2 == 0: add_kick(tt, 0.24 + 0.015 * b)
    add_hat(tt + 0.326, 0.05 + 0.004 * b, False)
for k in range(16):
    tt = 44.0 + k * 0.0625
    add_snare(tt, 0.08 + 0.01 * k, pan=0.05 * math.sin(k))
melody_seq([62, 64, 67, 69], 41.45, 0.56, 0.14, 'dizi', pan=0.1, dur=0.7)
melody_seq([69, 67, 64, 62], 43.2, 0.34, 0.13, 'dizi', pan=0.1, dur=0.45)
place(music, whoosh(1.2, 0.16, 300, 6000, seed=101), 43.8)
add_gong(45.0, 0.22, 100, 2.0)

# ---------------- S11 45–50s : 112 BPM, Taikoo Li / panda
bpm = 112.0; beat = 60 / bpm; t0 = 45.0; t1 = 50.0
prog11 = ['Dm', 'F', 'C', 'G']; seg = 1.07
for i, ch in enumerate(prog11):
    ts = t0 + i * seg
    if ts >= t1: break
    d = min(seg + 0.2, t1 - ts + 0.1)
    pad_chord(ch, ts, d, 0.08, 1400, 0.25, 0.4, seed=70 + i)
    bass_seg(ch, ts, min(seg, t1 - ts), beat * 0.5, 0.21, 300, octave=True)
    for k, n in enumerate(CHORDS[ch]):
        add_epiano(n + 12, ts + beat * 0.5 * (k % 3), 0.4, 0.06, pan=-0.25 + 0.18 * k)
drum_groove(t0, t1, bpm, four_floor=True, snare_on=(1, 3), clap_on=(1, 3), hat_step=0.25, open_hats=True, kick_amp=0.34, snare_amp=0.16, clap_amp=0.16, hat_amp=0.065, shaker_step=0.5, shaker_amp=0.05)
# pipa slices + synth arp
for i in range(20):
    t = 45.0 + i * beat * 0.5
    if t >= 50.0: break
    n = [74, 69, 72, 69, 74, 77, 72, 69][i % 8]
    add_pluck(n, t, 0.085, 0.35, 0.9, kind='pipa', pan=0.3 * math.sin(i * 1.4))
place(music, whoosh(0.7, 0.1, 500, 6000, seed=111), 49.25)

# ---------------- S12 50–54.72s : 118 BPM, Chunxi Road -> hard stop before hotpot
bpm = 118.0; beat = 60 / bpm; t0 = 50.0; stop = 54.72
prog12 = ['Dm', 'F', 'C', 'G']; seg = beat * 2
for i, ch in enumerate(prog12 * 3):
    ts = t0 + i * seg
    if ts >= stop - 0.05: break
    d = min(seg + 0.12, stop - ts)
    pad_chord(ch, ts, d, 0.08, 1500, 0.18, 0.25, seed=80 + i)
    bass_seg(ch, ts, min(seg, stop - ts), beat * 0.25, 0.19, 320, octave=True)
    arp_pluck(ch, ts, min(seg, stop - ts), beat * 0.25, 0.07, pattern=(0, 2, 1, 3, 2, 0, 3, 1), octave=24, pan_spread=0.5)
# drums until 54.5, then fill
drum_groove(t0, 54.5, bpm, four_floor=True, snare_on=(1, 3), clap_on=(1, 3), hat_step=0.25, open_hats=True, kick_amp=0.36, snare_amp=0.17, clap_amp=0.17, hat_amp=0.07, shaker_step=0.5, shaker_amp=0.055)
for k in range(8):
    add_snare(54.5 + k * (0.22 / 8), 0.09 + 0.012 * k)
for t, a, f in ((50.0, 0.22, 98), (52.5, 0.16, 110), (54.0, 0.2, 120)):
    add_gong(t, a, f, 1.8)
# lead synth/pipa motif
for i, (n, t) in enumerate([(74, 50.25), (76, 50.75), (79, 51.25), (81, 51.75), (81, 52.25), (79, 52.75), (76, 53.25), (74, 53.75), (76, 54.15)]):
    add_pluck(n, t, 0.13, 0.5, 0.85, kind='pipa', pan=-0.15)
    add_flute(n, t, 0.32, 0.06, 'dizi', pan=0.2, vib=0.004)
place(music, whoosh(0.72, 0.16, 400, 7000, seed=121), 54.0)
# ensure nothing musical rings across the 0.3s cut: hard gate 54.72-55.08 in mix stage
# ---------------- S13 55–60s : 122 BPM, hotpot returns
bpm = 122.0; beat = 60 / bpm; t0 = 55.10; t1 = 60.0
prog13 = ['Dm', 'G', 'C', 'F']; seg = beat * 4
for i, ch in enumerate(prog13 * 2):
    ts = t0 + 0.1 + i * seg
    if ts >= t1: break
    d = min(seg + 0.18, t1 - ts + 0.1)
    pad_chord(ch, ts, d, 0.075, 1300, 0.2, 0.35, seed=90 + i)
    bass_seg(ch, ts, min(seg, t1 - ts), beat * 0.5, 0.21, 280, octave=True)
    for k, n in enumerate(CHORDS[ch]):
        add_epiano(n + 12, ts + beat * 0.5 * (k % 2), 0.42, 0.065, pan=-0.25 + 0.18 * k)
drum_groove(t0 + 0.25, t1, bpm, four_floor=True, snare_on=(1, 3), clap_on=(1, 3), hat_step=0.25, open_hats=True, kick_amp=0.35, snare_amp=0.17, clap_amp=0.17, hat_amp=0.068, shaker_step=0.5, shaker_amp=0.055)
# pipa riff: motif with ornament
t = t0 + 0.25
riff = [62, 64, 67, 69, 67, 64, 62, 64, 67, 69, 72, 69, 67, 64, 62, 69]
for i in range(32):
    if t >= t1 - 0.05: break
    add_pluck(riff[i % len(riff)], t, 0.115, 0.42, 0.85, kind='pipa', pan=0.22 * math.sin(i * 1.2))
    t += beat * 0.5
for i, t in enumerate((55.35, 56.85, 58.35, 59.4)):
    add_gong(t, 0.12, 118, 1.2)

# ---------------- S14 60–64s : 124 BPM, BBQ night market
bpm = 124.0; beat = 60 / bpm; t0 = 60.0; t1 = 64.0
prog14 = ['Dm', 'F', 'C', 'G']; seg = beat * 4
for i, ch in enumerate(prog14 * 2):
    ts = t0 + i * seg
    if ts >= t1: break
    d = min(seg + 0.15, t1 - ts + 0.1)
    pad_chord(ch, ts, d, 0.07, 1400, 0.15, 0.3, seed=100 + i)
    bass_seg(ch, ts, min(seg, t1 - ts), beat * 0.25, 0.2, 310, octave=True)
drum_groove(t0, t1, bpm, four_floor=True, snare_on=(1, 3), clap_on=(1, 3), hat_step=0.25, open_hats=True, kick_amp=0.35, snare_amp=0.17, clap_amp=0.16, hat_amp=0.07, shaker_step=0.25, shaker_amp=0.055)
t = t0
riff14 = [62, 67, 69, 74, 69, 67, 62, 64, 67, 69, 74, 76, 74, 69, 67, 69]
for i in range(32):
    if t >= t1 - 0.03: break
    add_pluck(riff14[i % len(riff14)], t, 0.1, 0.4, 0.85, kind='pipa', pan=0.25 * math.sin(i * 1.1))
    if i % 2 == 0:
        add_pluck(riff14[i % len(riff14)] + 12, t, 0.055, 0.5, 0.8, pan=-0.2)
    t += beat * 0.5
for i, t in enumerate((60.0, 61.0, 62.0, 63.0)):
    add_cymbal(t, 0.1, 0.6)

# ---------------- S15 64–69s : 122 BPM, feast & toast
bpm = 122.0; beat = 60 / bpm; t0 = 64.0; t1 = 69.0
prog15 = ['F', 'C', 'Dm', 'G']; seg = beat * 4
for i, ch in enumerate(prog15 * 2):
    ts = t0 + i * seg
    if ts >= t1: break
    d = min(seg + 0.2, t1 - ts + 0.1)
    pad_chord(ch, ts, d, 0.075, 1300, 0.2, 0.35, seed=110 + i)
    bass_seg(ch, ts, min(seg, t1 - ts), beat * 0.5, 0.19, 270, octave=True)
    for k, n in enumerate(CHORDS[ch]):
        add_epiano(n + 12, ts + beat * 0.5 * (k % 3), 0.45, 0.065, pan=-0.3 + 0.18 * k)
drum_groove(t0, t1, bpm, kick_on=(0, 2), snare_on=(1, 3), clap_on=(1, 3), hat_step=0.5, open_hats=False, shaker_step=0.25, kick_amp=0.32, snare_amp=0.15, clap_amp=0.16, hat_amp=0.06, shaker_amp=0.055)
# guzheng / pipa motif and countermelody
for i, (n, t) in enumerate([(69, 64.15), (67, 64.6), (64, 65.05), (62, 65.5), (64, 66.0), (67, 66.45), (69, 66.95), (72, 67.45), (69, 67.95), (67, 68.35)]):
    add_pluck(n, t, 0.14, 1.0, 1.1, pan=-0.2 + 0.12 * (i % 3))
for i in range(16):
    t = 64.25 + i * beat * 0.5
    if t >= 68.9: break
    add_pluck([74, 72, 69, 67][i % 4], t, 0.075, 0.4, 0.9, kind='pipa', pan=0.25 * math.sin(i))
add_flute(74, 65.1, 1.1, 0.09, 'dizi', pan=0.1); add_flute(72, 66.3, 0.8, 0.09, 'dizi', pan=0.1); add_flute(69, 67.2, 0.9, 0.09, 'dizi', pan=0.1)
place(music, whoosh(0.9, 0.12, 400, 6000, seed=151), 68.2)

# ---------------- S16 69–75s : 78 BPM, snow mountain finale, strings + guzheng + hum
bpm = 78.0; beat = 60 / bpm; t0 = 69.0
# strings chords
place(music, strings([midi(n) for n in [50, 57, 62, 65, 69]], 2.55, 0.115, 2400, 0.5, 0.8, seed=160), 69.0)
place(music, strings([midi(n) for n in [46, 53, 58, 62, 65, 70]], 2.0, 0.115, 2500, 0.4, 0.7, seed=161), 71.25)
place(music, strings([midi(n) for n in [41, 48, 53, 57, 60, 65, 72]], 2.4, 0.12, 2600, 0.4, 1.1, seed=162), 72.85)
place(music, strings([midi(n) for n in [41, 48, 53, 57, 60, 67, 72]], 2.2, 0.09, 2300, 0.5, 1.8, seed=163), 74.0)
pad_chord('Dm', 69.0, 2.4, 0.075, 1000, 0.5, 0.8, seed=164)
pad_chord('Bb', 71.25, 1.8, 0.075, 1000, 0.4, 0.7, seed=165)
pad_chord('F', 72.85, 2.4, 0.075, 1050, 0.4, 1.4, seed=166)
add_bass(38, 69.0, 2.2, 0.18, 200); add_bass(34, 71.25, 1.6, 0.18, 200); add_bass(41, 72.85, 2.4, 0.19, 210)
add_gong(69.0, 0.18, 98, 3.2); add_gong(72.85, 0.14, 105, 3.0)
for t, a in ((69.0, 0.28), (71.25, 0.2), (72.85, 0.3), (74.2, 0.18)):
    add_drum_low(t, a, 90)
# guzheng motif + answer
melody_seq([62, 64, 67, 69], 69.35, 0.55, 0.2, 'guzheng', 1.8, 1.15, pan=-0.15)
for i, (n, t) in enumerate([(69, 71.35), (67, 71.85), (65, 72.35), (72, 72.95), (69, 73.45), (67, 73.95), (72, 74.35), (69, 74.65)]):
    add_pluck(n, t, 0.17 if i < 4 else 0.14, 1.9, 1.15, pan=-0.25 + 0.15 * (i % 3))
for i, t in enumerate(np.arange(72.9, 75.0, 0.14)):
    n = [65, 69, 72, 77, 72, 69, 65, 69, 72, 77, 81, 77, 72, 69, 65][i % 15]
    add_pluck(n, t, 0.075 * (1 - i * 0.03), 1.0, 1.3, pan=0.3 * math.sin(i))
# wordless female hum
add_hum = lambda n, t, d, a: place(music, hum(midi(n), d, a, 0.3, 0.55, seed=int(t * 10) + n), t, 1.0, 0.05)
add_hum(74, 69.7, 1.7, 0.16); add_hum(72, 71.4, 1.35, 0.15); add_hum(69, 72.85, 1.2, 0.15); add_hum(70, 74.05, 0.85, 0.13); add_hum(69, 74.65, 0.4, 0.1)
place(music, strings([midi(77), midi(81)], 3.2, 0.055, 3000, 1.2, 1.8, seed=167), 71.8)

# ============================================================================= SFX LAYERS
def add_sfx(sig, t, gain=1.0, pan=0.0):
    place(sfx, sig, t, gain, pan)

def noise_env(dur, lo, hi, amp, env_fn, seed=0):
    r = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    n = fft_filter(r.standard_normal(len(t)), lo, hi)
    return (amp * n * env_fn(t, dur)).astype(np.float32)

def wind_layer(dur, amp=0.07, seed=0):
    r = np.random.default_rng(seed); t = np.arange(int(dur * SR)) / SR
    n = fft_filter(r.standard_normal(len(t)), 70, 650)
    mod = 0.55 + 0.25 * np.sin(2 * np.pi * 0.13 * t + 0.3) + 0.2 * np.sin(2 * np.pi * 0.31 * t + 1.2)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.4
    return (amp * n * mod * env).astype(np.float32)

def crowd_layer(dur, amp=0.05, seed=0, band=(260, 1800)):
    r = np.random.default_rng(seed); t = np.arange(int(dur * SR)) / SR
    n = fft_filter(r.standard_normal(len(t)), band[0], band[1])
    mod = 0.6 + 0.2 * np.sin(2 * np.pi * 0.37 * t + 0.4) + 0.15 * np.sin(2 * np.pi * 1.13 * t + 2.0) + 0.1 * np.sin(2 * np.pi * 2.7 * t)
    env = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.8)
    return (amp * n * mod * env).astype(np.float32)

def river_layer(dur, amp=0.08, seed=0):
    r = np.random.default_rng(seed); t = np.arange(int(dur * SR)) / SR
    n = fft_filter(r.standard_normal(len(t)), 110, 2200)
    mod = 0.75 + 0.2 * np.sin(2 * np.pi * 0.22 * t) + 0.12 * np.sin(2 * np.pi * 0.51 * t + 1)
    env = np.minimum(1, t / 0.5) * np.minimum(1, (dur - t) / 0.7)
    sig = amp * n * mod * env
    # bubbles
    out = sig.astype(np.float32)
    nb = int(dur * 2.2)
    for k in range(nb):
        tt = r.uniform(0.2, dur - 0.3); f = r.uniform(280, 800); a = r.uniform(0.008, 0.025) * amp / 0.08
        b = bubble(f, r.uniform(0.04, 0.09), a, 1.2)
        i0 = int(tt * SR); n1 = min(len(b), len(out) - i0)
        if n1 > 0: out[i0:i0 + n1] += b[:n1] * 0.5
    return out

def boil_layer(dur, amp=0.14, seed=0, density=1.0):
    r = np.random.default_rng(seed); t = np.arange(int(dur * SR)) / SR
    rumble = fft_filter(r.standard_normal(len(t)), 35, 190) * 0.9
    hiss = fft_filter(r.standard_normal(len(t)), 400, 2600) * 0.25
    mod = 0.75 + 0.2 * np.sin(2 * np.pi * 0.7 * t + 0.5) + 0.1 * np.sin(2 * np.pi * 1.9 * t)
    env = np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.3)
    out = (amp * (rumble + hiss) * mod * env).astype(np.float32)
    n_b = int(dur * 18 * density)
    for k in range(n_b):
        tt = r.uniform(0.0, max(0.05, dur - 0.12))
        f = r.uniform(160, 620); a = r.uniform(0.02, 0.075) * (amp / 0.14)
        b = bubble(f, r.uniform(0.04, 0.11), a, r.uniform(1.2, 3.0))
        i0 = int(tt * SR); n1 = min(len(b), len(out) - i0)
        if n1 > 0: out[i0:i0 + n1] += b[:n1]
    return out

def crackle_layer(dur, amp=0.1, seed=0):
    r = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR
    imp = (r.random(n) < 0.0012) * r.uniform(0.4, 1.0, n)
    ker = np.exp(-np.arange(int(0.012 * SR)) / (0.0025 * SR))
    cr = np.convolve(imp, ker, mode='same').astype(np.float32)
    cr = fft_filter(cr, 800, 7000)
    sizz = fft_filter(r.standard_normal(n), 1800, 9000) * 0.25
    env = np.minimum(1, t / 0.2) * np.minimum(1, (dur - t) / 0.3)
    return (amp * (cr * 3.0 + sizz) * env).astype(np.float32)

def steam_layer(dur, amp=0.06, seed=0):
    r = np.random.default_rng(seed); t = np.arange(int(dur * SR)) / SR
    n = fft_filter(r.standard_normal(len(t)), 2200, 9000)
    mod = 0.7 + 0.2 * np.sin(2 * np.pi * 0.8 * t) + 0.1 * np.sin(2 * np.pi * 2.1 * t)
    env = np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.6)
    return (amp * n * mod * env).astype(np.float32)

def sizzle_layer(dur, amp=0.08, seed=0):
    r = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR
    s = fft_filter(r.standard_normal(n), 2200, 10000)
    imp = (r.random(n) < 0.0008) * r.uniform(0.5, 1.0, n)
    ker = np.exp(-np.arange(int(0.02 * SR)) / (0.004 * SR))
    popn = fft_filter(np.convolve(imp, ker, mode='same').astype(np.float32), 700, 6000) * 4.0
    env = np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.3)
    return (amp * (s * 0.5 + popn) * env).astype(np.float32)

def pour_layer(dur, amp=0.07, seed=0):
    r = np.random.default_rng(seed); t = np.arange(int(dur * SR)) / SR
    n = fft_filter(r.standard_normal(len(t)), 500, 5500)
    mod = 0.55 + 0.25 * np.sin(2 * np.pi * 3.1 * t) + 0.2 * np.sin(2 * np.pi * 7.3 * t + 1)
    env = np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.25)
    out = (amp * n * mod * env).astype(np.float32)
    for k in range(int(dur * 12)):
        tt = r.uniform(0.05, dur - 0.1); b = bubble(r.uniform(300, 900), 0.05, r.uniform(0.02, 0.05), 1.6)
        i0 = int(tt * SR); n1 = min(len(b), len(out) - i0)
        if n1 > 0: out[i0:i0 + n1] += b[:n1]
    return out

def panda_chew(t0, amp=0.11, n=9, seed=0):
    r = np.random.default_rng(seed)
    for i in range(n):
        t = t0 + i * 0.36 + r.uniform(-0.03, 0.03)
        d = 0.13
        tt = np.arange(int(d * SR)) / SR
        cr = fft_filter(r.standard_normal(len(tt)), 500, 3500) * np.exp(-tt * 26) * (0.6 + 0.4 * np.sin(2 * np.pi * 38 * tt))
        cr += 0.4 * np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 40)
        add_sfx((amp * cr).astype(np.float32), t, 1.0, pan=0.15)

def laugh_burst(t0, amp=0.09, seed=0):
    r = np.random.default_rng(seed)
    for i in range(6):
        t = t0 + i * 0.16 + r.uniform(-0.02, 0.02)
        d = 0.12
        tt = np.arange(int(d * SR)) / SR
        f = 420 - i * 25 + r.uniform(-30, 30)
        ph = 2 * np.pi * np.cumsum(f * (1 + 0.15 * np.sin(2 * np.pi * 9 * tt))) / SR
        sig = (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * fft_filter(r.standard_normal(len(tt)), 800, 3500)) * np.exp(-tt * 24)
        add_sfx((amp * sig).astype(np.float32), t, 1.0, pan=r.uniform(-0.6, 0.6))

# ---- ambient beds
add_sfx(wind_layer(9.5, 0.075, seed=1), 0.0, 1.0, -0.1)
add_sfx(wind_layer(9.0, 0.045, seed=2), 32.0, 1.0, 0.2)
add_sfx(wind_layer(6.5, 0.07, seed=3), 68.8, 1.0, 0.0)
# birds
for i, (t, f0, f1, a, pan) in enumerate([(0.9, 2900, 3600, 0.07, -0.4), (1.5, 3300, 3900, 0.06, 0.3), (2.2, 2700, 3400, 0.065, -0.2), (3.1, 3100, 3800, 0.06, 0.5), (4.2, 2900, 3500, 0.055, 0.1), (4.6, 3400, 3000, 0.05, -0.5)]):
    add_sfx(chirp(f0, f1, 0.13, a), t, 1.0, pan); add_sfx(chirp(f1, f0 * 0.92, 0.09, a * 0.7), t + 0.16, 1.0, pan)
for i, (t, f0, f1, a, pan) in enumerate([(9.5, 2600, 3300, 0.065, -0.4), (10.3, 3000, 3700, 0.06, 0.3), (11.2, 2800, 3400, 0.06, 0.1), (12.0, 3200, 3800, 0.055, -0.3), (32.7, 2800, 3500, 0.065, 0.4), (33.6, 3100, 3700, 0.06, -0.3), (34.9, 2700, 3400, 0.055, 0.2), (37.6, 2500, 3200, 0.06, -0.4), (38.6, 2900, 3600, 0.06, 0.3), (39.8, 2700, 3400, 0.055, 0.1), (70.3, 2900, 3600, 0.055, -0.3), (71.5, 3200, 3800, 0.05, 0.4), (73.0, 2700, 3400, 0.045, 0.0)]):
    add_sfx(chirp(f0, f1, 0.12, a), t, 1.0, pan); add_sfx(chirp(f1, f0 * 0.9, 0.08, a * 0.7), t + 0.15, 1.0, pan)
# S02 metallic resonance
for t, a, pan in ((5.1, 0.1, -0.4), (5.5, 0.07, 0.4), (6.2, 0.08, 0.1), (7.1, 0.07, -0.3), (8.1, 0.09, 0.35)):
    add_sfx(clink((1320, 1980, 3100, 4400), 1.6, a), t, 1.0, pan)
# S04 whooshes at mask switches + stage
for t, pan in ((13.82, -0.2), (14.74, 0.2), (15.66, -0.1), (16.28, 0.15)):
    add_sfx(whoosh(0.28, 0.11, 400, 6000, seed=int(t * 10)), t, 1.0, pan)
# S05 teahouse
add_sfx(crowd_layer(5.2, 0.055, seed=51, band=(300, 2200)), 16.9, 1.0, 0.0)
for t, pan, a in ((17.55, -0.3, 0.1), (18.9, -0.2, 0.08), (19.8, 0.25, 0.07), (20.7, -0.1, 0.09), (21.4, 0.3, 0.075)):
    add_sfx(clink((1650, 2450, 3850), 0.6, a), t, 1.0, pan)
add_sfx(pour_layer(1.25, 0.075, seed=52), 18.0, 1.0, -0.2)
# mahjong shuffle
r = np.random.default_rng(53)
for k in range(34):
    add_sfx(woodblock(r.uniform(600, 1500), r.uniform(0.035, 0.07), seed=k), 19.5 + r.uniform(0, 0.85), 1.0, r.uniform(-0.4, 0.5))
# S06 alley: bicycle bell, steamer, sizzle, murmur
for t, pan in ((22.45, -0.4), (22.75, -0.4)):
    add_sfx(clink((2380, 3160, 4800), 0.45, 0.075), t, 1.0, pan)
add_sfx(steam_layer(3.2, 0.065, seed=61), 23.8, 1.0, 0.3)
add_sfx(sizzle_layer(1.6, 0.07, seed=62), 25.1, 1.0, 0.15)
add_sfx(crowd_layer(3.0, 0.04, seed=63, band=(350, 2000)), 22.0, 1.0, 0.0)
# S07 river & night
add_sfx(river_layer(5.4, 0.075, seed=71), 26.9, 1.0, -0.15)
add_sfx(crowd_layer(4.5, 0.03, seed=72, band=(250, 1400)), 27.3, 1.0, 0.4)
for t in np.arange(27.4, 31.8, 0.7):
    add_sfx(chirp(4200, 4500, 0.05, 0.015), t, 1.0, 0.5)
# S08 panda chewing + cub squeaks
panda_chew(32.5, 0.1, 9, seed=81)
for t, f0, f1, pan in ((33.7, 700, 980, -0.4), (35.1, 760, 1040, -0.35), (36.3, 680, 900, -0.4)):
    add_sfx(chirp(f0, f1, 0.2, 0.055), t, 1.0, pan); add_sfx(chirp(f1, f0 * 1.05, 0.12, 0.04), t + 0.23, 1.0, pan)
# S09 waterfall / stream
add_sfx(river_layer(4.2, 0.085, seed=91), 37.0, 1.0, 0.1)
add_sfx(steam_layer(2.6, 0.035, seed=92), 37.3, 1.0, -0.2)
# S10 river + splashes
add_sfx(river_layer(4.2, 0.11, seed=101), 41.0, 1.0, 0.0)
r = np.random.default_rng(102)
for k in range(16):
    t = 41.2 + r.uniform(0, 3.4)
    d = 0.35; tt = np.arange(int(d * SR)) / SR
    sp = fft_filter(r.standard_normal(len(tt)), 800, 6500) * np.exp(-tt * 12) * (1 - np.exp(-tt * 200))
    add_sfx((0.07 * sp).astype(np.float32), t, 1.0, r.uniform(-0.5, 0.5))
for t, pan in ((41.8, -0.5), (42.7, 0.4), (43.6, -0.3), (44.4, 0.2)):
    add_sfx(woodblock(340, 0.07, seed=int(t * 10)), t, 1.0, pan)
# S11 city
add_sfx(crowd_layer(5.3, 0.065, seed=111, band=(220, 1900)), 44.8, 1.0, 0.0)
for t, pan, a in ((45.6, -0.4, 0.06), (46.9, 0.3, 0.055), (48.2, -0.2, 0.05), (49.3, 0.4, 0.05)):
    add_sfx(clink((2100, 3200, 4700), 0.5, a), t, 1.0, pan)
add_sfx(whoosh(0.8, 0.1, 400, 6500, seed=112), 44.7, 1.0, 0.0)
# S12 traffic + riser
add_sfx(crowd_layer(5.2, 0.075, seed=121, band=(200, 1800)), 49.8, 1.0, 0.0)
add_sfx(crackle_layer(5.0, 0.03, seed=122), 50.0, 1.0, 0.3)
add_sfx(whoosh(1.6, 0.14, 300, 7000, seed=123), 53.3, 1.0, 0.0)
# S13 hotpot: music gap 54.72–55.08 filled with boiling + pop at 55.02
add_sfx(boil_layer(5.6, 0.16, seed=131, density=1.15), 54.6, 1.0, 0.0)
add_sfx(pop(150, 0.26, 0.42, seed=132), 54.99, 1.0, 0.05)
add_sfx(pop(120, 0.2, 0.28, seed=133), 55.18, 1.0, -0.1)
for t, pan, a in ((56.2, -0.2, 0.06), (57.4, 0.25, 0.055), (58.6, -0.1, 0.05), (59.3, 0.2, 0.055)):
    add_sfx(clink((1500, 2300, 3600), 0.5, a), t, 1.0, pan)
add_sfx(steam_layer(4.6, 0.035, seed=134), 55.0, 1.0, -0.2)
# S14 BBQ crackle + sizzle + shaker + vendor murmur
add_sfx(crackle_layer(4.2, 0.13, seed=141), 59.9, 1.0, 0.0)
add_sfx(sizzle_layer(4.1, 0.075, seed=142), 60.0, 1.0, -0.1)
for t, pan in ((60.75, -0.2), (61.6, -0.1), (62.5, -0.25), (63.4, -0.15)):
    add_sfx(steam_layer(0.25, 0.06, seed=int(t * 10)), t, 1.0, pan)
add_sfx(crowd_layer(4.1, 0.05, seed=143, band=(250, 1700)), 60.0, 1.0, 0.3)
# S15 clinks + laughter + tableware + crowd
for t, a, pan in ((66.58, 0.16, -0.25), (66.68, 0.15, 0.25), (66.82, 0.08, 0.1)):
    add_sfx(clink((1950, 2860, 4300), 0.75, a), t, 1.0, pan)
laugh_burst(66.95, 0.085, seed=151)
laugh_burst(67.25, 0.065, seed=152)
for t, pan, a in ((64.5, -0.3, 0.05), (65.3, 0.2, 0.045), (67.7, -0.15, 0.045), (68.4, 0.3, 0.04)):
    add_sfx(clink((1500, 2300, 3600), 0.45, a), t, 1.0, pan)
add_sfx(crowd_layer(5.3, 0.06, seed=153, band=(240, 1900)), 63.9, 1.0, 0.0)
# S16 mountain wind / low cloud rumble
add_sfx(wind_layer(6.2, 0.08, seed=161), 68.8, 1.0, 0.0)
r = np.random.default_rng(162); tt = np.arange(int(6.0 * SR)) / SR
rum = fft_filter(r.standard_normal(len(tt)), 28, 120) * (0.6 + 0.25 * np.sin(2 * np.pi * 0.18 * tt)) * np.minimum(1, tt / 1.0) * np.minimum(1, (6.0 - tt) / 1.5)
add_sfx((0.11 * rum).astype(np.float32), 69.0, 1.0, 0.0)

print("synth done", flush=True)

# ============================================================================= MIX / MASTER
# hard music gap 54.72–55.08 (0.36s) for the hotpot transition
g0, g1 = int(54.72 * SR), int(55.08 * SR)
ramp_n = int(0.006 * SR)
music[g0 - ramp_n:g0] *= np.linspace(1, 0, ramp_n)[:, None]
music[g0:g1] = 0.0
music[g1:g1 + ramp_n] *= np.linspace(0, 1, ramp_n)[:, None]
# gentle sidechain duck under key SFX moments (clink/laugh 66.5–67.9)
duck = np.ones(N, dtype=np.float32)
d0, d1 = int(66.45 * SR), int(67.95 * SR)
dn = d1 - d0
win = np.sin(np.pi * np.clip(np.arange(dn) / (0.25 * SR), 0, 1) * 0.5) ** 2
wout = np.sin(np.pi * np.clip((dn - np.arange(dn)) / (0.3 * SR), 0, 1) * 0.5) ** 2
duck[d0:d1] = 1.0 - 0.22 * np.minimum(win, wout)
music *= duck[:, None]
# global fades
fi = int(0.8 * SR); music[:fi] *= np.linspace(0, 1, fi)[:, None] ** 1.2; sfx[:fi] *= np.linspace(0, 1, fi)[:, None] ** 1.2
fo0 = int(73.2 * SR)
fo = N - fo0
music[fo0:] *= (np.linspace(1, 0, fo) ** 1.4)[:, None]
sfx[fo0:] *= (np.linspace(1, 0, fo) ** 1.2)[:, None]
# end pad tail cut gentle at very end
endn = int(0.05 * SR); music[-endn:] *= np.linspace(1, 0, endn)[:, None]; sfx[-endn:] *= np.linspace(1, 0, endn)[:, None]

def soft_limit(x, thresh=0.92):
    # soft tanh limiter, preserves low-level detail
    return (np.tanh(x / thresh) * thresh).astype(np.float32)

def write_wav(path, data, sr=SR):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    d = np.clip(data, -0.999, 0.999)
    # 16-bit PCM with TPDF dither
    dith = (rng.random(d.shape) - rng.random(d.shape)) / 32768.0
    pcm = np.clip(np.round((d + dith) * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
    print("wrote", path, "peak", float(np.max(np.abs(d))), "rms", float(np.sqrt(np.mean(d ** 2))), flush=True)

mix = (0.85 * music + 0.80 * sfx).astype(np.float32)
# pre-limit if too hot
pk = float(np.max(np.abs(mix)))
print("premix peak", pk, "music rms", float(np.sqrt(np.mean(music ** 2))), "sfx rms", float(np.sqrt(np.mean(sfx ** 2))), flush=True)
if pk > 1.2:
    mix = mix * (1.2 / pk)
mix = soft_limit(mix, 0.95)
music_stem = soft_limit(music * 0.9, 0.95)
sfx_stem = soft_limit(sfx * 0.9, 0.95)
write_wav(ROOT / "audio" / "premix.wav", mix)
write_wav(ROOT / "audio" / "stems" / "music.wav", music_stem)
write_wav(ROOT / "audio" / "stems" / "sfx.wav", sfx_stem)

# loudness normalization with ffmpeg loudnorm (two-pass, linear)
premix = str(ROOT / "audio" / "premix.wav"); outwav = str(ROOT / "output" / "audio_mix.wav")
Path(outwav).parent.mkdir(parents=True, exist_ok=True)
def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
p1 = run([FFMPEG, "-hide_banner", "-nostats", "-i", premix, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
txt = p1.stderr
m = re.search(r"\{\s*\"input_i\".*?\}", txt, re.S)
stats = json.loads(m.group(0)) if m else {}
print("loudnorm pass1:", stats, flush=True)
if stats:
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
          f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:offset={stats['target_offset']}:linear=true:print_format=summary")
else:
    af = "loudnorm=I=-14:TP=-1.5:LRA=11"
p2 = run([FFMPEG, "-y", "-hide_banner", "-nostats", "-i", premix, "-af", af, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", outwav])
print("loudnorm pass2 rc", p2.returncode, p2.stderr[-600:], flush=True)
# measure final
p3 = run([FFMPEG, "-hide_banner", "-nostats", "-i", outwav, "-filter_complex", "ebur128=peak=true", "-f", "null", "-"])
meas = p3.stderr
idx = meas.rfind("Summary:")
print("FINAL_MEASURE:/n" + meas[idx:idx + 900] if idx >= 0 else meas[-900:], flush=True)
(ROOT / "audio" / "loudness_report.txt").write_text("PASS1\n" + json.dumps(stats, indent=2) + "\n\nFINAL\n" + (meas[idx:] if idx >= 0 else meas[-1500:]), encoding="utf-8")
print("AUDIO_DONE", flush=True)
