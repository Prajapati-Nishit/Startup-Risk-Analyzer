# Startup Risk Analyzer

A Django-based web application that predicts the risk of startup failure or success using machine learning. The system uses linear regression and random forest models for prediction, Matplotlib for visualizations, and stores all startup inputs and results in a database.

## Features

### 🚀 Core Functionality
- **Risk Prediction**: AI-powered startup success/failure risk assessment
- **Visual Analytics**: Interactive charts and risk visualizations
- **Industry Benchmarking**: Compare against industry averages
- **Personalized Recommendations**: Actionable insights based on analysis
- **Historical Tracking**: View and filter past analyses

### 🤖 Machine Learning
- **Multiple Models**: Linear Regression and Random Forest algorithms
- **Feature Engineering**: Advanced business metrics calculation
- **Model Management**: Easy retraining and version control
- **Performance Monitoring**: Track prediction accuracy over time

### 💼 Business Intelligence
- **Risk Categorization**: Low, Medium, High, Very High risk levels
- **Success Probability**: Calculate likelihood of success
- **Business Metrics**: Runway, burn rate, market penetration analysis
- **Industry Insights**: Sector-specific risk patterns

### 🎨 User Experience
- **Responsive Design**: Mobile-friendly Bootstrap interface
- **Interactive Forms**: Smart validation and user guidance
- **Rich Visualizations**: Charts, progress bars, and risk indicators
- **Admin Dashboard**: Comprehensive management interface

## Technology Stack

- **Backend**: Django 4.2, Python 3.8+
- **Machine Learning**: scikit-learn, pandas, numpy
- **Visualization**: Matplotlib, seaborn
- **Frontend**: Bootstrap 5, HTML5, CSS3, JavaScript
- **Database**: SQLite (development), PostgreSQL (production ready)
- **Deployment**: Vercel, Heroku, or any Django-compatible platform

## Quick Start

### 1. Installation

