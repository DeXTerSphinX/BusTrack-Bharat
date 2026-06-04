<div align="center">

# 🚌 BusTrack Bharat

<p><em>Real-time rural bus tracking for Madhya Pradesh, built fast for the road ahead.</em></p>

<p>
  <img alt="Built with FastAPI" src="https://img.shields.io/badge/Built%20with-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white">
  <img alt="SQLite" src="https://img.shields.io/badge/SQLite-07405E?style=for-the-badge&logo=sqlite&logoColor=white">
  <img alt="Vanilla JS" src="https://img.shields.io/badge/Vanilla%20JS-F7DF1E?style=for-the-badge&logo=javascript&logoColor=111111">
  <img alt="License MIT" src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge">
  <img alt="Built in 3 hours" src="https://img.shields.io/badge/Built%20in-3%20hours-FF6B35?style=for-the-badge">
</p>

<p>
  <a href="#setup"><img alt="Getting Started" src="https://img.shields.io/badge/Getting%20Started-Setup-4F46E5?style=for-the-badge"></a>
</p>

<!-- TODO: Swap this placeholder with a real demo screenshot or GIF. -->
<p>
  <img src="https://placehold.co/900x500?text=Demo+GIF+Coming+Soon" alt="Demo">
</p>

</div>

Real-time rural bus tracking for Madhya Pradesh. Built in 3 hours for a mini hackathon.

Live bus positions update every 5 seconds, operators can inject delays, and passengers get browser notifications when their bus is 2 minutes away — no app install required.

---

## ✨ Features

- **Live bus simulation** — APScheduler moves buses every 5s using the Haversine formula
- **Per-stop ETA countdown** — computed from current position, speed, and any active delay
- **Delay injection** — operators can add delays via API; a DELAYED badge updates instantly on the frontend
- **Browser notifications** — fires once per stop when ETA ≤ 2 minutes (Web Notifications API)
- **JWT auth** — register/login with bcrypt-hashed passwords, stateless tokens
- **3 seeded MP routes** — Indore–Dewas, Bhopal–Sehore, Ujjain–Nagda with real coordinates

---

## 🧰 Tech Stack

<p>
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white">
  <img alt="Python" src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white">
  <img alt="SQLite" src="https://img.shields.io/badge/SQLite-07405E?style=for-the-badge&logo=sqlite&logoColor=white">
  <img alt="JWT" src="https://img.shields.io/badge/JWT-000000?style=for-the-badge&logo=jsonwebtokens&logoColor=white">
</p>

---

## 🗂️ Project Structure

```
BusTrack Bharat/
├── bustrack/
│   ├── main.py          # FastAPI app, lifespan (init DB + start scheduler)
│   ├── auth.py          # JWT helpers, get_current_user dependency
│   ├── models.py        # SQLAlchemy models: User, Route, Stop, Bus
│   ├── schemas.py       # Pydantic response schemas
│   ├── database.py      # Engine + SessionLocal
│   ├── simulation.py    # Haversine movement engine + calculate_eta()
│   ├── seed.py          # Seeds 3 routes with stops and buses on first run
│   └── routers/
│       ├── auth.py      # POST /register, POST /login
│       ├── routes.py    # GET /routes, GET /routes/{id}/stops
│       └── buses.py     # GET /buses/live, POST /buses/{id}/delay
├── frontend/
│   ├── index.html       # Login / register page
│   ├── routes.html      # Route listing
│   ├── tracking.html    # Live tracking page (stop timeline, ETA, delay button)
│   └── config.js        # API base URL config
├── .env                 # SECRET_KEY, DATABASE_URL
├── bustrack.db          # SQLite DB (auto-created at root on first run)
└── requirements.txt
```

---

<a id="setup"></a>

## 🚀 Setup

### 1. Clone and install

```bash
git clone https://github.com/YOUR_USERNAME/bustrack-bharat.git
cd bustrack-bharat
pip install -r requirements.txt
```

### 2. Configure environment

Create a `.env` file in the project root:

```env
SECRET_KEY=your_secret_key_here
DATABASE_URL=sqlite:///./bustrack.db
```

### 3. Run the backend

```bash
python -m uvicorn bustrack.main:app
```

> **Windows note:** Do not use `--reload`. It breaks the APScheduler background thread on Windows.

The API will be available at `http://localhost:8000`. The database is auto-created and seeded with 3 routes on first run.

### 4. Run the frontend

Open a second terminal, navigate to the `frontend/` folder, and start a static server:

```bash
cd frontend
python -m http.server 3000
```

Then open `http://localhost:3000` in your browser.

---

## 📡 API Reference

### Auth

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/register` | None | Create account |
| POST | `/login` | None | Returns JWT token |

### Routes

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET | `/routes` | None | List all routes |
| GET | `/routes/{id}/stops` | None | Get stops for a route |

### Buses

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET | `/buses` | None | List all buses (optional `?route_id=`) |
| GET | `/buses/{route_id}/live` | JWT | Live bus data + ETA for route |
| POST | `/buses/{route_id}/delay` | JWT | Inject delay in minutes |

**Delay request body:**
```json
{ "delay_minutes": 10 }
```

**Live bus response includes:**
```json
{
  "bus_id": 1,
  "current_lat": 22.71,
  "current_lng": 75.86,
  "speed_kmh": 40.0,
  "delay_offset": 0,
  "eta_to_stops": [
    { "stop_id": 2, "stop_name": "Scheme 54", "eta_minutes": 3.5 },
    ...
  ]
}
```

Interactive docs at `http://localhost:8000/docs`.

---

## ⚙️ How the Simulation Works

1. `APScheduler` runs `update_bus_positions()` every 5 seconds in a background thread
2. Each bus moves toward its next stop by `speed_kmh × (5/3600)` km per tick
3. When a bus reaches its last stop, it loops back to the first stop
4. `calculate_eta()` computes cumulative distance from current position through all upcoming stops, converts to minutes at current speed, then adds `delay_offset`
5. The frontend polls `/buses/{route_id}/live` every 5 seconds and re-renders the stop timeline

---

## ⚠️ Known Limitations

- `delay_offset` is a flat value added to every upcoming stop's ETA (not per-segment)
- Bus speed is fixed at 40 km/h; no traffic or road-type variation
- No persistent delay reset — offset accumulates until the server restarts
- Notification fires when ETA ≤ 2 min; fast segments between close stops may skip the window

---

## 🛣️ Roadmap

- [ ] Real GPS data from MSRTC / state transport open data
- [ ] PWA + offline support for low-connectivity areas
- [ ] WhatsApp / SMS alerts via Twilio for feature phones
- [ ] Operator dashboard for route and delay management
- [ ] Per-segment delay (not flat offset)

---

## 📄 License

MIT
