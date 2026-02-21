# PCIE - Personalized Cognitive Impact Engine

PCIE is a 24-hour hackathon project designed to evaluate psychological manipulation, predict demographic vulnerability, and estimate societal destabilization risk caused by AI-generated or emotionally weaponized content.

## Features
- **Authenticity Analysis**: Heuristic-based Deepfake/AI content detection.
- **Emotional Activation**: Uses HuggingFace Transformers to detect Fear, Anger, and Urgency.
- **Narrative Framing**: Zero-shot classification into 6 manipulation categories.
- **Demographic Sensitivity**: Rule-based vulnerability mapping across age groups.
- **Multi-Tab Dashboard**: Personalized risk assessments (CTS, IIS, SDS).

## Project Structure
- `backend/`: FastAPI server for modular analysis.
- `frontend/`: Streamlit UI for interaction and visualization.
- `requirements.txt`: Project dependencies.

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Backend
Navigate to the root directory and run:
```bash
python -m backend.main
```
The API will be available at `http://localhost:8000`.

### 3. Run Frontend
In a new terminal, run:
```bash
streamlit run frontend/app.py
```
The dashboard will open in your browser.

## Logic & Modules
1. **CTS (Cognitive Threat Score)**: Aggregate score of authenticity risk, emotional intensity, and narrative severity.
2. **IIS (Individual Impact Score)**: Personalized risk based on the user's specific age group.
3. **SDS (Societal Destabilization Score)**: Estimate of how content might polarize or go viral based on emotional triggers.

## Technology Stack
- **Backend**: FastAPI
- **Frontend**: Streamlit
- **NLP**: Transformers (DistilBERT for emotion, BART for zero-shot classification)
- **Visualization**: Plotly
