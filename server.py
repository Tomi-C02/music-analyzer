import io
import os
import librosa
import soundfile as sf
from fastapi import FastAPI, UploadFile, File
from google.cloud import speech

app = FastAPI()
# Your verified API Key
API_KEY = "AIzaSyBOP_NN3winfGRRgLCAqjJ5YM9z7kw4wnU"

@app.post('/speech_to_text/')
async def transcribe_audio(uploaded_file: UploadFile = File(...)):
    # STEP 1: Small voice file only
    content = await uploaded_file.read()
    try:
        # Load first 3 seconds at low sample rate to save RAM
        y, sr = librosa.load(io.BytesIO(content), sr=16000, duration=3.0)
        buffer = io.BytesIO()
        sf.write(buffer, y, sr, format='WAV')
        trimmed_audio = buffer.getvalue()

        client = speech.SpeechClient(client_options={"api_key": API_KEY})
        audio = speech.RecognitionAudio(content=trimmed_audio)
        config = speech.RecognitionConfig(
            encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
            sample_rate_hertz=16000,
            language_code="en-US",
            audio_channel_count=1,
            speech_contexts=[{"phrases": ["record", "save", "start"]}]
        )

        response = client.recognize(config=config, audio=audio)
        transcript = "".join([r.alternatives[0].transcript for r in response.results]) if response.results else ""
        
        print(f"DEBUG: Command Received -> '{transcript}'")
        return {"text": transcript.lower().strip()}
    except Exception as e:
        print(f"Speech Error: {e}")
        return {"text": ""}

@app.post('/process_music/')
async def process_music(uploaded_file: UploadFile = File(...)):
    # STEP 2: Handle music file separately
    content = await uploaded_file.read()
    try:
        y, sr = librosa.load(io.BytesIO(content), sr=160000)
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        bpm = float(tempo[0]) if hasattr(tempo, "__len__") else float(tempo)
        
        # --- Key Logic (Chroma Feature) ---
        # This calculates the audio frequenceys for each of the 12 notes
        chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
        chroma_mean = chroma.mean(axis=1)
        notes = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        # Find the note with the highest energy
        estimated_key = notes[chroma_mean.argmax()]
        return {
            "bpm": round(bpm, 2),
            "key": estimated_key,
            "status": "success"
        }
    except Exception as e:
        print(f"Music Error: {e}")
        return {"bpm": 0, "key": "Unknown", "status": "error"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
