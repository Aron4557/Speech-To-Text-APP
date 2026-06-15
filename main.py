import tkinter as tk
from gui import SpeechToTextApp

if __name__ == "__main__":
    root = tk.Tk()
    app = SpeechToTextApp(root)
    root.mainloop()