from fastapi import FastAPI, UploadFile, File, Request
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import whisper
import tempfile
import os
import re

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (safe for local testing, restrict in prod)
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load Whisper model globally so it doesn't reload every request
model = whisper.load_model("base")

class InterviewAgent:
    def __init__(self):
        self.questions = [
            "Tell me about yourself.",
            "What are your strengths?",
            "What are your weaknesses?",
            "Why do you want to work with us?",
            "Where do you see yourself in five years?",
            "Describe a challenging situation and how you handled it.",
            "How do you handle working under pressure?",
            "What motivates you in your work?",
            "How do you prioritize your tasks?",
            "Do you prefer working independently or in a team?",
        ]
        self.question_keywords = {
            "Tell me about yourself.": ["motivated", "experience", "skills", "passionate", "learning", "dedicated"],
            "What are your strengths?": ["hardworking", "teamwork", "communication", "problem-solving", "adaptable", "dedicated"],
            "What are your weaknesses?": ["perfectionist", "impatient", "public speaking", "detail-oriented"],
            "Why do you want to work with us?": ["growth", "culture", "opportunity", "values", "learning", "challenge"],
            "Where do you see yourself in five years?": ["growth", "leader", "expertise", "contribute", "skills", "manager"],
            "Describe a challenging situation and how you handled it.": ["challenge", "problem", "solution", "adapt", "learn", "resilience"],
            "How do you handle working under pressure?": ["calm", "organized", "focus", "prioritize", "deadline", "efficient"],
            "What motivates you in your work?": ["passion", "goals", "achievement", "learning", "growth", "impact"],
            "How do you prioritize your tasks?": ["planning", "importance", "deadline", "organize", "focus", "time-management"],
            "Do you prefer working independently or in a team?": ["collaborate", "independent", "communication", "support", "responsibility", "flexible"],
        }
        self.current_question_index = 0

    def evaluate_answer(self, answer, question):
        if not answer:
            return "Let's try the next question."

        answer_clean = re.sub(r'[^\w\s]', '', answer.lower())
        words = answer_clean.split()
        word_count = len(words)
        keywords = self.question_keywords.get(question, [])
        matched_keywords = [kw for kw in keywords if kw in words]
        unique_words = len(set(words))
        vocab_richness = unique_words / word_count if word_count > 0 else 0

        feedback = []
        if word_count <= 5:
            feedback.append("Try to give a longer answer to improve your vocabulary.")
        if len(matched_keywords) == 0:
            feedback.append("Try to include relevant keywords to strengthen your answer.")
        else:
            feedback.append(f"Good! You used {len(matched_keywords)} relevant keywords.")
        if vocab_richness > 0.6:
            feedback.append("Your vocabulary diversity is good.")
        else:
            feedback.append("Try to use a wider range of words.")

        return " ".join(feedback)

    def get_current_question(self):
        if self.current_question_index < len(self.questions):
            return self.questions[self.current_question_index]
        return None

    def next_question(self):
        self.current_question_index += 1
        if self.current_question_index < len(self.questions):
            return self.questions[self.current_question_index]
        return None

# Global agent instance
agent = InterviewAgent()

@app.post("/reset")
def reset_interview():
    global agent
    agent = InterviewAgent()
    return {"message": "Interview reset successfully."}

@app.get("/question")
def get_question():
    q = agent.get_current_question()
    if q:
        return {"question": q}
    else:
        return {"question": None, "message": "Interview completed."}

@app.post("/answer")
async def submit_answer(request: Request):
    data = await request.json()
    text = data.get("text", "")
    question = agent.get_current_question()
    if not question:
        return {"feedback": "Interview already completed.", "next_question": None}
    feedback = agent.evaluate_answer(text, question)
    next_q = agent.next_question()
    return {"feedback": feedback, "next_question": next_q}

@app.post("/upload-audio/")
async def upload_audio(file: UploadFile = File(...)):
    try:
        # Save uploaded file to temp
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name

        # Transcribe with Whisper
        result = model.transcribe(tmp_path)

        # Delete temp file
        os.remove(tmp_path)

        return {"text": result["text"]}

    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    uvicorn.run("backend:app", host="0.0.0.0", port=8080, reload=True)
