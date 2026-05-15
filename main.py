import os

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional

from agents.input_parser import parse_event_description
from agents.orchestrator import FestivaOrchestrator
from models.vendor_recommender import VendorRecommendationRequest, vendor_recommender

app = FastAPI(title="Festiva Planner AI API", version="1.0.0")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")

if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

class EventRequest(BaseModel):
    event_type: Optional[str] = None
    budget: Optional[float] = None
    city: Optional[str] = None
    preferences: Optional[str] = None
    description: Optional[str] = None

class TextPlanRequest(BaseModel):
    description: str
    preferences: Optional[str] = None

class KnowledgeRequest(BaseModel):
    query: str

class EventResponse(BaseModel):
    plan_summary: str
    timeline: list[str]
    checklist: list[str]
    budget_breakdown: dict[str, float]
    vendor_categories: list[str]
    vendor_recommendations: dict[str, list[dict]]
    knowledge_context: str
    next_steps: list[str]

@app.get("/")
def read_root():
    return {
        "message": "Welcome to Festiva Planner AI",
        "endpoints": ["/plan", "/plan/from-text", "/budget", "/vendors", "/knowledge"],
    }

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/app")
def planner_app():
    index_path = os.path.join(STATIC_DIR, "index.html")
    if not os.path.exists(index_path):
        raise HTTPException(status_code=404, detail="UI assets not found.")
    return FileResponse(index_path)

orchestrator = FestivaOrchestrator()

@app.post("/plan", response_model=EventResponse)
def generate_event_plan(request: EventRequest):
    event_type, city, budget, preferences = _normalize_event_request(request)
    plan_result = orchestrator.orchestrate(
        event_type=event_type,
        city=city,
        budget=budget,
        preferences=preferences,
    )
    
    return EventResponse(
        plan_summary=plan_result["plan_summary"],
        timeline=plan_result["timeline"],
        checklist=plan_result["checklist"],
        budget_breakdown=plan_result["budget_breakdown"],
        vendor_categories=plan_result["vendor_categories"],
        vendor_recommendations=plan_result["vendor_recommendations"],
        knowledge_context=plan_result["knowledge_context"],
        next_steps=plan_result["next_steps"],
    )

@app.post("/plan/from-text", response_model=EventResponse)
def generate_event_plan_from_text(request: TextPlanRequest):
    return generate_event_plan(
        EventRequest(description=request.description, preferences=request.preferences or request.description)
    )

@app.post("/budget")
def optimize_budget(request: EventRequest):
    event_type, city, budget, preferences = _normalize_event_request(request)
    allocation = orchestrator.budget_agent.optimize(event_type, city, budget, preferences)
    return allocation.model_dump()

@app.post("/vendors")
def recommend_vendors(request: VendorRecommendationRequest):
    recommendations = vendor_recommender.recommend(request)
    return {
        category: [vendor.model_dump() for vendor in vendors]
        for category, vendors in recommendations.items()
    }

@app.post("/knowledge")
def query_knowledge(request: KnowledgeRequest):
    return {"answer": orchestrator.research_agent.answer(request.query)}

def _normalize_event_request(request: EventRequest) -> tuple[str, str, float, Optional[str]]:
    parsed = parse_event_description(request.description or request.preferences)
    event_type = request.event_type or parsed.get("event_type")
    city = request.city or parsed.get("city")
    budget = request.budget or parsed.get("budget")

    missing = []
    if not event_type:
        missing.append("event_type")
    if not city:
        missing.append("city")
    if not budget:
        missing.append("budget")
    if missing:
        raise HTTPException(
            status_code=422,
            detail=f"Missing required planning fields: {', '.join(missing)}. Provide them directly or in description.",
        )

    return event_type, city, float(budget), request.preferences

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
