from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from .database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    phone = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class Route(Base):
    __tablename__ = "routes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    start_point = Column(String, nullable=False)
    end_point = Column(String, nullable=False)

    stops = relationship(
        "Stop",
        back_populates="route",
        cascade="all, delete-orphan",
        order_by="Stop.sequence",
    )
    buses = relationship("Bus", back_populates="route", cascade="all, delete-orphan")


class Stop(Base):
    __tablename__ = "stops"

    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("routes.id"), nullable=False, index=True)
    name = Column(String, nullable=False)
    sequence = Column(Integer, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    route = relationship("Route", back_populates="stops")


class Bus(Base):
    __tablename__ = "buses"

    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("routes.id"), nullable=False, index=True)
    current_lat = Column(Float, nullable=False)
    current_lng = Column(Float, nullable=False)
    current_segment_start = Column(Integer, nullable=False)
    current_segment_end = Column(Integer, nullable=False)
    speed_kmh = Column(Float, nullable=False)
    delay_offset = Column(Float, nullable=False, default=0.0)
    last_updated = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    route = relationship("Route", back_populates="buses")
