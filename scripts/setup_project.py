"""
Setup script for the Startup Risk Analyzer project.
This script handles initial project setup including database migrations,
model training, and creating a superuser.
"""

import os
import sys
import django
from django.core.management import execute_from_command_line
from django.contrib.auth import get_user_model

def setup_django():
    """Setup Django environment."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'startup_risk_analyzer.settings')
    django.setup()

def run_migrations():
    """Run database migrations."""
    print("Running database migrations...")
    execute_from_command_line(['manage.py', 'makemigrations'])
    execute_from_command_line(['manage.py', 'migrate'])
    print("✓ Database migrations completed")

def create_superuser():
    """Create a superuser if one doesn't exist."""
    User = get_user_model()
    
    if not User.objects.filter(is_superuser=True).exists():
        print("Creating superuser...")
        username = input("Enter superuser username (default: admin): ").strip() or "admin"
        email = input("Enter superuser email: ").strip()
        
        if not email:
            email = f"{username}@example.com"
        
        user = User.objects.create_superuser(
            username=username,
            email=email,
            password='admin123'  # Default password - should be changed
        )
        print(f"✓ Superuser '{username}' created with password 'admin123'")
        print("  Please change the password after first login!")
    else:
        print("✓ Superuser already exists")

def train_model():
    """Train the ML model."""
    print("Training machine learning model...")
    try:
        execute_from_command_line(['manage.py', 'train_model'])
        print("✓ Model training completed")
    except Exception as e:
        print(f"⚠ Model training failed: {str(e)}")
        print("  You can train the model later using: python manage.py train_model")

def collect_static():
    """Collect static files."""
    print("Collecting static files...")
    try:
        execute_from_command_line(['manage.py', 'collectstatic', '--noinput'])
        print("✓ Static files collected")
    except Exception as e:
        print(f"⚠ Static files collection failed: {str(e)}")

def main():
    """Main setup function."""
    print("=" * 60)
    print("Startup Risk Analyzer - Project Setup")
    print("=" * 60)
    
    setup_django()
    
    # Run setup steps
    run_migrations()
    create_superuser()
    collect_static()
    train_model()
    
    print("\n" + "=" * 60)
    print("Setup completed successfully!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Start the development server: python manage.py runserver")
    print("2. Visit http://127.0.0.1:8000/ to use the application")
    print("3. Visit http://127.0.0.1:8000/admin/ for admin interface")
    print("4. Change the default superuser password")
    print("\nFor production deployment:")
    print("- Update SECRET_KEY in settings.py")
    print("- Set DEBUG = False")
    print("- Configure proper database settings")
    print("- Set up proper static file serving")

if __name__ == "__main__":
    main()
