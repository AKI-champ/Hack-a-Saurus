import whisper
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import tempfile
import os
from collections import Counter

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

model = whisper.load_model("base")

FIXED_PARAGRAPH = (
    "The curious fox jumped over a yawning hound, startling the quiet sheep that grazed near shimmering ponds. "
    "Bright clouds drift lazily above while children shout, laugh, and chase vivid kites twisting fiercely in the warm breeze. "
    "Jill's voice rose sharply, calling Peter to hurry before the golden sun dipped below the jagged hills. "
    "Strange echoes bounced from ancient stone walls, carrying whispers of long-told tales. "
    "Under a tall oak, an old man brewed tea, humming soft tunes. "
    "Every sound and sight blended, painting a moment both familiar and magical, where time seemed to pause, inviting dreams to wander freely forever."
)

@app.post("/evaluate")
async def evaluate(audio: UploadFile = File(...)):
    paragraph = FIXED_PARAGRAPH
    original_words = paragraph.lower().split()

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            tmp.write(await audio.read())
            tmp_path = tmp.name
    except Exception as e:
        return {"error": f"Failed to save audio file: {e}"}

    try:
        result = model.transcribe(tmp_path, language="en")
        spoken_text = result.get("text", "").strip()
    except Exception as e:
        return {"error": f"Transcription failed: {e}"}
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

    if not spoken_text:
        return {"error": "No clear speech detected.", "raw_result": result}

    spoken_words = spoken_text.lower().split()

    # Improved matching
    original_counts = Counter(original_words)
    spoken_counts = Counter(spoken_words)
    matched_words = sum(min(original_counts[w], spoken_counts[w]) for w in original_counts)

    total_words = len(original_words)
    wrong_words = total_words - matched_words
    score = matched_words

    # Improved WPM calculation
    total_duration = result.get("duration", 0)
    wpm = (len(spoken_words) / total_duration) * 60 if total_duration > 0 else 0

    # Fluency feedback
    if wpm == 0:
        fluency_feedback = "Could not estimate speaking speed."
    elif wpm < 100:
        fluency_feedback = "Try to speak a bit faster to sound more natural."
    elif wpm > 160:
        fluency_feedback = "Try to slow down a little to improve clarity."
    else:
        fluency_feedback = "Your speaking speed is good. Keep it steady."

    return {
        "paragraph": paragraph,
        "spoken_text": spoken_text,
        "score": score,
        "matched_words": matched_words,
        "wrong_words": wrong_words,
        "total_words": total_words,
        "words_per_minute": round(wpm, 2),
        "fluency_feedback": fluency_feedback,
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
