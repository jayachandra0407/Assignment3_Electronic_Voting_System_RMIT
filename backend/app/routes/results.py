from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

# CHANGE FROM ABSOLUTE TO RELATIVE
from database import get_db
import models
from admin import are_results_announced

router = APIRouter()

@router.get("/results")
def get_results(db: Session = Depends(get_db)):
    """
    Returns election results if announced, otherwise returns empty with announced=false
    """
    announced = are_results_announced(db)
    
    if not announced:
        return {
            "announced": False,
            "message": "Results have not been announced yet. Please check back later.",
            "results": []
        }
    
    # Get results with candidate details
    results = db.query(models.Result).all()
    output = []
    total_votes = 0
    
    for r in results:
        candidate = db.query(models.Candidate).filter(models.Candidate.id == r.candidate_id).first()
        if candidate:
            output.append({
                "candidate_id": candidate.id,
                "name": candidate.name,
                "email": candidate.email,  # Include email for personalization
                "symbol": candidate.symbol,
                "vote_count": r.vote_count
            })
            total_votes += r.vote_count
    
    # Calculate percentages
    for item in output:
        if total_votes > 0:
            item["percentage"] = round((item["vote_count"] / total_votes) * 100, 2)
        else:
            item["percentage"] = 0
    
    # Sort by vote count descending
    output.sort(key=lambda x: x["vote_count"], reverse=True)
    
    return {
        "announced": True,
        "total_votes": total_votes,
        "results": output
    }