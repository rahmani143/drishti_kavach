#!/usr/bin/env python3
"""Verify complete uv environment setup with all dependencies."""
import sys
from importlib import import_module

print(f"\n{'='*60}")
print("DRISTI Fusion Engine - Environment Verification Report")
print(f"{'='*60}\n")

print(f"Python Version: {sys.version}")
print(f"Python Executable: {sys.executable}\n")

packages_to_verify = [
    # Core Framework
    ("fastapi", "FastAPI Web Framework"),
    ("uvicorn", "ASGI Server"),
    ("pydantic", "Data Validation"),
    
    # ML & Data Science
    ("xgboost", "XGBoost Classifier"),
    ("sklearn", "Scikit-Learn ML Library"),
    ("numpy", "Numerical Computing"),
    ("pandas", "Data Analysis"),
    ("joblib", "Model Serialization"),
    
    # Spatial Indexing
    ("h3", "Uber H3 Spatial Index"),
    
    # IoT & Messaging
    ("paho.mqtt", "MQTT Client"),
    
    # Testing & Utilities
    ("pytest", "Testing Framework"),
    ("pytest_asyncio", "Async Testing"),
    ("dotenv", "Environment Variables"),
    ("httpx", "HTTP Client"),
]

print("Dependency Verification:")
print(f"{'-'*60}")

all_good = True
for package_name, description in packages_to_verify:
    try:
        module = import_module(package_name)
        version = getattr(module, "__version__", "unknown")
        print(f"  [OK] {package_name:<20} v{version:<15} - {description}")
    except ImportError as e:
        print(f"  [FAIL] {package_name:<20} - {str(e)}")
        all_good = False

print(f"{'-'*60}\n")

if all_good:
    print("RESULT: All dependencies verified successfully!")
    print("\nYour uv environment is ready for:")
    print("  - Running the DRISTI Fusion Engine API")
    print("  - Processing edge telemetry events")
    print("  - Executing XGBoost threat predictions")
    print("  - Running the full test suite")
    print("  - Docker containerization")
else:
    print("RESULT: Some dependencies are missing!")
    sys.exit(1)

print(f"\n{'='*60}\n")
