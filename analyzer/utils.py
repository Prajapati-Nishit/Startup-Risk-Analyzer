"""
Utility functions for startup risk analysis.
"""

import logging
import os
from datetime import datetime, timedelta
from django.conf import settings
from django.core.cache import cache
from django.db.models import Avg, Count, Q
from .models import StartupAnalysis, PredictionHistory

logger = logging.getLogger(__name__)


class PredictionManager:
    """
    Manager class for handling ML predictions with caching and optimization.
    """
    
    def __init__(self):
        self.cache_timeout = 3600  # 1 hour cache
        self.predictor = None
    
    def get_predictor(self):
        """
        Get or create predictor instance with caching.
        """
        if self.predictor is None:
            from ml_model.predictor import get_predictor
            self.predictor = get_predictor()
            
            # Load model if not already loaded
            if not self.predictor.is_loaded:
                success = self.predictor.load_model()
                if not success:
                    logger.error("Failed to load ML model")
                    raise RuntimeError("ML model could not be loaded")
        
        return self.predictor
    
    def predict_startup_risk(self, startup_data, use_cache=True):
        """
        Predict startup risk with caching and enhanced error handling.
        
        Args:
            startup_data (dict): Startup information
            use_cache (bool): Whether to use caching
            
        Returns:
            dict: Prediction results with additional insights
        """
        try:
            # Create cache key from startup data
            cache_key = self._generate_cache_key(startup_data)
            
            # Check cache first
            if use_cache:
                cached_result = cache.get(cache_key)
                if cached_result:
                    logger.info("Returning cached prediction result")
                    return cached_result
            
            # Get predictor and make prediction
            predictor = self.get_predictor()
            prediction_result = predictor.predict_risk(startup_data)
            
            # Enhance prediction with additional insights
            enhanced_result = self._enhance_prediction(startup_data, prediction_result)
            
            # Cache the result
            if use_cache and 'error' not in enhanced_result:
                cache.set(cache_key, enhanced_result, self.cache_timeout)
            
            return enhanced_result
            
        except Exception as e:
            logger.error(f"Prediction failed: {str(e)}")
            return {
                'error': f"Prediction failed: {str(e)}",
                'risk_score': None,
                'success_probability': None
            }
    
    def _generate_cache_key(self, startup_data):
        """Generate cache key from startup data."""
        key_parts = [
            str(startup_data.get('funding_amount', 0)),
            str(startup_data.get('team_size', 0)),
            str(startup_data.get('industry_type', '')),
            str(startup_data.get('product_stage', '')),
            str(startup_data.get('founder_experience', 0))
        ]
        return f"prediction:{'_'.join(key_parts)}"
    
    def _enhance_prediction(self, startup_data, prediction_result):
        """
        Enhance prediction with additional insights and recommendations.
        """
        if 'error' in prediction_result:
            return prediction_result
        
        enhanced = prediction_result.copy()
        
        # Add industry benchmarks
        enhanced['industry_benchmark'] = self._get_industry_benchmark(
            startup_data.get('industry_type')
        )
        
        # Add stage-specific insights
        enhanced['stage_insights'] = self._get_stage_insights(
            startup_data.get('product_stage'),
            prediction_result['risk_score']
        )
        
        # Add recommendations
        enhanced['recommendations'] = self._generate_recommendations(
            startup_data, prediction_result['risk_score']
        )
        
        # Add risk factors analysis
        enhanced['risk_factors'] = self._analyze_risk_factors(startup_data)
        
        return enhanced
    
    def _get_industry_benchmark(self, industry_type):
        """Get industry benchmark data."""
        try:
            # Get average risk for this industry from database
            industry_avg = StartupAnalysis.objects.filter(
                industry_type=industry_type,
                predicted_risk__isnull=False
            ).aggregate(avg_risk=Avg('predicted_risk'))['avg_risk']
            
            if industry_avg:
                return {
                    'average_risk': round(industry_avg, 3),
                    'average_risk_percentage': round(industry_avg * 100, 1),
                    'sample_size': StartupAnalysis.objects.filter(
                        industry_type=industry_type
                    ).count()
                }
            else:
                # Default industry benchmarks
                industry_benchmarks = {
                    'technology': 0.45,
                    'healthcare': 0.35,
                    'finance': 0.30,
                    'education': 0.40,
                    'retail': 0.55,
                    'manufacturing': 0.50,
                    'real_estate': 0.45,
                    'food_beverage': 0.60,
                    'transportation': 0.50,
                    'entertainment': 0.65,
                    'energy': 0.40,
                    'other': 0.50
                }
                
                benchmark_risk = industry_benchmarks.get(industry_type, 0.50)
                return {
                    'average_risk': benchmark_risk,
                    'average_risk_percentage': round(benchmark_risk * 100, 1),
                    'sample_size': 0,
                    'is_estimate': True
                }
        except Exception:
            return None
    
    def _get_stage_insights(self, product_stage, risk_score):
        """Get stage-specific insights."""
        stage_insights = {
            'idea': {
                'typical_risk_range': (0.6, 0.8),
                'key_focus': 'Market validation and team building',
                'next_milestone': 'Build prototype and validate concept'
            },
            'prototype': {
                'typical_risk_range': (0.4, 0.7),
                'key_focus': 'Product development and user feedback',
                'next_milestone': 'Develop MVP and acquire first customers'
            },
            'mvp': {
                'typical_risk_range': (0.3, 0.6),
                'key_focus': 'Customer acquisition and product-market fit',
                'next_milestone': 'Scale customer base and optimize product'
            },
            'launched': {
                'typical_risk_range': (0.2, 0.5),
                'key_focus': 'Growth and market expansion',
                'next_milestone': 'Achieve sustainable growth and profitability'
            },
            'scaling': {
                'typical_risk_range': (0.1, 0.4),
                'key_focus': 'Operational efficiency and market leadership',
                'next_milestone': 'Expand to new markets or exit strategy'
            }
        }
        
        insight = stage_insights.get(product_stage, {})
        if insight:
            min_risk, max_risk = insight['typical_risk_range']
            if risk_score < min_risk:
                performance = 'above_average'
            elif risk_score > max_risk:
                performance = 'below_average'
            else:
                performance = 'average'
            
            insight['performance_vs_stage'] = performance
        
        return insight
    
    def _generate_recommendations(self, startup_data, risk_score):
        """Generate personalized recommendations."""
        recommendations = []
        
        # Funding recommendations
        funding = startup_data.get('funding_amount', 0)
        burn_rate = startup_data.get('burn_rate', 0)
        
        if burn_rate > 0:
            runway_months = funding / burn_rate
            if runway_months < 6:
                recommendations.append({
                    'category': 'funding',
                    'priority': 'high',
                    'message': 'Critical: Less than 6 months runway. Seek immediate funding or reduce burn rate.',
                    'action': 'Prepare fundraising materials and cut non-essential expenses'
                })
            elif runway_months < 12:
                recommendations.append({
                    'category': 'funding',
                    'priority': 'medium',
                    'message': 'Caution: Less than 12 months runway. Start fundraising process.',
                    'action': 'Begin investor outreach and prepare for next funding round'
                })
        
        # Team recommendations
        team_size = startup_data.get('team_size', 0)
        if team_size < 2:
            recommendations.append({
                'category': 'team',
                'priority': 'high',
                'message': 'Consider expanding your team. Solo founders face higher risks.',
                'action': 'Look for co-founders or key early employees'
            })
        elif team_size > 20 and startup_data.get('monthly_revenue', 0) == 0:
            recommendations.append({
                'category': 'team',
                'priority': 'medium',
                'message': 'Large team without revenue increases burn rate risk.',
                'action': 'Focus on revenue generation or consider team optimization'
            })
        
        # Experience recommendations
        experience = startup_data.get('founder_experience', 0)
        if experience < 3:
            recommendations.append({
                'category': 'experience',
                'priority': 'medium',
                'message': 'Consider seeking mentorship or advisory support.',
                'action': 'Join accelerator programs or find experienced advisors'
            })
        
        # Revenue recommendations
        stage = startup_data.get('product_stage', '')
        revenue = startup_data.get('monthly_revenue', 0)
        
        if stage in ['launched', 'scaling'] and revenue == 0:
            recommendations.append({
                'category': 'revenue',
                'priority': 'high',
                'message': 'No revenue at launch stage is concerning.',
                'action': 'Focus on monetization strategy and customer acquisition'
            })
        
        return recommendations
    
    def _analyze_risk_factors(self, startup_data):
        """Analyze specific risk factors."""
        risk_factors = []
        
        # Financial risk factors
        funding = startup_data.get('funding_amount', 0)
        burn_rate = startup_data.get('burn_rate', 0)
        revenue = startup_data.get('monthly_revenue', 0)
        
        if burn_rate > revenue:
            risk_factors.append({
                'factor': 'Cash Flow',
                'level': 'high' if burn_rate > revenue * 2 else 'medium',
                'description': 'Expenses exceed revenue'
            })
        
        # Market risk factors
        market_size = startup_data.get('market_size', 0)
        if market_size < 10:
            risk_factors.append({
                'factor': 'Market Size',
                'level': 'medium',
                'description': 'Small target market may limit growth potential'
            })
        
        # Team risk factors
        team_size = startup_data.get('team_size', 0)
        if team_size == 1:
            risk_factors.append({
                'factor': 'Team Dependency',
                'level': 'high',
                'description': 'Single founder creates key person risk'
            })
        
        # Stage risk factors
        stage = startup_data.get('product_stage', '')
        if stage == 'idea':
            risk_factors.append({
                'factor': 'Product Risk',
                'level': 'high',
                'description': 'Early stage with unproven product-market fit'
            })
        
        return risk_factors


