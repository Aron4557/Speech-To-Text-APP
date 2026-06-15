from faster_whisper import WhisperModel
import numpy as np
import sounddevice as sd
import threading
import queue

class Transcriber:
    def __init__(self, model_size="tiny", on_text=None):
        print("Loading Whisper model, please wait...")
        self.model = WhisperModel(
            model_size,
            device="cpu",
            compute_type="int8"
        )
        self.on_text = on_text
        self.is_running = False
        self.sample_rate = 16000
        self.chunk_duration = 1
        self.audio_queue = queue.Queue()
        print("Model ready!")

    def _process_queue(self):
        while self.is_running:
            try:
                audio = self.audio_queue.get(timeout=1)
                if len(audio) < self.sample_rate:
                    continue

                segments, _ = self.model.transcribe(
                    audio,
                    language="en",
                    beam_size=1,
                    vad_filter=True,
                    vad_parameters=dict(min_silence_duration_ms=300)
                )

                text = " ".join([s.text for s in segments]).strip()
                if text and self.on_text:
                    self.on_text(text)

            except queue.Empty:
                continue
            except Exception as e:
                print(f"Transcription error: {e}")
                continue

    def _listen_loop(self):
        chunk_samples = self.chunk_duration * self.sample_rate
        try:
            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=1,
                dtype="float32",
                blocksize=chunk_samples
            ) as stream:
                while self.is_running:
                    audio_chunk, _ = stream.read(chunk_samples)
                    audio = audio_chunk.flatten().astype(np.float32)
                    if np.max(np.abs(audio)) > 0.01:
                        self.audio_queue.put(audio)
        except Exception as e:
            print(f"Microphone error: {e}")

    def start(self):
        self.is_running = True
        threading.Thread(target=self._listen_loop, daemon=True).start()
        threading.Thread(target=self._process_queue, daemon=True).start()

    def stop(self):
        self.is_running = False