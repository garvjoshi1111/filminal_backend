from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from models import ClassifyRequest, ClassifyResponse
from core.classification.router import classify

load_dotenv()

app = FastAPI(title="Filminal")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["POST"],
    allow_headers=["Content-Type"],
)


@app.post("/classify", response_model=ClassifyResponse)
def classify_production(req: ClassifyRequest):
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="text cannot be empty")
    return classify(req.text)
