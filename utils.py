from datetime import datetime
import json
import os
import time

def calculate_duration(start_time):
    """
    Calculates the duration in hours, minutes, and seconds.
    """
    end_time = time.time()
    total_seconds = int(end_time - start_time)

    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60

    return f"{hours} hour(s) {minutes} minute(s) {seconds} second(s)"

def transcribe_audio(process, recognizer, source_name, merged_queue):
    while True:
        data = process.stdout.read(4000)
        if len(data) == 0:
            break
        if recognizer.AcceptWaveform(data):
            transcription = json.loads(recognizer.Result()).get("text", "")
            if transcription:
                merged_queue.put((time.time(), transcription))

def chunk_transcription(transcription, chunk_size):
    """
    Splits the transcription into chunks of a specified size.
    """
    words = transcription.split()
    for i in range(0, len(words), chunk_size):
        yield " ".join(words[i:i + chunk_size])

def save_results(summaries, todos, duration, timestamp):
    """
    Save the summaries and to-do list to a text file with a timestamp.
    """
    # Ensure the directory exists
    folder_name = "meeting_insights"
    os.makedirs(folder_name, exist_ok=True)

    # Prepare the filename using the timestamp
    summary_filename = os.path.join(folder_name, f"summarized_text_{timestamp}.txt")

    with open(summary_filename, "w", encoding="utf-8") as file:
        if not summaries:
            file.write("### No Audio Detected ###\n")
            file.write("No audio was detected during the session. Hence, there are no transcriptions, summaries, or to-do lists available.\n")
        else:
            file.write("### Summary:\n")
            file.write("\n".join(summaries) + "\n")
            file.write("\n### To-Do List ###\n")
            file.write("\n".join(todos) + "\n")
        file.write("\n### Session Details ###\n")
        file.write(f"Minutes of Meeting: {duration}\n")