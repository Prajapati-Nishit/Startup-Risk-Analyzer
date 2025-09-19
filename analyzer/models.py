from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.conf import settings


class StartupAnalysis(models.Model):
    """
    Model to store startup information and risk analysis results.
    """
    
    # Industry choices
    INDUSTRY_CHOICES = [
        ('technology', 'Technology'),
        ('healthcare', 'Healthcare'),
        ('finance', 'Finance'),
        ('education', 'Education'),
        ('retail', 'Retail'),
        ('manufacturing', 'Manufacturing'),
        ('real_estate', 'Real Estate'),
        ('food_beverage', 'Food & Beverage'),
        ('transportation', 'Transportation'),
        ('entertainment', 'Entertainment'),
        ('energy', 'Energy'),
        ('other', 'Other'),
    ]
    
    # Product stage choices
    PRODUCT_STAGE_CHOICES = [
        ('idea', 'Idea'),
        ('prototype', 'Prototype'),
        ('mvp', 'MVP (Minimum Viable Product)'),
        ('launched', 'Launched'),
        ('scaling', 'Scaling'),
    ]
    
    # Risk level choices
    RISK_LEVEL_CHOICES = [
        ('low', 'Low Risk'),
        ('medium', 'Medium Risk'),
        ('high', 'High Risk'),
        ('very_high', 'Very High Risk'),
    ]

    # Analysis status
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    # Basic company information
    company_name = models.CharField(
        max_length=200,
        help_text="Name of the startup company"
    )
    
    # Financial information
    funding_amount = models.FloatField(
        validators=[MinValueValidator(0)],
        help_text="Total funding amount in INR"
    )
    
    # Team information
    team_size = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(1000)],
        help_text="Number of team members"
    )
    
    # Market information
    industry_type = models.CharField(
        max_length=50,
        choices=INDUSTRY_CHOICES,
        help_text="Industry sector of the startup"
    )
    
    market_size = models.FloatField(
        validators=[MinValueValidator(0)],
        help_text="Target market size in millions INR"
    )
    
    # Founder information
    founder_experience = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(50)],
        help_text="Years of relevant experience of founding team"
    )
    
    # Product information
    product_stage = models.CharField(
        max_length=20,
        choices=PRODUCT_STAGE_CHOICES,
        help_text="Current stage of product development"
    )
    
    # Additional business metrics
    monthly_revenue = models.FloatField(
        validators=[MinValueValidator(0)],
        default=0,
        help_text="Current monthly revenue in INR"
    )
    
    customer_count = models.IntegerField(
        validators=[MinValueValidator(0)],
        default=0,
        help_text="Number of active customers"
    )
    
    burn_rate = models.FloatField(
        validators=[MinValueValidator(0)],
        default=0,
        help_text="Monthly burn rate in INR"
    )
    
    # Prediction results
    predicted_risk = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(1)],
        help_text="Predicted failure risk (0-1, where 1 is highest risk)"
    )
    
    risk_level = models.CharField(
        max_length=20,
        choices=RISK_LEVEL_CHOICES,
        null=True,
        blank=True,
        help_text="Categorized risk level based on prediction"
    )
    
    success_probability = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(1)],
        help_text="Calculated success probability (1 - predicted_risk)"
    )
    
    # Metadata
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When this analysis was created"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="When this analysis was last updated"
    )

    last_analyzed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Last time the ML model analyzed this startup"
    )
    
    # Chart file path (for storing generated visualizations)
    chart_image = models.CharField(
        max_length=500,
        null=True,
        blank=True,
        help_text="Path to generated chart image"
    )

    # New fields
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
        help_text="Current status of the analysis"
    )

    tags = models.JSONField(
        null=True,
        blank=True,
        help_text="List of tags/keywords related to startup"
    )

    notes = models.TextField(
        null=True,
        blank=True,
        help_text="Additional remarks or analyst notes"
    )

    # Owner of the analysis (authenticated user)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='startup_analyses'
    )
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Startup Analysis"
        verbose_name_plural = "Startup Analyses"
    
    def __str__(self):
        return f"{self.company_name} ({self.industry_type}) - {self.get_risk_level_display() or 'Pending'}"
    
    def save(self, *args, **kwargs):
        """
        Override save method to automatically calculate derived fields.
        """
        if self.predicted_risk is not None:
            self.success_probability = 1 - self.predicted_risk
            if self.predicted_risk <= 0.25:
                self.risk_level = 'low'
            elif self.predicted_risk <= 0.5:
                self.risk_level = 'medium'
            elif self.predicted_risk <= 0.75:
                self.risk_level = 'high'
            else:
                self.risk_level = 'very_high'
        super().save(*args, **kwargs)
    
    @property
    def risk_percentage(self):
        if self.predicted_risk is not None:
            return round(self.predicted_risk * 100, 1)
        return None
    
    @property
    def success_percentage(self):
        if self.success_probability is not None:
            return round(self.success_probability * 100, 1)
        return None
    
    @property
    def funding_display(self):
        if self.funding_amount >= 1000000:
            return f"₹{self.funding_amount / 1000000:.1f}M"
        elif self.funding_amount >= 1000:
            return f"₹{self.funding_amount / 1000:.0f}K"
        return f"₹{self.funding_amount:.0f}"
    
    @property
    def market_size_display(self):
        if self.market_size >= 1000:
            return f"₹{self.market_size / 1000:.1f}B"
        return f"₹{self.market_size:.0f}M"
    
    def get_risk_color(self):
        risk_colors = {
            'low': '#28a745',
            'medium': '#ffc107',
            'high': '#fd7e14',
            'very_high': '#dc3545'
        }
        return risk_colors.get(self.risk_level, '#6c757d')


class PredictionHistory(models.Model):
    """
    Model to track prediction history and model performance.
    """
    startup_analysis = models.ForeignKey(
        StartupAnalysis,
        on_delete=models.CASCADE,
        related_name='prediction_history'
    )
    
    model_version = models.CharField(
        max_length=50,
        default='v1.0',
        help_text="Version of the ML model used"
    )
    
    prediction_confidence = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(1)],
        null=True,
        blank=True,
        help_text="Model confidence in the prediction"
    )
    
    feature_importance = models.JSONField(
        null=True,
        blank=True,
        help_text="Feature importance scores from the model"
    )

    accuracy_score = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(1)],
        help_text="Accuracy of the model at the time of prediction"
    )

    processing_time = models.FloatField(
        null=True,
        blank=True,
        help_text="Time taken for prediction in seconds"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Prediction History"
        verbose_name_plural = "Prediction Histories"
    
    def __str__(self):
        return f"{self.startup_analysis.company_name} - {self.model_version} ({self.created_at.strftime('%Y-%m-%d')})"
