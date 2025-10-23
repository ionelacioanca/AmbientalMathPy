import tkinter as tk
from tkinter import ttk, messagebox
import threading
import numpy as np
import pygame
import time
from scipy.io.wavfile import write
from constants import NOTE_MAPPING, PI, E, PHI, SQRT2, SQRT3
from soundGenerator import generate_tone
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

# Inițializăm mixerul Pygame pentru redare audio
pygame.mixer.init(frequency=44100, size=-16, channels=1)


class MathMusicVisualizer:
    def __init__(self, master):
        self.master = master
        self.master.title("🎶 Math Music Generator")
        self.master.geometry("700x550")
        self.master.configure(bg="#101820")

        # ===== Titlu =====
        tk.Label(
            master,
            text="🎵 Generator de Muzică Algoritmică din Constante Matematice",
            bg="#101820", fg="#9ac756", font=("Segoe UI", 13, "bold")
        ).pack(pady=10)

        # ===== Butoane pentru constante =====
        frame_consts = tk.Frame(master, bg="#101820")
        frame_consts.pack(pady=10)

        self.constants = {
            "π": PI,
            "e": E,
            "φ": PHI,
            "√2": SQRT2,
            "√3": SQRT3
        }

        # Dicționar pentru butoane, ca să le putem modifica vizual
        self.constant_buttons = {}
        for const_name in self.constants:
            btn = tk.Button(
                frame_consts, text=const_name, font=("Segoe UI", 11, "bold"),
                bg="#9ac756", fg="#101820", width=6, relief="raised",
                command=lambda c=const_name: self.select_constant(c)
            )
            btn.pack(side="left", padx=8)
            self.constant_buttons[const_name] = btn

        # ===== Combobox pentru lungimea secvenței =====
        frame_length = tk.Frame(master, bg="#101820")
        frame_length.pack(pady=10)

        tk.Label(frame_length, text="Lungimea secvenței:", bg="#101820", fg="white",
                 font=("Segoe UI", 10)).pack(side="left", padx=5)
        self.combo_length = ttk.Combobox(
            frame_length,
            values=["20", "30", "40", "50", "100", "150", "200", "250", "300", "350", "400", "450", "500"],
            state="readonly", width=5
        )
        self.combo_length.set("20")
        self.combo_length.pack(side="left")

        # ===== Selector de instrument =====
        frame_instr = tk.Frame(master, bg="#101820")
        frame_instr.pack(pady=5)

        tk.Label(frame_instr, text="Instrument:", bg="#101820", fg="white", font=("Segoe UI", 10)).pack(side="left",
                                                                                                        padx=5)
        self.combo_instr = ttk.Combobox(
            frame_instr,
            values=["Piano", "Sine", "Square", "Saw"],
            state="readonly",
            width=10
        )
        self.combo_instr.set("Piano")
        self.combo_instr.pack(side="left")

        # ===== Etichete pentru cifră și frecvență =====
        self.note_label = tk.Label(master, text="Cifra curentă: ", bg="#101820", fg="#9ac756", font=("Consolas", 14))
        self.note_label.pack(pady=8)

        self.freq_label = tk.Label(master, text="Frecvență (Hz): ", bg="#101820", fg="#9ac756", font=("Consolas", 12))
        self.freq_label.pack()

        # ===== Zona pentru grafic =====
        fig, self.ax = plt.subplots(figsize=(6, 2.5), facecolor="#101820")
        self.ax.set_facecolor("#101820")
        self.ax.tick_params(colors="white")
        self.ax.spines['bottom'].set_color("white")
        self.ax.spines['left'].set_color("white")
        self.line, = self.ax.plot([], [], color="#9ac756")
        self.canvas = FigureCanvasTkAgg(fig, master)
        self.canvas.get_tk_widget().pack(pady=10)

        # ===== Butoane Play, Stop & Download =====
        frame_actions = tk.Frame(master, bg="#101820")
        frame_actions.pack(pady=15)

        # ▶️ Play
        tk.Button(frame_actions, text="▶️ Play", command=self.start_playback,
                  bg="#9ac756", fg="#101820", font=("Segoe UI", 11, "bold"),
                  width=10, relief="flat").pack(side="left", padx=10)

        # ⏹️ Stop
        tk.Button(frame_actions, text="⏹️ Stop", command=self.stop_playback,
                  bg="#9ac756", fg="#101820", font=("Segoe UI", 11, "bold"),
                  width=10, relief="flat").pack(side="left", padx=10)

        # 💾 Download
        tk.Button(frame_actions, text="💾 Download", command=self.export_wav,
                  bg="#9ac756", fg="#101820", font=("Segoe UI", 11, "bold"),
                  width=10, relief="flat").pack(side="left", padx=10)

        # ===== Bara de status =====
        self.status_label = tk.Label(master, text="Alege o constantă", bg="#101820", fg="white", font=("Segoe UI", 10))
        self.status_label.pack(fill="x", pady=5)

        # ===== Variabile interne =====
        self.selected_constant = None
        self.current_audio = None
        self.playing = False

    def select_constant(self, const_name):
        """Setează constantă și evidențiază butonul selectat"""
        for name, btn in self.constant_buttons.items():
            if name == const_name:
                btn.config(relief="sunken", bg="#d0f0c0")  # verde-pal
            else:
                btn.config(relief="raised", bg="#9ac756")

        self.selected_constant = const_name
        self.status_label.config(text=f"Constanta selectată: {const_name}")

    def start_playback(self):
        """Pornește redarea melodiei generate."""
        if not self.selected_constant:
            messagebox.showwarning("Atenție", "Selectează o constantă înainte de a reda muzica!")
            return

        if not self.playing:
            self.playing = True
            self.status_label.config(text=f"Redare în curs: {self.selected_constant}")
            threading.Thread(target=self.play_melody, daemon=True).start()

    def stop_playback(self):
        """Oprește imediat redarea muzicii."""
        if self.playing:
            self.playing = False
            pygame.mixer.stop()  # oprește toate sunetele active
            self.status_label.config(text="Redare oprită")

    def play_melody(self):
        """
        Generează și redă melodia pentru constanta selectată
        în stil pianistic (gama C major + acorduri + decay).
        """
        constant_value = str(self.constants[self.selected_constant]).replace(".", "")
        length = int(self.combo_length.get())
        digits = constant_value[:length]

        # gama C major (do, re, mi, fa, sol, la, si, do', re', mi')
        scale = [261.63, 293.66, 329.63, 349.23, 392.00,
                 440.00, 493.88, 523.25, 587.33, 659.25]

        freqs = []
        self.ax.clear()
        self.ax.set_facecolor("#101820")
        self.ax.tick_params(colors="white")
        self.ax.spines['bottom'].set_color("white")
        self.ax.spines['left'].set_color("white")

        for i, d in enumerate(digits):
            if not self.playing:
                break

            # extrage nota din gama C major
            note_index = int(d) % len(scale)
            base_freq = scale[note_index]

            freqs.append(base_freq)
            self.note_label.config(text=f"Cifra: {d}")
            self.freq_label.config(text=f"{base_freq:.2f} Hz")

            # actualizează graficul frecvențelor
            self.line, = self.ax.plot(freqs, color="#9ac756")
            self.canvas.draw()

            # tempo variabil: cifre mari = note mai lungi
            duration = 0.25 + (int(d) / 20)

            instrument = self.combo_instr.get()
            from soundGenerator import play_chord, generate_tone
            play_chord(base_freq, duration, form=instrument)

            # acompaniament bass
            if i % 10 == 0:
                bass = generate_tone(base_freq / 2, duration * 1.5, form=instrument)
                bass.play()

            time.sleep(duration + 0.05)

        self.note_label.config(text="Cifra curentă")
        self.freq_label.config(text="Frecvență (Hz)")
        self.playing = False

    def export_wav(self):
        """Salvează melodia cu acorduri și instrument selectat într-un fișier .wav"""
        if not self.selected_constant:
            messagebox.showwarning("Atenție", "Selectează o constantă pentru a exporta melodia!")
            return

        from soundGenerator import build_chord_array
        constant_value = str(self.constants[self.selected_constant]).replace(".", "")
        length = int(self.combo_length.get())
        digits = constant_value[:length]
        instrument = self.combo_instr.get()

        sample_rate = 44100
        melody = np.array([], dtype=np.float32)

        # gama C major
        scale = [261.63, 293.66, 329.63, 349.23, 392.00,
                 440.00, 493.88, 523.25, 587.33, 659.25]

        for i, d in enumerate(digits):
            base_freq = scale[int(d) % len(scale)]
            duration = 0.25 + (int(d) / 20)
            chord = build_chord_array(base_freq, duration, sample_rate, form=instrument)

            # mic bass la fiecare 10 note
            if i % 10 == 0:
                bass = build_chord_array(base_freq / 2, duration * 1.5, sample_rate, form=instrument)
                chord = np.concatenate((chord, bass))
            melody = np.concatenate((melody, chord))

        # normalizare
        melody = np.int16(melody / np.max(np.abs(melody)) * 32767)

        filename = f"melodie_{self.selected_constant}_{instrument}.wav"
        from scipy.io.wavfile import write
        write(filename, sample_rate, melody)
        messagebox.showinfo("Export reușit", f"Fișierul a fost salvat ca: {filename}")


if __name__ == "__main__":
    root = tk.Tk()
    app = MathMusicVisualizer(root)
    root.mainloop()
