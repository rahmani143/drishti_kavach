# DRISTI Fusion Engine - UV Environment Quick Reference

## Environment Status
- **Python Version**: 3.11.15
- **Python Path**: `.venv/Scripts/python.exe`
- **Virtual Environment**: `.venv/` (managed by uv)
- **Package Manager**: uv 0.12.1
- **Total Dependencies**: 41 packages (3 main projects, 38 transitive)

## All Commands Use `uv run`

Since the project is managed by uv, ALL Python execution must go through uv:

### Run Tests
```bash
uv run pytest tests/ -v                    # Run full test suite
uv run pytest tests/test_ingestion.py -v   # Run specific test file
uv run pytest tests/ -k test_predict -v    # Run tests matching pattern
```

### Start the API Server
```bash
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Interactive Python Shell
```bash
uv run python                              # Interactive REPL
```

### Run Python Scripts
```bash
uv run python verify_env.py                # Example: run any Python script
```

### Install New Dependencies
```bash
uv add package-name                        # Add to production dependencies
uv add --dev package-name                  # Add to dev dependencies
```

### Update Dependencies
```bash
uv sync                                    # Update from pyproject.toml
```

### Show Environment Info
```bash
uv run python --version                    # Show Python version
uv run python verify_env.py                # Show all installed packages
```

## Project Structure
```
dristi-fusion-engine/
├── .venv/                      # uv virtual environment (auto-managed)
├── app/
│   ├── main.py                 # FastAPI app entry point
│   ├── config.py               # Configuration
│   ├── api/                    # API routes
│   ├── core/                   # Core logic (schemas, H3, features)
│   ├── models/                 # XGBoost + rules
│   └── data/                   # Training data & mappings
├── tests/                      # Test suite
├── pyproject.toml              # Project metadata & dependencies
└── verify_env.py               # Environment verification script
```

## Test Results Summary
✓ test_ingest_rejects_raw_frame_payload PASSED
✓ test_ingest_accepts_structured_payload PASSED
✓ test_predict_returns_valid_probability_and_action_level PASSED

All 3 tests passed in 10.23s

## API Routes (via `/docs` when running)
- `GET  /healthz`          - Health check
- `POST /ingest`           - Ingest edge telemetry events
- `POST /predict`          - Get threat score & action level
- `GET  /docs`             - Swagger UI
- `GET  /redoc`            - ReDoc UI

## Docker Setup
The project includes Docker and docker-compose configurations:
```bash
docker-compose up                          # Start Engine + Mosquitto
```

## Next Steps
1. Run `uv run pytest tests/ -v` to verify all tests pass
2. Run `uv run uvicorn app.main:app --reload` to start the API
3. Visit `http://localhost:8000/docs` to explore API endpoints
4. Use `docker-compose up` for full containerized deployment