class ModelManager:
    """
    Manager for ML model operations and maintenance.
    """
    
    @staticmethod
    def get_model_status():
        """Get current model status and performance metrics."""
        try:
            from ml_model.predictor import get_predictor
            predictor = get_predictor()
            
            if predictor.load_model():
                model_info = predictor.get_model_info()
                
                # Get recent prediction accuracy (if we have feedback data)
                recent_predictions = PredictionHistory.objects.filter(
                    created_at__gte=datetime.now() - timedelta(days=30)
                ).count()
                
                return {
                    'status': 'active',
                    'model_info': model_info,
                    'recent_predictions': recent_predictions,
                    'last_updated': model_info.get('trained_at', 'Unknown')
                }
            else:
                return {
                    'status': 'error',
                    'message': 'Model could not be loaded'
                }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
    
    @staticmethod
    def retrain_model():
        """Trigger model retraining with latest data."""
        try:
            # This would typically be run as a background task
            from ml_model.train_model import main
            main()
            
            # Clear prediction cache after retraining
            cache.clear()
            
            return {'success': True, 'message': 'Model retrained successfully'}
        except Exception as e:
            logger.error(f"Model retraining failed: {str(e)}")
            return {'success': False, 'message': str(e)}


# Global prediction manager instance
_prediction_manager = None

