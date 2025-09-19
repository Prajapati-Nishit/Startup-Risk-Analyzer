"""
Script to generate sample startup data for testing and demonstration.
"""

import os
import sys
import django
import random
from datetime import datetime, timedelta

# Setup Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'startup_risk_analyzer.settings')
django.setup()

from analyzer.models import StartupAnalysis
from analyzer.utils import get_prediction_manager

def generate_sample_data(count=20):
    """Generate sample startup data."""
    print(f"Generating {count} sample startup analyses...")
    
    # Sample data templates
    company_names = [
        "TechFlow Solutions", "HealthSync Pro", "EduLearn Platform", "GreenEnergy Co",
        "FinanceBot AI", "RetailGenius", "FoodieConnect", "TransportEase",
        "GameChanger Studios", "CloudSecure Systems", "DataInsights Pro", "MedTech Innovations",
        "EcoSmart Solutions", "DigitalMarketing Hub", "RoboAssist Technologies", "SocialConnect App",
        "CyberShield Security", "SmartHome Devices", "BioTech Research", "SpaceExplorer Inc"
    ]
    
    industries = [
        'technology', 'healthcare', 'finance', 'education', 'retail',
        'manufacturing', 'real_estate', 'food_beverage', 'transportation',
        'entertainment', 'energy'
    ]
    
    product_stages = ['idea', 'prototype', 'mvp', 'launched', 'scaling']
    
    prediction_manager = get_prediction_manager()
    created_count = 0
    
    for i in range(count):
        try:
            # Generate random startup data
            company_name = f"{random.choice(company_names)} {random.randint(1, 999)}"
            industry = random.choice(industries)
            product_stage = random.choice(product_stages)
            
            # Generate realistic correlated data
            if industry == 'technology':
                funding_base = random.uniform(50000, 5000000)
                market_size_base = random.uniform(100, 10000)
            elif industry == 'healthcare':
                funding_base = random.uniform(100000, 3000000)
                market_size_base = random.uniform(50, 5000)
            else:
                funding_base = random.uniform(25000, 1000000)
                market_size_base = random.uniform(10, 1000)
            
            # Stage-based adjustments
            stage_multipliers = {'idea': 0.2, 'prototype': 0.4, 'mvp': 0.7, 'launched': 1.0, 'scaling': 1.5}
            funding_amount = funding_base * stage_multipliers[product_stage]
            
            team_size = random.randint(1, 25)
            founder_experience = random.randint(0, 20)
            market_size = market_size_base
            
            # Revenue and customers based on stage
            if product_stage in ['launched', 'scaling']:
                monthly_revenue = random.uniform(0, funding_amount * 0.1) if random.random() > 0.3 else 0
                customer_count = int(random.uniform(0, 1000)) if monthly_revenue > 0 else 0
            else:
                monthly_revenue = 0
                customer_count = 0
            
            burn_rate = funding_amount * random.uniform(0.05, 0.2) / 12
            
            # Create startup data dict
            startup_data = {
                'funding_amount': funding_amount,
                'team_size': team_size,
                'industry_type': industry,
                'market_size': market_size,
                'founder_experience': founder_experience,
                'product_stage': product_stage,
                'monthly_revenue': monthly_revenue,
                'customer_count': customer_count,
                'burn_rate': burn_rate
            }
            
            # Get prediction
            prediction_result = prediction_manager.predict_startup_risk(startup_data)
            
            if 'error' not in prediction_result:
                # Create analysis record
                analysis = StartupAnalysis.objects.create(
                    company_name=company_name,
                    funding_amount=funding_amount,
                    team_size=team_size,
                    industry_type=industry,
                    market_size=market_size,
                    founder_experience=founder_experience,
                    product_stage=product_stage,
                    monthly_revenue=monthly_revenue,
                    customer_count=customer_count,
                    burn_rate=burn_rate,
                    predicted_risk=prediction_result['risk_score'],
                    success_probability=prediction_result['success_probability'],
                    risk_level=prediction_result['risk_level']
                )
                
                # Randomize creation date for variety
                days_ago = random.randint(1, 90)
                analysis.created_at = datetime.now() - timedelta(days=days_ago)
                analysis.save()
                
                created_count += 1
                print(f"✓ Created: {company_name} ({prediction_result['risk_level']} risk)")
            
        except Exception as e:
            print(f"⚠ Error creating sample {i+1}: {str(e)}")
    
    print(f"\n✓ Successfully created {created_count} sample analyses")

if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    generate_sample_data(count)
