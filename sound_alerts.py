import sounddevice as sd
import numpy as np
import threading

class SoundAlertDetector:
    def __init__(self, on_alert=None):
        """
        on_alert: callback function called with alert message
        e.g. on_alert("🔔 Bell detected!")
        """
        self.on_alert = on_alert
        self.is_running = False
        self.sample_rate = 16000
        self.chunk_duration = 1       # check every 1 second

        # Thresholds
        self.BELL_THRESHOLD = 0.8     # high sudden volume spike
        self.APPLAUSE_THRESHOLD = 0.3 # sustained mid-level noise

    def _analyze_chunk(self, audio):
        audio = audio.flatten()
        rms = np.sqrt(np.mean(audio ** 2))       # overall volume
        peak = np.max(np.abs(audio))             # peak volume

        if peak > self.BELL_THRESHOLD:
            if self.on_alert:
                self.on_alert("🔔 Bell / Loud Sound Detected!")

        elif rms > self.APPLAUSE_THRESHOLD:
            if self.on_alert:
                self.on_alert("👏 Applause Detected!")

    def _listen_loop(self):
        chunk_samples = self.chunk_duration * self.sample_rate
        with sd.InputStream(samplerate=self.sample_rate, channels=1, dtype="float32") as stream:
            while self.is_running:
                audio_chunk, _ = stream.read(chunk_samples)
                self._analyze_chunk(audio_chunk)

    def start(self):
        self.is_running = True
        threading.Thread(target=self._listen_loop, daemon=True).start()

    def stop(self):
        self.is_running = False