def get_prediction_manager():
    """Get or create global prediction manager instance."""
    global _prediction_manager
    if _prediction_manager is None:
        _prediction_manager = PredictionManager()
    return _prediction_manager


def calculate_business_metrics(startup_data):
    """Calculate additional business metrics for analysis."""
    metrics = {}
    
    funding = startup_data.get('funding_amount', 0)
    team_size = startup_data.get('team_size', 1)
    burn_rate = startup_data.get('burn_rate', 0)
    revenue = startup_data.get('monthly_revenue', 0)
    customers = startup_data.get('customer_count', 0)
    
    # Financial metrics
    if burn_rate > 0:
        metrics['runway_months'] = funding / burn_rate
    else:
        metrics['runway_months'] = float('inf')
    
    metrics['funding_per_employee'] = funding / team_size
    metrics['revenue_per_employee'] = (revenue * 12) / team_size if team_size > 0 else 0
    
    if customers > 0:
        metrics['revenue_per_customer'] = revenue / customers
    else:
        metrics['revenue_per_customer'] = 0
    
    if burn_rate > 0:
        metrics['revenue_to_burn_ratio'] = revenue / burn_rate
    else:
        metrics['revenue_to_burn_ratio'] = float('inf') if revenue > 0 else 0
    
    # Growth potential indicators
    market_size = startup_data.get('market_size', 0)
    if market_size > 0:
        metrics['market_penetration'] = (revenue * 12) / (market_size * 1000000)
    else:
        metrics['market_penetration'] = 0
    
    return metrics


def get_industry_insights(industry_type):
    """Get insights and statistics for a specific industry."""
    try:
        # Get database statistics
        industry_analyses = StartupAnalysis.objects.filter(industry_type=industry_type)
        
        if industry_analyses.exists():
            stats = industry_analyses.aggregate(
                avg_risk=Avg('predicted_risk'),
                avg_funding=Avg('funding_amount'),
                avg_team_size=Avg('team_size'),
                count=Count('id')
            )
            
            # Get risk distribution
            risk_distribution = industry_analyses.values('risk_level').annotate(
                count=Count('risk_level')
            )
            
            return {
                'statistics': stats,
                'risk_distribution': list(risk_distribution),
                'sample_size': stats['count']
            }
        else:
            return {
                'statistics': None,
                'message': 'No data available for this industry'
            }
    except Exception as e:
        logger.error(f"Error getting industry insights: {str(e)}")
        return {'error': str(e)}
