import pygame
import numpy as np

pygame.mixer.init(frequency=44100, size=-16, channels=1)

# ==== Tipuri de forme de undă ====
def waveform(form, frequency, duration, sample_rate=44100):
    t = np.linspace(0, duration, int(sample_rate * duration), False)

    if form == "Sine":
        wave = np.sin(2 * np.pi * frequency * t)

    elif form == "Square":
        # pătrat moale (cu ușoară rotunjire)
        wave = np.sign(np.sin(2 * np.pi * frequency * t)) * 0.8 + 0.2 * np.sin(4 * np.pi * frequency * t)

    elif form == "Saw":
        # sawtooth luminos (cu armonice clare)
        wave = 2 * (t * frequency - np.floor(0.5 + t * frequency))
        wave += 0.3 * np.sin(2 * np.pi * frequency * t)  # ușor „rotunjit”

    elif form == "Piano":
        # mix armonic pian-sintetic
        base = np.sin(2 * np.pi * frequency * t)
        overtone = 0.5 * np.sin(4 * np.pi * frequency * t)
        wave = (base + overtone) * np.exp(-3 * t)

    else:
        wave = np.sin(2 * np.pi * frequency * t)

    # normalizare
    wave /= np.max(np.abs(wave))
    return wave


def generate_tone(frequency, duration=0.5, sample_rate=44100, form="Piano"):
    """Generează un ton pentru instrumentul ales."""
    tone = waveform(form, frequency, duration, sample_rate)
    audio = (tone * 32767).astype(np.int16)

    # compatibilitate cu mixer stereo
    if pygame.mixer.get_init() is not None and pygame.mixer.get_init()[2] == 2:
        audio = np.column_stack((audio, audio))

    return pygame.sndarray.make_sound(audio)


def play_chord(base_freq, duration=0.5, form="Piano"):
    """Redă un acord triadic."""
    third = base_freq * 1.26
    fifth = base_freq * 1.5

    tone_main = generate_tone(base_freq, duration, form=form)
    tone_third = generate_tone(third, duration, form=form)
    tone_fifth = generate_tone(fifth, duration, form=form)

    tone_main.play()
    tone_third.play()
    tone_fifth.play()


def build_chord_array(base_freq, duration=0.5, sample_rate=44100, form="Piano"):
    """Construiește un acord triadic sub formă de array pentru export."""
    main = waveform(form, base_freq, duration, sample_rate)
    third = waveform(form, base_freq * 1.26, duration, sample_rate)
    fifth = waveform(form, base_freq * 1.5, duration, sample_rate)
    chord = (main + third + fifth) / 3  # media acordului
    return chord
