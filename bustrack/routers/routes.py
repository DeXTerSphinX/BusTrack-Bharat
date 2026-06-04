from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from .. import models, schemas
from ..auth import get_current_user
from ..database import get_db


router = APIRouter(prefix="/routes", tags=["routes"])


class RouteCreate(BaseModel):
    name: str
    start_point: str
    end_point: str


@router.get("", response_model=list[schemas.RouteOut])
def list_routes(
    db: Session = Depends(get_db),
    _current_user: models.User = Depends(get_current_user),
):
    return db.query(models.Route).order_by(models.Route.id).all()


@router.post("/", response_model=schemas.RouteOut, status_code=status.HTTP_201_CREATED)
def create_route(
    route_in: RouteCreate,
    db: Session = Depends(get_db),
    _current_user: models.User = Depends(get_current_user),
):
    route = models.Route(**route_in.model_dump())
    db.add(route)
    db.commit()
    db.refresh(route)
    return route


@router.get("/{route_id}", response_model=schemas.RouteOut)
def get_route(route_id: int, db: Session = Depends(get_db)):
    route = db.query(models.Route).filter(models.Route.id == route_id).first()
    if route is None:
        raise HTTPException(status_code=404, detail="Route not found")
    return route


@router.get("/{route_id}/stops", response_model=list[schemas.StopOut])
def list_route_stops(
    route_id: int,
    db: Session = Depends(get_db),
    _current_user: models.User = Depends(get_current_user),
):
    route = db.query(models.Route).filter(models.Route.id == route_id).first()
    if route is None:
        raise HTTPException(status_code=404, detail="Route not found")

    return (
        db.query(models.Stop)
        .filter(models.Stop.route_id == route_id)
        .order_by(models.Stop.sequence)
        .all()
    )
