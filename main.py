from fastapi import FastAPI, Header, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from collections import defaultdict

app = FastAPI()

# --- Configuration Constants ---
ASSIGNED_API_KEY = "ak_ft4llx46sq0p9h52u61lp0tr"
USER_EMAIL = "21f1004372@ds.study.iitm.ac.in"

# Enable wide-open CORS so the grader browser interface can read the endpoint directly
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Schemas ---
class Event(BaseModel):
    user: str
    amount: float
    ts: int

class AnalyticsRequest(BaseModel):
    events: List[Event]

@app.post("/analytics")
async def process_analytics(
    payload: AnalyticsRequest, 
    x_api_key: Optional[str] = Header(None, alias="X-API-Key")
):
    # Enforce API Key verification rule
    if x_api_key != ASSIGNED_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or incorrect API key."
        )

    events = payload.events
    total_events = len(events)
    
    unique_users_set = set()
    user_revenue_map = defaultdict(float)
    total_revenue = 0.0

    # Aggregate based on the strict rules provided
    for event in events:
        user_name = event.user.strip()
        unique_users_set.add(user_name)
        
        # Only process revenue-impacting events where amount > 0
        if event.amount > 0:
            total_revenue += event.amount
            user_revenue_map[user_name] += event.amount

    # Determine the top user by revenue (guaranteed no ties by the grader)
    top_user = ""
    if user_revenue_map:
        top_user = max(user_revenue_map, key=user_revenue_map.get)
    else:
        # Fallback if no user has positive revenue amounts in the batch
        if events:
            top_user = events[0].user

    return {
        "email": USER_EMAIL,
        "total_events": total_events,
        "unique_users": len(unique_users_set),
        "revenue": round(total_revenue, 4),
        "top_user": top_user
    }
