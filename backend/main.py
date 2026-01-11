from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import google.generativeai as genai
from dotenv import load_dotenv
from fastapi.staticfiles import StaticFiles
try:
    from .data_loader import load_data
except ImportError:
    from data_loader import load_data

# Load environment variables
load_dotenv()

# Initialize Gemini
# We check for the key. If not present, we'll try to use a placeholder or error out gracefully.
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    # Try to see if it's set in the environment of the shell even if not in .env
    api_key = os.environ.get("GEMINI_API_KEY")

if api_key:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-flash-latest')
else:
    print("WARNING: GEMINI_API_KEY not found. RAG features will fail.")

app = FastAPI()

# Allow CORS for local frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For local development, allow all
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="backend/static"), name="static")

# Load Knowledge Base on startup
KNOWLEDGE_BASE = load_data()
KB_TEXT = "\n---\n".join(KNOWLEDGE_BASE)

class QueryRequest(BaseModel):
    query: str

class RecommendationResponse(BaseModel):
    recommendation: str

@app.get("/")
def read_root():
    # Return the frontend HTML
    return FileResponse("frontend/index.html")

@app.post("/api/recommend", response_model=RecommendationResponse)
def get_recommendation(request: QueryRequest):
    if not api_key:
         raise HTTPException(status_code=500, detail="Gemini API Key is missing on the server.")
    
    # Construct the prompt
    prompt = (
        "You are an expert physical therapist assistant. "
        "You have access to a specific list of body parts, symptoms, and recommended exercises/treatments. "
        "Your task is to match the user's described worry to the most relevant entry in your knowledge base. "
        "If you find a match, output the response in the following specific format:\n"
        "1. Start with a polite empathy statement: 'お客様、ご心配のことと存じます。' (Customer, I understand your concern).\n"
        "2. State that you found a relevant item: '「{User's Worry}」というお悩みについて、当院では以下のメニューを推奨しております。'\n"
        "3. Bold the body part: '**部位：{Body Part}**'\n"
        "4. Display the recommendations in a Markdown table with ONE column: '推奨体操 (Recommended Exercise)'. DO NOT include 'Recommended Treatment'.\n"
        "5. After the table, include the image of the exercise using this format: '![Illustration](http://localhost:8000/static/images/{Image Filename})' where {Image Filename} is the filename provided in the knowledge base.\n"
        "Answer in Japanese."
        "Answer in Japanese."
        "\n\nKnowledge Base:\n"
        f"{KB_TEXT}\n\n"
        f"User's worry: {request.query}"
    )
    
    try:
        response = model.generate_content(prompt)
        content = response.text
        return RecommendationResponse(recommendation=content)
    except Exception as e:
        print(f"Error calling Gemini: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
