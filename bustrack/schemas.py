from pydantic import BaseModel


class UserCreate(BaseModel):
    name: str
    phone: str
    password: str


class UserLogin(BaseModel):
    phone: str
    password: str


class UserOut(BaseModel):
    id: int
    name: str
    phone: str

    class Config:
        from_attributes = True


class RouteOut(BaseModel):
    id: int
    name: str
    start_point: str
    end_point: str

    class Config:
        from_attributes = True


class StopOut(BaseModel):
    id: int
    name: str
    sequence: int
    latitude: float
    longitude: float

    class Config:
        from_attributes = True


class EtaToStop(BaseModel):
    stop_id: int
    stop_name: str
    eta_minutes: float


class BusLive(BaseModel):
    bus_id: int
    current_lat: float
    current_lng: float
    current_segment_start: int
    current_segment_end: int
    speed_kmh: float
    delay_offset: float
    eta_to_stops: list[EtaToStop]


class Token(BaseModel):
    access_token: str
    token_type: str
