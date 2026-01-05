from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

# Services
from app.services.rag_service import rag_service
from app.graph.workflow import generation_app, LearningState, evaluate_answer
from app.models.flashcard import Flashcard, Feedback, UserAnswer

app = FastAPI(title="LingualMind API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Schemas for Requests ---
class IngestRequest(BaseModel):
    text: str
    metadata: Optional[dict] = {}

class GenerateRequest(BaseModel):
    target_word: str

# --- Endpoints ---

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/ingest")
async def ingest_document(req: IngestRequest):
    """Ingest text into the RAG knowledge base."""
    try:
        count = await rag_service.ingest_text(req.text, req.metadata)
        return {"status": "success", "chunks_added": count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/card/generate", response_model=Flashcard)
async def generate_flashcard(req: GenerateRequest):
    """Generate a flashcard for a specific word using RAG."""
    # Initialize state
    initial_state = LearningState(
        target_word=req.target_word,
        context_docs=[],
        flashcard=None, 
        user_input=None,
        feedback=None
    )
    
    # Run Graph
    result = await generation_app.ainvoke(initial_state)
    
    if not result.get("flashcard"):
        raise HTTPException(status_code=500, detail="Failed to generate flashcard")
        
    return result["flashcard"]

@app.post("/card/evaluate", response_model=Feedback)
async def evaluate_flashcard_answer(answer: UserAnswer, card: Flashcard):
    """Evaluate a user's answer."""
    # Evaluation is a stateless check in this simple version
    # Re-construct state just for the eval node/function
    state = LearningState(
        target_word="", # Not needed for eval
        context_docs=[],
        flashcard=card,
        user_input=answer.user_input,
        feedback=None
    )
    
    result = await evaluate_answer(state)
    return result["feedback"]

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
