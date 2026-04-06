from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/clients", tags=["Client CRM"])

@router.post("/", response_model=schemas.ClientResponse)
def create_client(client: schemas.ClientCreate, db: Session = Depends(get_db)):
    db_client = models.Client(**client.dict())
    db.add(db_client)
    db.commit()
    db.refresh(db_client)
    return db_client

@router.get("/", response_model=List[schemas.ClientResponse])
def read_clients(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    clients = db.query(models.Client).offset(skip).limit(limit).all()
    return clients

@router.get("/{client_id}", response_model=schemas.ClientResponse)
def read_client(client_id: int, db: Session = Depends(get_db)):
    db_client = db.query(models.Client).filter(models.Client.id == client_id).first()
    if db_client is None:
        raise HTTPException(status_code=404, detail="Client not found")
    return db_client

@router.patch("/{client_id}", response_model=schemas.ClientResponse)
def update_client(client_id: int, client_update: schemas.ClientUpdate, db: Session = Depends(get_db)):
    db_client = db.query(models.Client).filter(models.Client.id == client_id).first()
    if db_client is None:
        raise HTTPException(status_code=404, detail="Client not found")
    
    update_data = client_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_client, key, value)
    
    db.commit()
    db.refresh(db_client)
    return db_client

@router.delete("/{client_id}")
def delete_client(client_id: int, db: Session = Depends(get_db)):
    db_client = db.query(models.Client).filter(models.Client.id == client_id).first()
    if db_client is None:
        raise HTTPException(status_code=404, detail="Client not found")
    db.delete(db_client)
    db.commit()
    return {"message": "Client deleted successfully"}

@router.get("/{client_id}/education-goals", response_model=List[schemas.EducationGoalDB])
def get_education_goals(client_id: int, db: Session = Depends(get_db)):
    goals = db.query(models.ClientEducationGoal)\
        .filter(models.ClientEducationGoal.client_id == client_id)\
        .order_by(models.ClientEducationGoal.sort_order)\
        .all()
    return goals

@router.put("/{client_id}/education-goals")
def save_education_goals(client_id: int, data: schemas.EducationGoalList, db: Session = Depends(get_db)):
    # 刪除該客戶所有現有子女資料，重新寫入
    db.query(models.ClientEducationGoal)\
        .filter(models.ClientEducationGoal.client_id == client_id)\
        .delete()
    for i, goal in enumerate(data.goals):
        db_goal = models.ClientEducationGoal(
            client_id=client_id,
            child_name=goal.child_name,
            current_age=goal.current_age,
            start_college_age=goal.start_college_age,
            years_in_college=goal.years_in_college,
            annual_cost_today=goal.annual_cost_today,
            education_inflation=goal.education_inflation,
            investment_return_rate=goal.investment_return_rate,
            current_savings=goal.current_savings,
            sort_order=i,
        )
        db.add(db_goal)
    db.commit()
    return {"status": "ok", "saved": len(data.goals)}
