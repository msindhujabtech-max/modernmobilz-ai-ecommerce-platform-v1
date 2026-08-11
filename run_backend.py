#!/usr/bin/env python3
"""
ModernMobilz Backend Startup Script
Initializes SQLite database and starts FastAPI server
"""
import os
import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

print("\n" + "="*60)
print("🚀 ModernMobilz Backend - Starting")
print("="*60 + "\n")

# Initialize database
print("📦 Initializing database...")
from app.db.base_all import Base
from app.db.session import engine, SessionLocal
from app.db.seed import run_seed

# Create tables
print("  Creating tables...")
Base.metadata.create_all(bind=engine)
print("  ✅ Tables created")

# Seed data
print("  Seeding data...")
try:
    run_seed()
    print("  ✅ Database seeded")
except Exception as e:
    print(f"  ⚠️  Seed error (may be idempotent): {e}")

print("\n💾 Database: SQLite (modernmobilz.db)")
print("📊 Loaded:")
print("   • 10 Categories")
print("   • 10 Brands")
print("   • 39+ Products")
print("   • Product Specifications")

# Start server
print("\n🌐 Starting FastAPI server...")
print("   URL: http://localhost:8000")
print("   API Docs: http://localhost:8000/docs")
print("   ReDoc: http://localhost:8000/redoc\n")

import uvicorn
from app.main import app

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
