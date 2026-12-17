# Two short UI chimes for the tutorial (16-bit mono 44.1 kHz WAV, next to this script):
#   S_ObjectiveNew.wav  - soft two-note "ding-dong" up (new objective)
#   S_ObjectiveDone.wav - brighter three-note arpeggio (step completed)
# python make_chimes.py
import os
import wave
import numpy as np

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))


def bell(freq, dur, amp=0.5):
    t = np.arange(int(SR * dur)) / SR
    env = np.exp(-t * 6.0) * np.minimum(1.0, t / 0.004)          # fast attack, bell decay
    tone = (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 2.0 * t)
            + 0.12 * np.sin(2 * np.pi * freq * 3.01 * t))         # a little metallic shimmer
    return amp * env * tone / 1.47


def sequence(notes, gap, tail=0.7):
    total = int(SR * (gap * (len(notes) - 1) + tail))
    out = np.zeros(total)
    for i, (f, a) in enumerate(notes):
        s = bell(f, tail, a)
        start = int(SR * gap * i)
        out[start:start + len(s)] += s[:total - start]
    return out


def save(name, data):
    data = data / max(1e-6, np.abs(data).max()) * 0.6               # leave headroom
    pcm = (data * 32767).astype(np.int16)
    with wave.open(os.path.join(HERE, name), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == '__main__':
    save('S_ObjectiveNew.wav', sequence([(659.25, 0.5), (987.77, 0.45)], 0.13, 0.8))            # E5 -> B5
    save('S_ObjectiveDone.wav', sequence([(783.99, 0.4), (987.77, 0.4), (1318.51, 0.45)], 0.08, 0.7))  # G5 B5 E6