\`\`\`bash
# Clone the repository
git clone <repository-url>
cd startup-risk-analyzer

# Install dependencies
pip install -r requirements.txt
\`\`\`

### 2. Setup

\`\`\`bash
# Run the setup script (recommended)
python scripts/setup_project.py

# Or manually:
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py train_model
\`\`\`

### 3. Run the Application

\`\`\`bash
# Start development server
python manage.py runserver

# Visit the application
# Main app: http://127.0.0.1:8000/
# Admin: http://127.0.0.1:8000/admin/
\`\`\`

### 4. Generate Sample Data (Optional)

\`\`\`bash
# Generate 20 sample analyses for testing
python scripts/generate_sample_data.py 20
\`\`\`

## Project Structure

\`\`\`
startup_risk_analyzer/
├── startup_risk_analyzer/          # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── analyzer/                       # Main Django app
│   ├── models.py                   # Database models
│   ├── views.py                    # View controllers
│   ├── forms.py                    # Form definitions
│   ├── admin.py                    # Admin interface
│   ├── utils.py                    # Utility functions
│   └── management/commands/        # Custom Django commands
├── ml_model/                       # Machine learning components
│   ├── train_model.py              # Model training script
│   ├── predictor.py                # Prediction utilities
│   └── startup_risk_model.pkl      # Trained model file
├── templates/                      # HTML templates
│   ├── base.html
│   └── analyzer/
├── scripts/                        # Setup and utility scripts
├── media/                          # Generated charts and uploads
└── requirements.txt
\`\`\`

## Usage Guide

### 1. Analyzing a Startup

1. **Navigate to Home Page**: Visit the main application URL
2. **Fill Out Form**: Enter startup details including:
   - Company information (name, industry)
   - Financial data (funding, revenue, burn rate)
   - Team details (size, experience)
   - Product stage and market size
3. **Submit Analysis**: Click "Analyze My Startup"
4. **View Results**: Get comprehensive risk assessment with:
   - Risk score and success probability
   - Industry benchmarking
   - Personalized recommendations
   - Risk factor analysis
   - Visual charts

### 2. Viewing History

- **Access History**: Click "History" in navigation
- **Filter Results**: Use industry, risk level, date filters
- **Search**: Find specific companies by name
- **View Details**: Click on any analysis for detailed view

### 3. Admin Interface

- **Access Admin**: Visit `/admin/` URL
- **Manage Data**: View, edit, export startup analyses
- **Monitor Performance**: Track prediction history and model performance
- **Bulk Operations**: Export to CSV, recalculate risks

## API Endpoints

### Main Views
- `/` - Home page with analysis form
- `/analyze/` - Process analysis (POST)
- `/results/` - Display analysis results
- `/history/` - Analysis history with filtering
- `/admin/` - Django admin interface

### AJAX Endpoints
- `/quick-analysis/` - Quick risk assessment API

## Machine Learning Details

### Model Training
The system uses synthetic data generation to train models:

\`\`\`bash
# Train new model
python manage.py train_model --samples 5000

# Check model status
python manage.py model_status
\`\`\`

### Features Used
- Funding amount and runway
- Team size and founder experience
- Industry type and market size
- Product development stage
- Revenue and customer metrics
- Calculated business ratios

### Model Performance
- **Evaluation Metrics**: R², MSE, MAE
- **Cross-validation**: Train/test split with performance tracking
- **Feature Importance**: Identify key risk factors
- **Model Comparison**: Automatic selection of best performer

## Customization

### Adding New Industries
1. Update `INDUSTRY_CHOICES` in `models.py`
2. Add industry-specific logic in `utils.py`
3. Update training data generation

### Modifying Risk Factors
1. Edit risk calculation logic in `train_model.py`
2. Update feature engineering in `predictor.py`
3. Retrain model with new logic

### Styling Changes
1. Modify `templates/base.html` for global styles
2. Update individual templates for specific pages
3. Add custom CSS in static files

## Deployment

### Environment Variables
\`\`\`bash
SECRET_KEY=your-secret-key
DEBUG=False
DATABASE_URL=your-database-url
ALLOWED_HOSTS=your-domain.com
\`\`\`

### Production Settings
1. Set `DEBUG = False`
2. Configure proper database (PostgreSQL recommended)
3. Set up static file serving
4. Configure email backend for notifications
5. Set up proper logging

### Deployment Platforms
- **Vercel**: Use provided configuration
- **Heroku**: Add Procfile and runtime.txt
- **DigitalOcean**: Use App Platform or Droplets
- **AWS**: EC2 with RDS database

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue in the repository
- Check the documentation
- Review the code comments for implementation details

## Roadmap

### Upcoming Features
- [ ] Real-time model retraining
- [ ] Advanced visualization dashboard
- [ ] API for external integrations
- [ ] Mobile app companion
- [ ] Multi-language support
- [ ] Advanced export formats (PDF reports)
- [ ] Integration with startup databases
- [ ] Collaborative analysis features

---

**Built with ❤️ using Django and Machine Learning**
\`\`\`

```python file="startup_risk_analyzer/settings.py"
"""
Django settings for startup_risk_analyzer project.
"""

from pathlib import Path
import os

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-your-secret-key-here-change-in-production')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = os.environ.get('DEBUG', 'True').lower() == 'true'

ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'analyzer',  # Our main app
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'startup_risk_analyzer.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.media',  # <CHANGE> Added media context processor
            ],
        },
    },
]

WSGI_APPLICATION = 'startup_risk_analyzer.wsgi.application'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# <CHANGE> Added database configuration for production
if os.environ.get('DATABASE_URL'):
    import dj_database_url
    DATABASES['default'] = dj_database_url.parse(os.environ.get('DATABASE_URL'))

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATICFILES_DIRS = [
    BASE_DIR / 'static',
]
STATIC_ROOT = BASE_DIR / 'staticfiles'  # <CHANGE> Added static root for production

# Media files (for charts and uploads)
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# <CHANGE> Added caching configuration
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'startup-risk-analyzer-cache',
        'TIMEOUT': 3600,  # 1 hour
        'OPTIONS': {
            'MAX_ENTRIES': 1000,
        }
    }
}

# <CHANGE> Added logging configuration
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'django.log',
            'formatter': 'verbose',
        },
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
        'analyzer': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}

# <CHANGE> Create logs directory if it doesn't exist
os.makedirs(BASE_DIR / 'logs', exist_ok=True)

# <CHANGE> Session configuration
SESSION_COOKIE_AGE = 3600  # 1 hour
SESSION_SAVE_EVERY_REQUEST = True

# <CHANGE> Security settings for production
if not DEBUG:
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY'
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
#   S t a r t u p - R i s k - A n a l y z e r  
 