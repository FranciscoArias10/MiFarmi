import os
import json
from typing import List
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import pdfplumber
from groq import Groq

load_dotenv(override=True)

app = FastAPI(title="Agente IA Reclutador")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

@app.post("/api/analyze")
async def analyze_cvs(
    job_description: str = Form(...),
    files: List[UploadFile] = File(...)
):
    if not files or len(files) < 2:
        raise HTTPException(status_code=400, detail="Please upload at least 2 CVs.")
    if len(files) > 10:
        raise HTTPException(status_code=400, detail="Maximum 10 CVs allowed.")

    cv_texts = []
    for file in files:
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail=f"File {file.filename} is not a PDF.")
        
        try:
            with pdfplumber.open(file.file) as pdf:
                text = ""
                for page in pdf.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted + "\n"
                cv_texts.append({"filename": file.filename, "text": text})
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error reading {file.filename}: {str(e)}")

    # Prepare prompt
    prompt = f"""
You are an expert technical recruiter and HR assistant. 
I will provide you with a Job Description and a list of Candidate CVs.
Your task is to analyze and compare all the candidates against the job description, 
and return a prioritized ranking in JSON format.

Job Description:
{job_description}

Candidate CVs:
"""
    for i, cv in enumerate(cv_texts):
        prompt += f"\n--- Candidate {i+1}: {cv['filename']} ---\n{cv['text'][:3000]}\n" # limit text to avoid huge context

    prompt += """
Based on the provided job description and CVs, please evaluate each candidate.
Return a JSON object with a single key "ranking" containing a list of candidate objects, ordered from best match to worst match.
Each candidate object MUST have:
- "filename": The exact filename of the candidate.
- "score": A score from 0 to 100 representing how well they match the job description.
- "justification": A 2-3 sentence explanation of why they received this score, highlighting their strengths and weaknesses relative to the job.
- "questions": A list of 3 specific, personalized interview questions based on their CV and the job requirements.

Ensure the output is ONLY valid JSON. Example format:
{
  "ranking": [
    {
      "filename": "cv1.pdf",
      "score": 85,
      "justification": "Strong background in React, but lacks Python experience.",
      "questions": ["How do you handle state in React?", "Have you ever worked with backend APIs?", "Describe a challenging project."]
    }
  ]
}
"""

    try:
        response = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful recruitment AI that always outputs strictly valid JSON."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.2,
            response_format={"type": "json_object"}
        )

        content = response.choices[0].message.content
        result = json.loads(content)
        return result
    except Exception as e:
        print(f"Error calling Groq API: {e}")
        raise HTTPException(status_code=500, detail="Failed to analyze CVs with AI.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
