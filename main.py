from fastapi import FastAPI, File, UploadFile
from openai import OpenAI
import tempfile
import os
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

# set OPEN_AI_KEY from to env variable
app = FastAPI()
client = OpenAI(api_key=os.getenv("OPEN_AI_KEY"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Allow frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/process-audio")
async def process_audio(audio: UploadFile = File(...)):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
        temp_audio.write(await audio.read())
        temp_audio_path = temp_audio.name
    
    with open(temp_audio_path, "rb") as audio_file:
        transcript = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file
        )
    
    response_text = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": transcript.text}]
    ).choices[0].message.content
    
    tts_response = client.audio.speech.create(
        model="tts-1",
        voice="alloy",
        input=response_text
    )
    
    output_audio_path = temp_audio_path.replace(".wav", ".mp3")
    with open(output_audio_path, "wb") as output_audio:
        output_audio.write(tts_response.content)
    
    return FileResponse(output_audio_path, media_type="audio/mp3")
