"""
Vercel Serverless Function Handler for Farmer Assistance Platform
"""
import sys
import os

# Add parent directory to path to import app
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app

# Export the Flask app for Vercel
# Vercel will automatically detect and use the 'app' variable

