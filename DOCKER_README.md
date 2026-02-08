# AirAware - Docker & Frontend

## Updated Project Structure

```
AirAware/
├── main.py                     # FastAPI backend
├── Dockerfile                  # Backend Docker config
├── docker-compose.yml          # Full stack orchestration
├── .dockerignore               # Docker build exclusions
├── requirements.txt            # Python dependencies
├── .env / .env.example         # Environment config
├── README.md                   # Documentation
│
├── models/                     # Pydantic models
├── services/                   # Business logic
├── routers/                    # API endpoints
├── utils/                      # Utilities
│
└── frontend/                   # Frontend application
    ├── Dockerfile              # Frontend Docker config
    ├── nginx.conf              # Nginx configuration
    ├── index.html              # Main HTML
    ├── css/
    │   └── style.css           # Styles
    └── js/
        └── app.js              # JavaScript
```

## Quick Start with Docker

```bash
# Build and start all services
docker-compose up --build

# Access the application:
# - Frontend: http://localhost:3000
# - Backend API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
```

## Running Without Docker

### Backend
```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend (separate terminal)
```bash
cd frontend
# Open index.html in browser, or use live server
python -m http.server 3000
```

## Frontend Features

- ✅ Modern glassmorphism design
- ✅ Dark theme with gradient backgrounds
- ✅ Tab navigation (My Location / Search City)
- ✅ AQI color-coded display
- ✅ Health impact messages
- ✅ Quick city search buttons
- ✅ Responsive design for all devices
- ✅ Loading states and toast notifications
