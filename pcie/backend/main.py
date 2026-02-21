from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from backend.models import AnalysisRequest, AnalysisResponse
from backend.processor import PCIEProcessor
import os
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="PCIE Backend")
processor = PCIEProcessor()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_class=HTMLResponse)
async def root():
    return """
    <html>
        <head><title>PCIE Backend</title></head>
        <body style="font-family: sans-serif; text-align: center; padding-top: 50px;">
            <h1 style="color: #2ecc71;">✅ PCIE Backend is Running</h1>
            <p>The API is active and ready for requests.</p>
            <p><a href="/docs">View API Documentation (Swagger)</a></p>
            <hr style="width: 50%; margin: 20px auto;">
            <p style="color: #7f8c8d;">Frontend: <a href="http://localhost:8501">http://localhost:8501</a></p>
        </body>
    </html>
    """

@app.get("/health")
async def health():
    return {"status": "active", "service": "PCIE Backend"}

@app.post("/analyze", response_model=AnalysisResponse)
def analyze(
    text: str = Form(None),
    user_age_group: str = Form(...),
    file: UploadFile = File(None)
):
    content = text
    if file:
        # For simplicity in hackathon: read file contents as text if it's text
        # In real scenario, would use OCR or deepfake detection models on media
        content = file.file.read().decode("utf-8", errors="ignore")
    
    if not content:
        raise HTTPException(status_code=400, detail="Text or file content required")
    
    result = processor.analyze_text(content, user_age_group)
    return result

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
