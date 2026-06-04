from . import models


ROUTES = [
    {
        "name": "Indore to Dewas",
        "start_point": "Indore",
        "end_point": "Dewas",
        "stops": [
            ("Indore Bus Stand", 22.7196, 75.8577),
            ("Scheme 54", 22.7100, 75.8750),
            ("Rajendra Nagar", 22.7000, 75.8900),
            ("Sanwer Road", 22.6900, 75.9100),
            ("Hatod", 22.6700, 75.9300),
            ("Kannod Road", 22.6500, 75.9500),
            ("Dewas Naka", 22.6300, 75.9700),
            ("Dewas Bus Stand", 22.9676, 76.0534),
        ],
    },
    {
        "name": "Bhopal to Sehore",
        "start_point": "Bhopal",
        "end_point": "Sehore",
        "stops": [
            ("Bhopal ISBT", 23.2599, 77.4126),
            ("Bairagarh", 23.2800, 77.3500),
            ("Mandideep", 23.1000, 77.3000),
            ("Obaidullaganj", 23.0500, 77.2500),
            ("Budhni", 22.9800, 77.1800),
            ("Sehore Bus Stand", 23.2006, 77.0850),
        ],
    },
    {
        "name": "Ujjain to Nagda",
        "start_point": "Ujjain",
        "end_point": "Nagda",
        "stops": [
            ("Ujjain Bus Stand", 23.1765, 75.7885),
            ("Chimanganj", 23.1900, 75.8200),
            ("Tarana", 23.3100, 75.9700),
            ("Khachrod", 23.4200, 75.9900),
            ("Nagda Bus Stand", 23.4500, 75.4100),
        ],
    },
]


def seed_database(db) -> None:
    if db.query(models.Route).first() is not None:
        return

    for route_data in ROUTES:
        route = models.Route(
            name=route_data["name"],
            start_point=route_data["start_point"],
            end_point=route_data["end_point"],
        )
        db.add(route)
        db.flush()

        for index, (name, latitude, longitude) in enumerate(route_data["stops"], start=1):
            db.add(
                models.Stop(
                    route_id=route.id,
                    name=name,
                    sequence=index,
                    latitude=latitude,
                    longitude=longitude,
                )
            )

        _, first_stop_lat, first_stop_lng = route_data["stops"][0]
        db.add(
            models.Bus(
                route_id=route.id,
                current_lat=first_stop_lat,
                current_lng=first_stop_lng,
                current_segment_start=0,
                current_segment_end=1,
                speed_kmh=40.0,
            )
        )

    db.commit()


def seed_if_empty() -> None:
    from .database import SessionLocal

    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
