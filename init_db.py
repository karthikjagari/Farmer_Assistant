#!/usr/bin/env python3
"""
Database Initialization Script for Vercel Deployment
Run this once after deploying to initialize the database
"""
import os
import sys
from app import app, db, User, Topic
from werkzeug.security import generate_password_hash

def init_database():
    """Initialize database with tables, admin user, and sample topics"""
    with app.app_context():
        # Create all tables
        print("Creating database tables...")
        db.create_all()
        print("✓ Database tables created")
        
        # Create admin user if it doesn't exist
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
            print("✓ Admin user created:")
            print("  Email: admin@farmerassistant.com")
            print("  Password: admin123")
            print("  ⚠️  Please change these credentials after first login!")
        else:
            print("✓ Admin user already exists")
        
        # Create sample topics if none exist
        if Topic.query.count() == 0:
            topics = [
                {'name': 'Crop Diseases', 'description': 'Identification and treatment of plant diseases', 'category': 'crop_diseases'},
                {'name': 'Pest Management', 'description': 'Control and prevention of agricultural pests', 'category': 'pest_management'},
                {'name': 'Soil Health', 'description': 'Soil testing, improvement, and maintenance', 'category': 'soil_health'},
                {'name': 'Irrigation', 'description': 'Water management and irrigation systems', 'category': 'irrigation'},
                {'name': 'Fertilizers', 'description': 'Organic and chemical fertilizer application', 'category': 'fertilizers'},
                {'name': 'Weather Information', 'description': 'Weather forecasts and climate advice', 'category': 'weather'},
                {'name': 'Market Prices', 'description': 'Current crop prices and market trends', 'category': 'market_prices'},
                {'name': 'Farming Equipment', 'description': 'Agricultural machinery and tools', 'category': 'equipment'},
                {'name': 'Organic Farming', 'description': 'Sustainable and organic farming practices', 'category': 'organic_farming'}
            ]
            
            for topic_data in topics:
                topic = Topic(**topic_data)
                db.session.add(topic)
            
            db.session.commit()
            print(f"✓ Created {len(topics)} sample topics")
        else:
            print(f"✓ Topics already exist ({Topic.query.count()} topics)")
        
        print("\n✅ Database initialization complete!")

if __name__ == '__main__':
    # Check if DATABASE_URL is set
    if not os.getenv('DATABASE_URL'):
        print("⚠️  WARNING: DATABASE_URL not set!")
        print("For Vercel deployment, DATABASE_URL should be set automatically.")
        print("For local testing, set DATABASE_URL environment variable.")
        sys.exit(1)
    
    init_database()

