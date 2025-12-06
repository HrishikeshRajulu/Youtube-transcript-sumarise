"""
Configuration for backend services
Flexible configuration for local development and production deployment
"""
from pathlib import Path
import os

# Base directory
BASE_DIR = Path(__file__).parent

# Models directory (can be configured via environment variable)
# Default: shared/models for local development
# Production: Can point to cloud storage, EFS, persistent volume, etc.
MODELS_DIR = os.getenv("MODELS_DIR", str(BASE_DIR.parent / "shared" / "models"))

# Work directory (can be configured via environment variable)
# Default: shared/work for local development
# Production: Can point to temporary storage, S3, etc.
WORK_DIR = os.getenv("WORK_DIR", str(BASE_DIR.parent / "shared" / "work"))

# Ensure directories exist (will create if not present)
Path(MODELS_DIR).mkdir(parents=True, exist_ok=True)
Path(WORK_DIR).mkdir(parents=True, exist_ok=True)

print(f"📁 Models directory: {MODELS_DIR}")
print(f"📁 Work directory: {WORK_DIR}")

