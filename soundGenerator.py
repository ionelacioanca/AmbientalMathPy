import pygame

pygame.mixer.init(frequency=44100, size=-16, channels=1)

import numpy as np

# Functie pentru generarea unui ton sinusoidal
def generate_ton(frequency, duration=0.3, sample_rate=44100):
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    tone = np.sin(2 * np.pi * frequency * t)
    audio = (tone * 32767).astype(np.int16)
    return pygame.sndarray.make_sound(audio)

def play_sound(digits, note_mapping, duration=0.3):
    for d in digits:
        freq = note_mapping.get(d, 261.63) # setam C4 ca default
        sound = generate_ton(freq, duration)
        sound.play()
        pygame.time.wait(int(duration * 1000))