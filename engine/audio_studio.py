"""
Ape With WiFi — Neural Multi-Voice Audio, Lip-Sync & Foley SFX Studio
100% original copyright-free procedural foley + lo-fi pizzicato groove + 4 distinct Piper neural voices.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import re
import wave
import math
import hashlib
import numpy as np
from piper_tts.voice import PiperVoice
from piper_tts.config import SynthesisConfig

SAMPLE_RATE = 22050
FPS = 12  # Authentic 2D animation 'on twos' (12 drawn frames/sec -> muxed at 24fps MP4)
VOICES_DIR = "/home/antigravity/ape-with-wifi/voices"
VOICE_CACHE_DIR = "/home/antigravity/ape-with-wifi/output/.voice_cache"

VOICE_PROFILES = {
    "milo": {"model": "milo.onnx", "length_scale": 0.87, "noise_scale": 0.667, "pitch_ratio": 1.0},
    "chadwick": {"model": "chadwick.onnx", "length_scale": 0.84, "noise_scale": 0.72, "pitch_ratio": 1.03},
    "chloe": {"model": "chloe.onnx", "length_scale": 0.89, "noise_scale": 0.65, "pitch_ratio": 1.0},
    "grug": {"model": "grug.onnx", "length_scale": 0.94, "noise_scale": 0.75, "pitch_ratio": 0.88},
}

_LOADED_VOICES = {}


def get_voice(speaker: str) -> PiperVoice:
    speaker = speaker if speaker in VOICE_PROFILES else "milo"
    if speaker not in _LOADED_VOICES:
        import onnxruntime as ort
        _orig_so = ort.SessionOptions
        def _single_thread_so():
            so = _orig_so()
            so.intra_op_num_threads = 1
            so.inter_op_num_threads = 1
            return so
        ort.SessionOptions = _single_thread_so
        try:
            model_path = os.path.join(VOICES_DIR, VOICE_PROFILES[speaker]["model"])
            _LOADED_VOICES[speaker] = PiperVoice.load(model_path, use_cuda=False)
        finally:
            ort.SessionOptions = _orig_so
    return _LOADED_VOICES[speaker]


def _resample_pitch(audio: np.ndarray, ratio: float) -> np.ndarray:
    """Simple pitch/formant shift for Grug's caveman brain or Chadwick's hype voice."""
    if abs(ratio - 1.0) < 0.01 or len(audio) < 16:
        return audio
    new_len = int(len(audio) / ratio)
    x_old = np.linspace(0.0, 1.0, len(audio), endpoint=False)
    x_new = np.linspace(0.0, 1.0, new_len, endpoint=False)
    return np.interp(x_new, x_old, audio).astype(np.float32)


def _trim_silence(audio: np.ndarray, thresh: float = 0.012) -> np.ndarray:
    if len(audio) == 0:
        return audio
    idx = np.where(np.abs(audio) > thresh)[0]
    if len(idx) == 0:
        return audio
    pad_head = int(0.03 * SAMPLE_RATE)
    pad_tail = int(0.08 * SAMPLE_RATE)
    start = max(0, idx[0] - pad_head)
    end = min(len(audio), idx[-1] + pad_tail)
    return audio[start:end]


def synthesize_line(speaker: str, text: str) -> np.ndarray:
    speaker = speaker if speaker in VOICE_PROFILES else "milo"
    clean_text = text.replace("—", ", ").replace("–", ", ").strip()
    os.makedirs(VOICE_CACHE_DIR, exist_ok=True)
    key = hashlib.sha1(f"{speaker}|{clean_text}".encode("utf-8")).hexdigest()[:20]
    cache_path = os.path.join(VOICE_CACHE_DIR, f"{key}.npy")
    if os.path.exists(cache_path):
        try:
            return np.load(cache_path)
        except Exception:
            pass

    prof = VOICE_PROFILES[speaker]
    voice = get_voice(speaker)
    eff_len = prof["length_scale"] * prof["pitch_ratio"]
    cfg = SynthesisConfig(length_scale=eff_len, noise_scale=prof["noise_scale"])
    chunks = list(voice.synthesize(clean_text, syn_config=cfg))
    if not chunks:
        return np.zeros(int(0.5 * SAMPLE_RATE), dtype=np.float32)
    parts = []
    for ch in chunks:
        arr = np.asarray(ch.audio_float_array, dtype=np.float32)
        if ch.sample_rate != SAMPLE_RATE and len(arr) > 0:
            ratio = ch.sample_rate / float(SAMPLE_RATE)
            arr = _resample_pitch(arr, ratio)
        parts.append(arr)
    audio = np.concatenate(parts) if parts else np.zeros(int(0.5 * SAMPLE_RATE), dtype=np.float32)
    audio = _resample_pitch(audio, prof["pitch_ratio"])
    audio = _trim_silence(audio)
    peak = float(np.max(np.abs(audio))) if len(audio) else 0.0
    if peak > 1e-4:
        audio = audio * (0.85 / peak)
    tmp_cache = f"{cache_path}.{os.getpid()}.tmp.npy"
    np.save(tmp_cache, audio)
    os.replace(tmp_cache, cache_path)
    return audio


def extract_visemes_and_energy(audio: np.ndarray, fps: int = FPS):
    """
    Returns (visemes, energies) per animation frame.
    Viseme IDs:
      0 = closed / resting expression
      1 = small_open (eh / ih)
      2 = wide_ah (loud open vowel)
      3 = round_oh (mid vowel)
      4 = teeth_grit (high ZCR consonant s/t/k/f)
    """
    samples_per_frame = SAMPLE_RATE / float(fps)
    n_frames = max(1, int(math.ceil(len(audio) / samples_per_frame)))
    visemes = []
    energies = []
    for f in range(n_frames):
        s0 = int(f * samples_per_frame)
        s1 = min(len(audio), int((f + 1) * samples_per_frame))
        seg = audio[s0:s1]
        if len(seg) < 8:
            visemes.append(0)
            energies.append(0.0)
            continue
        rms = float(np.sqrt(np.mean(seg * seg)))
        energy = min(1.0, rms / 0.24)
        energies.append(energy)
        if rms < 0.025:
            visemes.append(0)
            continue
        zcr = float(np.mean(np.abs(np.diff(np.signbit(seg)))))
        if zcr > 0.24:
            visemes.append(4)  # sibilant / consonant grit
        elif rms > 0.16:
            visemes.append(2)  # wide ah
        elif (f // 2) % 2 == 0 and rms > 0.08:
            visemes.append(3)  # round oh
        else:
            visemes.append(1)  # small open
    return visemes, energies


def align_words(text: str, duration_sec: float, start_offset: float = 0.0):
    """Syllable/character-weighted word timestamps for kinetic pop captions."""
    raw_words = [w for w in re.split(r"\s+", text.strip()) if w]
    if not raw_words:
        return []
    weights = []
    for w in raw_words:
        alpha = re.sub(r"[^A-Za-z0-9]", "", w)
        weight = max(1.6, float(len(alpha)) ** 0.75)
        if w.endswith((",", ";", ":", "—")):
            weight += 1.4
        elif w.endswith((".", "!", "?")):
            weight += 2.0
        weights.append(weight)
    total_w = sum(weights)
    active_dur = max(0.2, duration_sec - 0.06)
    cursor = start_offset + 0.02
    timings = []
    for w, wt in zip(raw_words, weights):
        wd = active_dur * (wt / total_w)
        timings.append({"word": w, "start": round(cursor, 3), "end": round(cursor + wd, 3)})
        cursor += wd
    return timings


def make_sfx(kind: str) -> np.ndarray:
    """Synthesizes punchy comedic animation foley SFX at 22050 Hz."""
    sr = SAMPLE_RATE
    if kind == "pop":
        dur = 0.09
        t = np.linspace(0, dur, int(sr * dur), endpoint=False)
        freq = 320 + 620 * (t / dur) ** 1.5
        sig = np.sin(2 * np.pi * np.cumsum(freq) / sr) * np.exp(-t * 32)
    elif kind == "whoosh":
        dur = 0.22
        t = np.linspace(0, dur, int(sr * dur), endpoint=False)
        rng = np.random.default_rng(42)
        noise = rng.normal(0, 1, len(t))
        # Moving bandpass approximation via envelope + swept sine
        env = np.sin(np.pi * t / dur) ** 1.6
        sweep = np.sin(2 * np.pi * (240 + 480 * (1 - t / dur)) * t)
        kernel = np.ones(14) / 14.0
        smooth_noise = np.convolve(noise, kernel, mode="same")
        sig = (0.75 * smooth_noise + 0.25 * sweep) * env
    elif kind == "thud":
        # Punchy Vine-boom style comedy bass thud
        dur = 0.36
        t = np.linspace(0, dur, int(sr * dur), endpoint=False)
        freq = 135 * np.exp(-t * 7.5) + 38
        sig = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(freq) / sr)) * np.exp(-t * 6.5)
    elif kind == "kaching":
        dur = 0.34
        t = np.linspace(0, dur, int(sr * dur), endpoint=False)
        bell1 = np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 14)
        bell2 = np.sin(2 * np.pi * 2637 * np.maximum(0, t - 0.06)) * np.exp(-np.maximum(0, t - 0.06) * 9) * (t > 0.06)
        sig = 0.55 * bell1 + 0.65 * bell2
    elif kind == "scratch":
        dur = 0.20
        t = np.linspace(0, dur, int(sr * dur), endpoint=False)
        freq = 900 - 720 * np.sin(np.pi * t / dur)
        sig = np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(freq) / sr)) * np.exp(-t * 7)
    elif kind == "ding":
        dur = 0.32
        t = np.linspace(0, dur, int(sr * dur), endpoint=False)
        sig = (0.7 * np.sin(2 * np.pi * 1318.5 * t) + 0.3 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t * 8.5)
    elif kind == "slap":
        dur = 0.14
        t = np.linspace(0, dur, int(sr * dur), endpoint=False)
        rng = np.random.default_rng(7)
        snap = rng.normal(0, 1, len(t)) * np.exp(-t * 45)
        body = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 28)
        sig = 0.7 * snap + 0.5 * body
    elif kind == "buzz":
        dur = 0.24
        t = np.linspace(0, dur, int(sr * dur), endpoint=False)
        raw = np.sign(np.sin(2 * np.pi * 145 * t)) * 0.5 + np.sin(2 * np.pi * 290 * t) * 0.5
        sig = raw * np.exp(-t * 6.0)
    elif kind == "rimshot":
        dur = 0.35
        t = np.linspace(0, dur, int(sr * dur), endpoint=False)
        ba = np.sin(2 * np.pi * 155 * t) * np.exp(-t * 24) * (t < 0.11)
        dum = np.sin(2 * np.pi * 115 * np.maximum(0, t - 0.11)) * np.exp(-np.maximum(0, t - 0.11) * 18) * ((t >= 0.11) & (t < 0.23))
        tss_t = np.maximum(0, t - 0.23)
        rng = np.random.default_rng(19)
        tss = rng.normal(0, 0.5, len(t)) * np.exp(-tss_t * 18) * (t >= 0.23)
        sig = ba + dum + tss
    else:
        return np.zeros(1, dtype=np.float32)

    peak = float(np.max(np.abs(sig)))
    if peak > 1e-4:
        sig = sig / peak
    return (sig * 0.28).astype(np.float32)


def make_quirky_backing_track(total_samples: int, seed: int = 1) -> np.ndarray:
    """
    100% original copyright-free subtle pizzicato / wooden marimba comedy groove.
    Mixed very gently under voiceover so there is zero dead air and zero Content ID claims.
    """
    sr = SAMPLE_RATE
    track = np.zeros(total_samples, dtype=np.float32)
    bpm = 114.0
    step_sec = (60.0 / bpm) / 2.0  # eighth notes
    step_samples = int(step_sec * sr)
    # Playful C minor pentatonic / quirky Dorian marimba notes (Hz)
    scale = [130.81, 155.56, 174.61, 196.00, 233.08, 261.63, 311.13, 349.23, 392.00]
    pattern = [0, -1, 3, -1, 5, 3, -1, 2, 0, -1, 4, -1, 6, -1, 3, -1]
    offset = seed % len(pattern)

    note_dur = int(0.16 * sr)
    t_note = np.linspace(0, 0.16, note_dur, endpoint=False)
    env = np.exp(-t_note * 24.0) * (1.0 - np.exp(-t_note * 220.0))

    pos = 0
    step_idx = 0
    while pos < total_samples:
        deg = pattern[(step_idx + offset) % len(pattern)]
        if deg >= 0:
            freq = scale[deg % len(scale)]
            tone = (0.75 * np.sin(2 * np.pi * freq * t_note) + 0.25 * np.sin(2 * np.pi * freq * 2.0 * t_note)) * env
            end = min(total_samples, pos + note_dur)
            track[pos:end] += (tone[: end - pos] * 0.052).astype(np.float32)
        # Soft brush tick on off-beats
        if step_idx % 2 == 1:
            tick_len = min(int(0.025 * sr), total_samples - pos)
            if tick_len > 4:
                rng = np.random.default_rng(step_idx + 100)
                tick = rng.normal(0, 1, tick_len) * np.exp(-np.linspace(0, 1, tick_len) * 8) * 0.015
                track[pos : pos + tick_len] += tick.astype(np.float32)
        pos += step_samples
        step_idx += 1
    return track


def build_episode_audio(beats: list, wav_out_path: str, seed: int = 1):
    """
    Synthesizes all beats for a Short or Full Episode, returning:
      - total_frames (int at FPS=24)
      - timeline_beats: enriched beat dicts with frame ranges, visemes, energies, word timings
    """
    beat_gap_samples = int(0.14 * SAMPLE_RATE)  # crisp 140ms comedic cut pause
    tail_pad_samples = int(0.18 * SAMPLE_RATE)

    rendered_segments = []
    cursor_samples = int(0.06 * SAMPLE_RATE)  # 60ms head pad

    timeline_beats = []
    for idx, beat in enumerate(beats):
        voice_pcm = synthesize_line(beat.get("speaker", "milo"), beat["line"])
        seg_len = len(voice_pcm) + (beat_gap_samples if idx < len(beats) - 1 else tail_pad_samples)
        start_sec = cursor_samples / float(SAMPLE_RATE)
        voice_dur_sec = len(voice_pcm) / float(SAMPLE_RATE)
        end_sec = (cursor_samples + seg_len) / float(SAMPLE_RATE)

        start_frame = int(round(start_sec * FPS))
        end_frame = max(start_frame + 1, int(round(end_sec * FPS)))

        # Pad voice_pcm to full beat length so visemes stay 0 during the 140ms pause
        full_beat_voice = np.zeros(seg_len, dtype=np.float32)
        full_beat_voice[: len(voice_pcm)] = voice_pcm
        visemes, energies = extract_visemes_and_energy(full_beat_voice, fps=FPS)

        words = align_words(beat["line"], voice_dur_sec, start_offset=start_sec)

        enriched = dict(beat)
        enriched.update(
            {
                "beat_index": idx,
                "start_sec": start_sec,
                "end_sec": end_sec,
                "start_frame": start_frame,
                "end_frame": end_frame,
                "visemes": visemes,
                "energies": energies,
                "words": words,
            }
        )
        timeline_beats.append(enriched)
        rendered_segments.append((cursor_samples, full_beat_voice, beat.get("sfx", "pop")))
        cursor_samples += seg_len

    total_samples = cursor_samples
    master = make_quirky_backing_track(total_samples, seed=seed)

    for start_samp, voice_buf, sfx_name in rendered_segments:
        end_samp = min(total_samples, start_samp + len(voice_buf))
        master[start_samp:end_samp] += voice_buf[: end_samp - start_samp]
        if sfx_name:
            sfx_buf = make_sfx(sfx_name)
            s_end = min(total_samples, start_samp + len(sfx_buf))
            master[start_samp:s_end] += sfx_buf[: s_end - start_samp]

    # Soft limiter so SFX + voice never clip
    master = np.tanh(master * 1.08) * 0.92
    pcm16 = np.clip(master * 32767.0, -32767, 32767).astype(np.int16)

    os.makedirs(os.path.dirname(wav_out_path), exist_ok=True)
    with wave.open(wav_out_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm16.tobytes())

    total_frames = int(math.ceil((total_samples / float(SAMPLE_RATE)) * FPS))
    if timeline_beats:
        timeline_beats[-1]["end_frame"] = max(timeline_beats[-1]["end_frame"], total_frames)
    return total_frames, timeline_beats
