#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Farmer Assistance Platform - Startup Script
"""

import os
import sys
import io

# Set UTF-8 encoding for Windows terminal
if sys.platform == 'win32':
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except:
        pass  # If it fails, continue without changing encoding

from app import app, db

def create_admin_user():
    """Create a default admin user if none exists"""
    from app import User
    from werkzeug.security import generate_password_hash
    
    admin = User.query.filter_by(user_type='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@farmerassistant.com',
            password_hash=generate_password_hash('admin123'),
            phone='1234567890',
            district='Mumbai',
            language='en',
            user_type='admin',
            is_verified=True
        )
        db.session.add(admin)
        db.session.commit()
        print("[OK] Default admin user created:")
        print("   Email: admin@farmerassistant.com")
        print("   Password: admin123")
        print("   Please change these credentials after first login!")

def create_sample_topics():
    """Create sample topics if none exist"""
    from app import Topic
    
    if Topic.query.count() == 0:
        topics = [
            {
                'name': 'Crop Diseases',
                'description': 'Identification and treatment of plant diseases',
                'category': 'crop_diseases'
            },
            {
                'name': 'Pest Management',
                'description': 'Control and prevention of agricultural pests',
                'category': 'pest_management'
            },
            {
                'name': 'Soil Health',
                'description': 'Soil testing, improvement, and maintenance',
                'category': 'soil_health'
            },
            {
                'name': 'Irrigation',
                'description': 'Water management and irrigation systems',
                'category': 'irrigation'
            },
            {
                'name': 'Fertilizers',
                'description': 'Organic and chemical fertilizer application',
                'category': 'fertilizers'
            },
            {
                'name': 'Weather Information',
                'description': 'Weather forecasts and climate advice',
                'category': 'weather'
            },
            {
                'name': 'Market Prices',
                'description': 'Current crop prices and market trends',
                'category': 'market_prices'
            },
            {
                'name': 'Farming Equipment',
                'description': 'Agricultural machinery and tools',
                'category': 'equipment'
            },
            {
                'name': 'Organic Farming',
                'description': 'Sustainable and organic farming practices',
                'category': 'organic_farming'
            }
        ]
        
        for topic_data in topics:
            topic = Topic(**topic_data)
            db.session.add(topic)
        
        db.session.commit()
        print("[OK] Sample topics created")

def main():
    """Main startup function"""
    print("Farmer Assistance Platform")
    print("=" * 40)
    
    # Create database tables
    with app.app_context():
        db.create_all()
        print("[OK] Database initialized")
        
        # Create default admin user
        create_admin_user()
        
        # Create sample topics
        create_sample_topics()
    
    print("\n[STARTING] Starting the application...")
    print("[INFO] Access the platform at: http://localhost:5000")
    print("[INFO] Admin panel: http://localhost:5000/dashboard (login as admin)")
    print("\nPress Ctrl+C to stop the server")
    
    # Run the application
    app.run(debug=True, host='0.0.0.0', port=5000)

if __name__ == '__main__':
    main()
