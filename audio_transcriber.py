import os
import time
import queue
from threading import Thread
from subprocess import Popen, PIPE, DEVNULL
from utils import save_results, calculate_duration, transcribe_audio, chunk_transcription
from config import SAMPLE_RATE, ffmpeg_path, system_audio_device, microphone_device, model
from vosk import KaldiRecognizer
from open_ai_service import ChatOpenAIService
from audio_recorder import AudioRecorder

merged_queue = queue.Queue()

class AudioTranscriber:
    def __init__(self):
        self.transcriptions = []
        self.chat_service = ChatOpenAIService()

    def run(self):
        # Generate timestamp based on program start time
        timestamp = time.strftime("%Y-%m-%d_%H-%M-%S")
        folder_name = "meeting_insights"
        os.makedirs(folder_name, exist_ok=True)

        # Initialize audio recording with timestamp
        recorder = AudioRecorder(
            ffmpeg_path=ffmpeg_path,
            mic_device=microphone_device,
            speaker_device=system_audio_device,
            timestamp=timestamp,
            sample_rate=SAMPLE_RATE
        )

        # Start recording audio in a separate thread
        record_thread = Thread(target=recorder.record_audio)
        record_thread.start()

        # Start transcription processes
        system_process = Popen(
            [ffmpeg_path, "-f", "dshow", "-i", system_audio_device, "-ar", str(SAMPLE_RATE), "-ac", "1", "-f", "s16le", "-"],
            stdout=PIPE,
            stderr=DEVNULL
        )
        mic_process = Popen(
            [ffmpeg_path, "-f", "dshow", "-i", microphone_device, "-ar", str(SAMPLE_RATE), "-ac", "1", "-f", "s16le", "-"],
            stdout=PIPE,
            stderr=DEVNULL
        )

        system_thread = Thread(target=transcribe_audio, args=(system_process, KaldiRecognizer(model, SAMPLE_RATE), "System Audio", merged_queue))
        mic_thread = Thread(target=transcribe_audio, args=(mic_process, KaldiRecognizer(model, SAMPLE_RATE), "Microphone", merged_queue))

        system_thread.start()
        mic_thread.start()

        start_time = time.time()
        try:
            transcription_file_path = os.path.join(folder_name, f"summarized_text_{timestamp}.txt")
            with open(transcription_file_path, "w", encoding="utf-8") as output_file:
                while True:
                    try:
                        _, text = merged_queue.get(timeout=1)
                        self.transcriptions.append(text)
                        output_file.write(f"{text}\n")
                        output_file.flush()
                        print(text)
                    except queue.Empty:
                        continue
        except KeyboardInterrupt:
            print("\nStopping transcription...")
        finally:
            system_process.terminate()
            mic_process.terminate()
            system_thread.join()
            mic_thread.join()

            # Stop the audio recording
            record_thread.join()

        # Process the transcription in chunks
        final_summary = []
        final_todo_list = []

        full_transcription = " ".join(self.transcriptions)
        chunk_size = 1000  # Adjust this based on the LLM's token limit

        for chunk in chunk_transcription(full_transcription, chunk_size):
            # Summarize and find to-dos for each chunk
            summary = self.chat_service.summarize_transcription(chunk)
            todos = self.chat_service.generate_todo_list(summary)

            if summary.strip():
                final_summary.append(summary.strip())
            for todo in todos:
                if todo.strip():
                    final_todo_list.append(f"- {todo.strip()}")

        # Save results with the same timestamp
        duration = calculate_duration(start_time)
        save_results(final_summary, final_todo_list, duration, timestamp)

        print(f"Audio and transcription saved with timestamp: {timestamp}")
