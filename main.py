import tkinter as tk
from visualizerApp import MathMusicVisualizer


def main():
    root = tk.Tk()
    app = MathMusicVisualizer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
