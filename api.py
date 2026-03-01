import os
import json
import tempfile
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import pypdf
from google import genai
from markitdown import MarkItDown

app = FastAPI()

# Allow CORS so the frontend can communicate with the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Gemini Client
api_key = "AIzaSyBlpPHVPt9yyE2rh1EYUWTFymosKQdqbVw"
client = genai.Client(api_key=api_key)
md = MarkItDown()

@app.get("/")
def serve_frontend():
    frontend_path = os.path.join(os.path.dirname(__file__), "frontend-standalone", "index.html")
    if os.path.exists(frontend_path):
        return FileResponse(frontend_path)
    return {"message": "Frontend not found at " + frontend_path}

def extract_text_from_pdf_fallback(file_path):
    """Fallback PDF text extraction using pypdf."""
    text = ""
    try:
        with open(file_path, "rb") as f:
            reader = pypdf.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"Fallback PDF extraction failed: {e}")
    return text

@app.post("/api/generate")
async def generate_quiz(file: UploadFile = File(...)):
    # Save uploaded file to temp file
    suffix = f".{file.filename.split('.')[-1]}" if "." in file.filename else ".pdf"
    
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
        content = await file.read()
        tmp_file.write(content)
        tmp_file_path = tmp_file.name

    notes = ""
    try:
        # Extract Text
        try:
            result = md.convert(tmp_file_path)
            notes = result.text_content
        except Exception as e:
            if "MissingDependencyException" in str(e) and suffix.lower() == ".pdf":
                notes = extract_text_from_pdf_fallback(tmp_file_path)
            else:
                notes = extract_text_from_pdf_fallback(tmp_file_path) # Safe fallback

        if not notes.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from file.")

        # Read Prompt
        prompt_path = "prompt.txt"
        prompt = "Based on the following class notes, please generate a quiz consisting of exactly 20 Multiple Choice Questions (MCQs) that cover the core concepts.\n\nOutput the result strictly as a valid JSON array of objects. Do not include any other markdown, headers, or text outside the JSON array.\nEach object in the array must have the following keys:\n- \"question\": The question text.\n- \"options\": A list of exactly 4 possible answer strings.\n- \"answer\": The exact string of the correct option from the \"options\" list."
        if os.path.exists(prompt_path):
            with open(prompt_path, "r", encoding="utf-8") as f:
                prompt = f.read()

        full_input = prompt + "\n\nClass Notes:\n" + notes

        # Call Gemini
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=full_input,
            )
            if not response or not hasattr(response, "text") or not response.text:
                raise ValueError("Empty response")
                
            response_text = response.text.strip()
            if response_text.startswith("```json"):
                response_text = response_text.replace("```json", "").replace("```", "").strip()
            elif response_text.startswith("```"):
                response_text = response_text.replace("```", "").strip()
                
            return json.loads(response_text)
            
        except Exception as e:
            print(f"Gemini API failed with error: {e}. Using fallback mock data.")
            if os.path.exists("fallback_quiz.json"):
                with open("fallback_quiz.json", "r", encoding="utf-8") as f:
                    return json.load(f)
            
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                raise HTTPException(status_code=429, detail="Gemini API rate limit exceeded. Please wait a moment and try again.")
            raise HTTPException(status_code=500, detail=f"AI generation failed: {str(e)}")

    finally:
        if os.path.exists(tmp_file_path):
            os.remove(tmp_file_path)
