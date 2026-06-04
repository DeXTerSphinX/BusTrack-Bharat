from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from .. import models, schemas
from ..auth import get_current_user
from ..database import get_db
from ..simulation import calculate_eta


router = APIRouter(prefix="/buses", tags=["buses"])


class BusCreate(BaseModel):
    route_id: int
    current_lat: float
    current_lng: float
    current_segment_start: int
    current_segment_end: int
    speed_kmh: float


class BusDelay(BaseModel):
    delay_minutes: int


def _bus_live_out(bus: models.Bus, db: Session) -> schemas.BusLive:
    stops = (
        db.query(models.Stop)
        .filter(models.Stop.route_id == bus.route_id)
        .order_by(models.Stop.sequence)
        .all()
    )
    return schemas.BusLive(
        bus_id=bus.id,
        current_lat=bus.current_lat,
        current_lng=bus.current_lng,
        current_segment_start=bus.current_segment_start,
        current_segment_end=bus.current_segment_end,
        speed_kmh=bus.speed_kmh,
        delay_offset=bus.delay_offset,
        eta_to_stops=calculate_eta(bus, stops),
    )


@router.get("/", response_model=list[schemas.BusLive])
def list_buses(route_id: int | None = None, db: Session = Depends(get_db)):
    query = db.query(models.Bus).order_by(models.Bus.id)
    if route_id is not None:
        query = query.filter(models.Bus.route_id == route_id)
    return [_bus_live_out(bus, db) for bus in query.all()]


@router.get("/{route_id}/live", response_model=schemas.BusLive)
def get_route_live_bus(
    route_id: int,
    db: Session = Depends(get_db),
    _current_user: models.User = Depends(get_current_user),
):
    bus = db.query(models.Bus).filter(models.Bus.route_id == route_id).first()
    if bus is None:
        raise HTTPException(status_code=404, detail="Live bus not found for route")

    return _bus_live_out(bus, db)


@router.post("/", response_model=schemas.BusLive, status_code=status.HTTP_201_CREATED)
def create_bus(
    bus_in: BusCreate,
    db: Session = Depends(get_db),
    _current_user: models.User = Depends(get_current_user),
):
    route = db.query(models.Route).filter(models.Route.id == bus_in.route_id).first()
    if route is None:
        raise HTTPException(status_code=404, detail="Route not found")

    bus = models.Bus(**bus_in.model_dump(), last_updated=datetime.now(timezone.utc))
    db.add(bus)
    db.commit()
    db.refresh(bus)
    return _bus_live_out(bus, db)


@router.post("/{route_id}/delay", response_model=schemas.BusLive)
def add_route_delay(
    route_id: int,
    delay_in: BusDelay,
    db: Session = Depends(get_db),
    _current_user: models.User = Depends(get_current_user),
):
    bus = db.query(models.Bus).filter(models.Bus.route_id == route_id).first()
    if bus is None:
        raise HTTPException(status_code=404, detail="Live bus not found for route")

    bus.delay_offset += delay_in.delay_minutes
    bus.last_updated = datetime.now(timezone.utc)
    db.commit()
    db.refresh(bus)
    return _bus_live_out(bus, db)


@router.get("/{bus_id}", response_model=schemas.BusLive)
def get_bus(bus_id: int, db: Session = Depends(get_db)):
    bus = db.query(models.Bus).filter(models.Bus.id == bus_id).first()
    if bus is None:
        raise HTTPException(status_code=404, detail="Bus not found")
    return _bus_live_out(bus, db)
