# AirAware: Location-based AQI Service

A production-ready FastAPI backend that determines a client's geographic location from their IP address and retrieves real-time air quality information for that location.

## 🌟 Features

- **IP-based Geolocation**: Automatically detects client location from IP address
- **Real-time AQI Data**: Fetches current Air Quality Index using Open-Meteo API
- **City Lookup**: Bonus feature to get AQI by city name
- **Smart Caching**: 15-minute TTL cache to reduce API calls and improve performance
- **Structured Logging**: Comprehensive logging with loguru for debugging and monitoring
- **Error Handling**: Robust error handling with meaningful HTTP status codes
- **Private IP Detection**: Automatically handles private/local IPs by fetching public IP
- **Production-Ready**: Async operations, timeouts, and proper separation of concerns

## 📋 Table of Contents

- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [API Endpoints](#api-endpoints)
- [Design Choices](#design-choices)
- [Project Structure](#project-structure)
- [Testing](#testing)
- [Demo Video](#demo-video)

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup Instructions

1. **Clone or download the repository**

```bash
cd AirAware
```

2. **Create a virtual environment (recommended)**

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Configure environment variables (optional)**

Copy `.env.example` to `.env` and modify if needed:

```bash
copy .env.example .env  # Windows
cp .env.example .env    # Linux/Mac
```

Default configuration:
- `LOG_LEVEL=INFO`
- `CACHE_TTL_SECONDS=900` (15 minutes)
- `API_TIMEOUT_SECONDS=10`

## ⚙️ Configuration

The application can be configured using environment variables in the `.env` file:

| Variable | Description | Default |
|----------|-------------|---------|
| `LOG_LEVEL` | Logging level (DEBUG, INFO, WARNING, ERROR) | INFO |
| `CACHE_TTL_SECONDS` | Cache time-to-live in seconds | 900 (15 min) |
| `API_TIMEOUT_SECONDS` | Timeout for external API calls | 10 |

## 🏃 Running the Application

### Development Mode

```bash
uvicorn main:app --reload
```

The API will be available at: `http://localhost:8000`

### Production Mode

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Alternative: Run directly with Python

```bash
python main.py
```

## 🐳 Docker Deployment

### Quick Start with Docker Compose

Build and run the full stack (backend + frontend):

```bash
docker-compose up --build
```

Access the application:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### Docker Commands

```bash
# Start in background
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild specific service
docker-compose up -d --build backend
docker-compose up -d --build frontend
```

### Backend Only (Docker)

```bash
docker build -t airaware-backend .
docker run -p 8000:8000 airaware-backend
```

## 🎨 Frontend Application

A modern web interface is included in the `frontend/` directory.

### Features

- 🌙 **Dark Theme**: Modern glassmorphism design with gradient backgrounds
- 📍 **Location Detection**: Automatic IP-based location detection
- 🔍 **City Search**: Search AQI for any city worldwide
- 🎨 **Color-Coded AQI**: Visual indicators based on air quality
- 💬 **Health Messages**: Health impact information for each AQI level
- 📱 **Responsive**: Works on all devices
- ⚡ **Quick Search**: Pre-defined city buttons for fast access

### Running Frontend Separately

```bash
cd frontend

# Option 1: Python HTTP server
python -m http.server 3000

# Option 2: Node.js (if installed)
npx serve -l 3000

# Option 3: Open directly in browser
# Open frontend/index.html in your browser
```

### Frontend Structure

```
frontend/
├── index.html          # Main HTML page
├── css/
│   └── style.css       # Styles with CSS variables
├── js/
│   └── app.js          # JavaScript application
├── Dockerfile          # Docker config for nginx
└── nginx.conf          # Nginx configuration
```

## 📡 API Endpoints

### 1. Get AQI for Current Location

**Endpoint**: `GET /aqi`

Automatically detects the client's IP address, resolves it to a geographic location, and fetches the current AQI.

**Example Request**:
```bash
curl http://localhost:8000/aqi
```

**Example Response**:
```json
{
  "ip": "103.21.124.45",
  "location": {
    "city": "Kolkata",
    "region": "West Bengal",
    "country": "India",
    "lat": 22.5726,
    "lon": 88.3639
  },
  "aqi": {
    "value": 132,
    "category": "Unhealthy for Sensitive Groups"
  },
  "source": "open-meteo"
}
```

### 2. Get AQI by City Name (Bonus)

**Endpoint**: `GET /aqi/by-city?name={city_name}`

Fetches AQI for a specific city by name.

**Example Request**:
```bash
curl "http://localhost:8000/aqi/by-city?name=Delhi"
```

**Example Response**:
```json
{
  "ip": "N/A",
  "location": {
    "city": "Delhi",
    "region": "Delhi",
    "country": "India",
    "lat": 28.6139,
    "lon": 77.2090
  },
  "aqi": {
    "value": 178,
    "category": "Unhealthy"
  },
  "source": "open-meteo"
}
```

### 3. Health Check

**Endpoint**: `GET /health`

Returns the service health status.

**Example Request**:
```bash
curl http://localhost:8000/health
```

**Example Response**:
```json
{
  "status": "ok"
}
```

### 4. Root Endpoint

**Endpoint**: `GET /`

Returns API information and available endpoints.

### 5. Cache Statistics (Debug)

**Endpoint**: `GET /cache-stats`

Returns current cache usage statistics.

## 📚 Interactive API Documentation

Once the server is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🎯 Design Choices

### 1. API Selection

#### Why ipwho.is for Geolocation?
- **Free and No API Key Required**: Easy to use without registration
- **Comprehensive Data**: Provides city, region, country, latitude, and longitude in a single call
- **Reliable**: Well-maintained service with good uptime
- **Simple API**: Clean JSON response format
- **No Rate Limiting**: Suitable for development and moderate production use

#### Why Open-Meteo for Air Quality?
- **Free and No API Key Required**: No authentication needed
- **US AQI Standard**: Provides standardized US EPA AQI values
- **Real-time Data**: Current air quality information
- **Global Coverage**: Works for locations worldwide
- **Well-documented**: Clear API documentation and examples

### 2. Caching Strategy

**Implementation**: 15-minute TTL (Time-To-Live) cache using `cachetools.TTLCache`

**Rationale**:
- **Reduced API Calls**: Minimizes external API requests, improving response time and reducing load
- **Cost Efficiency**: Prevents hitting rate limits on free APIs
- **Reasonable Freshness**: 15 minutes is fresh enough for air quality data while providing significant caching benefits
- **Separate Caches**: Independent caches for geolocation and AQI data for better granularity

**Cache Keys**: MD5 hash of function arguments ensures unique cache entries

### 3. Timeout and Retry Configuration

**Timeout**: 10 seconds (configurable via `API_TIMEOUT_SECONDS`)

**Rationale**:
- **Prevents Hanging**: Ensures the API doesn't wait indefinitely for external services
- **User Experience**: Provides timely error responses rather than long waits
- **Resource Management**: Prevents resource exhaustion from stuck connections

**No Automatic Retries**: 
- External APIs (ipwho.is, Open-Meteo) are generally reliable
- Retries could compound latency issues
- Caching provides resilience for repeated requests

### 4. Private/Local IP Handling

**Strategy**: Detect private IPs and fetch public IP as fallback

**Rationale**:
- **Local Development**: When running locally, `request.client.host` returns `127.0.0.1`
- **Behind NAT**: Many users are behind routers with private IPs
- **Automatic Fallback**: Uses `api.ipify.org` to get the actual public IP
- **Transparent**: Users don't need to manually provide their IP

**Private IP Ranges Detected**:
- Loopback: `127.0.0.0/8`
- Private: `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`
- Link-local: `169.254.0.0/16`

### 5. Error Handling

**HTTP Status Codes**:
- `400 Bad Request`: Invalid input or unable to determine IP
- `404 Not Found`: City not found (for `/aqi/by-city`)
- `500 Internal Server Error`: Unexpected errors
- `502 Bad Gateway`: External API errors
- `504 Gateway Timeout`: External API timeouts

**Error Response Format**:
```json
{
  "error": "Error message",
  "detail": "Additional details"
}
```

### 6. Structured Logging

**Implementation**: Loguru with file rotation and console output

**Features**:
- **Colored Console Output**: Easy to read during development
- **File Rotation**: Daily log files with 7-day retention
- **Compression**: Old logs are compressed to save space
- **Contextual Logging**: Includes function name, line number, and timestamp
- **Cache Metrics**: Logs cache hits/misses for performance monitoring

### 7. Rate Limiting (Proposed)

**Not Implemented** (would require additional dependencies)

**Proposed Approach**:
- Use `slowapi` or `fastapi-limiter`
- Limit: 100 requests per minute per IP
- Exclude health check endpoint from rate limiting
- Return `429 Too Many Requests` when limit exceeded

## 📁 Project Structure

```
AirAware/
├── main.py                     # FastAPI application entrypoint
├── requirements.txt            # Python dependencies
├── .env                        # Environment configuration
├── .env.example                # Environment template
├── .gitignore                  # Git ignore rules
├── README.md                   # This file
│
├── models/
│   ├── __init__.py
│   └── schemas.py              # Pydantic models for validation
│
├── services/
│   ├── __init__.py
│   ├── ip_service.py           # IP detection and validation
│   ├── geo_service.py          # Geolocation (IP → location)
│   └── aqi_service.py          # AQI data retrieval
│
├── routers/
│   ├── __init__.py
│   └── aqi.py                  # AQI endpoints
│
└── utils/
    ├── __init__.py
    ├── cache.py                # Caching utilities
    └── logging_config.py       # Logging configuration
```

## 🧪 Testing

### Manual Testing with cURL

1. **Test Health Endpoint**
```bash
curl http://localhost:8000/health
```

2. **Test AQI for Current Location**
```bash
curl http://localhost:8000/aqi
```

3. **Test AQI by City**
```bash
curl "http://localhost:8000/aqi/by-city?name=Mumbai"
curl "http://localhost:8000/aqi/by-city?name=New York"
curl "http://localhost:8000/aqi/by-city?name=London"
```

4. **Test Error Handling**
```bash
# Invalid city name
curl "http://localhost:8000/aqi/by-city?name=InvalidCityXYZ123"
```

5. **Check Cache Statistics**
```bash
curl http://localhost:8000/cache-stats
```

### Testing with Swagger UI

1. Start the server: `uvicorn main:app --reload`
2. Open browser: http://localhost:8000/docs
3. Try out each endpoint using the interactive interface
4. View request/response schemas and examples

### Testing Cache Behavior

1. Make a request to `/aqi`
2. Check logs for "Cache MISS"
3. Make the same request again within 15 minutes
4. Check logs for "Cache HIT"
5. Wait 15+ minutes and request again
6. Verify cache expiration with "Cache MISS"

## 🎬 Demo Video

**Demo Video Link**: https://drive.google.com/drive/folders/1QJVOKT7g3I0o5MqAp6nBBxT-NaSJ2QJ3?usp=drive_link

### Demo Video Contents

The demo video should showcase:
1. Project structure overview
2. Starting the FastAPI server
3. Testing endpoints via Swagger UI
4. Demonstrating successful AQI retrieval
5. Testing the city lookup feature
6. Showing error handling (invalid city)
7. Viewing logs and cache statistics

## 🔧 Troubleshooting

### Issue: "Unable to determine client IP address"

**Solution**: The application will automatically detect private IPs and fetch your public IP. If this fails, check your internet connection.

### Issue: "Geolocation service timeout"

**Solution**: 
- Check your internet connection
- The external API might be temporarily unavailable
- Try again after a few moments

### Issue: "City not found"

**Solution**: 
- Verify the city name spelling
- Try using a major city name
- Some small cities might not be in the geocoding database

### Issue: Import errors when running

**Solution**:
- Ensure you're in the virtual environment
- Reinstall dependencies: `pip install -r requirements.txt`
- Check Python version (3.8+)

## 📦 Dependencies

- **fastapi**: Modern web framework for building APIs
- **uvicorn**: ASGI server for running FastAPI
- **pydantic**: Data validation using Python type annotations
- **httpx**: Async HTTP client for external API calls
- **python-dotenv**: Environment variable management
- **cachetools**: In-memory caching with TTL support
- **loguru**: Simplified logging with advanced features

## 🌐 External APIs Used

1. **api.ipify.org**: Public IP detection
2. **ipwho.is**: IP to geolocation conversion
3. **open-meteo.com**: Air quality data (US AQI)
4. **geocoding-api.open-meteo.com**: City name to coordinates

## 📝 AQI Categories

The application maps numeric AQI values to categories based on US EPA standards:

| AQI Range | Category | Health Impact |
|-----------|----------|---------------|
| 0-50 | Good | Air quality is satisfactory |
| 51-100 | Moderate | Acceptable for most people |
| 101-150 | Unhealthy for Sensitive Groups | Sensitive groups may experience health effects |
| 151-200 | Unhealthy | Everyone may begin to experience health effects |
| 201-300 | Very Unhealthy | Health alert: everyone may experience serious effects |
| 301+ | Hazardous | Health warnings of emergency conditions |

## 👨‍💻 Development

### Adding New Features

The modular structure makes it easy to extend:

1. **New Endpoints**: Add to `routers/aqi.py` or create new router files
2. **New Services**: Create new service files in `services/`
3. **New Models**: Add Pydantic models to `models/schemas.py`
4. **New Utilities**: Add helper functions to `utils/`

### Code Style

- Follow PEP 8 guidelines
- Use type hints for function parameters and return values
- Add docstrings to all functions and classes
- Keep functions focused and modular

## 📄 License

This project is created for the InfinityBit Project Round assignment.

## 🙏 Acknowledgments

- FastAPI framework and documentation
- Open-Meteo for free air quality and geocoding APIs
- ipwho.is for free IP geolocation service
- Loguru for excellent logging capabilities

---

**Submission Date**: February 9, 2026  
**Project**: AirAware - Location-based AQI Service  
**Framework**: FastAPI


Perfect! Since you want to **add Docker Compose run instructions at the end**, here’s a polished section you can append to your Markdown so your submission has a complete “how to run the project” guide:

---

````markdown
## 🐳 Running the Project with Docker Compose

You can start both the backend and frontend together using Docker Compose. This method ensures all services run in containers without manual setup.

### 1️⃣ Prerequisites

- Docker (Engine or Desktop)
- Docker Compose
- Optional: git if cloning the repository

Verify installation:

```bash
docker --version
docker-compose --version
````

---

### 2️⃣ Start the Full Stack

From the project root (where `docker-compose.yml` is located), run:

```bash
docker-compose up --build
```

This will:

1. Build the backend container (`airaware-backend`)
2. Build the frontend container (`airaware-frontend`)
3. Start both services

---

### 3️⃣ Access the Applications

* **Backend API (FastAPI)**: [http://localhost:8000](http://localhost:8000)

  * Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
  * Health Check: [http://localhost:8000/health](http://localhost:8000/health)

* **Frontend**: [http://localhost:3000](http://localhost:3000)

Port mapping in `docker-compose.yml`:

```
backend: 8000:8000
frontend: 3000:80
```

---

### 4️⃣ Run in Background (Optional)

```bash
docker-compose up -d --build
```

* View logs:

```bash
docker-compose logs -f
```

* Stop services:

```bash
docker-compose down
```

---

### 5️⃣ Rebuild Specific Services (Optional)

```bash
docker-compose up -d --build backend
docker-compose up -d --build frontend
```

> Use this if you only changed backend or frontend code.

---

### ✅ Summary

* Docker Compose builds and runs both backend and frontend automatically.
* Backend is accessible on port 8000, frontend on 3000.
* Rebuilding with `--build` ensures code changes are applied.
* `docker-compose down` stops all containers cleanly.
