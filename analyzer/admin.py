from django.contrib import admin
from rangefilter.filters import DateRangeFilter, NumericRangeFilter
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import StartupAnalysis, PredictionHistory


@admin.register(StartupAnalysis)
class StartupAnalysisAdmin(admin.ModelAdmin):
    list_display = [
        'company_name', 
        'industry_type',
        'product_stage',
        'funding_display_admin',
        'team_size', 
        'risk_level_display',
        'predicted_risk_display',
        'created_at'
    ]
    list_filter = [
        'industry_type', 
        'product_stage', 
        'risk_level',
        ('created_at', DateRangeFilter),
        ('predicted_risk', NumericRangeFilter),   # ✅ FIXED
        ('funding_amount', NumericRangeFilter)    # ✅ FIXED
    ]
    search_fields = ['company_name', 'industry_type']
    readonly_fields = [
        'predicted_risk', 
        'success_probability',
        'risk_level',
        'created_at', 
        'updated_at',
        'risk_percentage_display',
        'success_percentage_display',
        'chart_preview'
    ]
    ordering = ['-created_at']
    
    fieldsets = (
        ('Company Information', {
            'fields': ('company_name', 'industry_type', 'product_stage')
        }),
        ('Financial Metrics', {
            'fields': ('funding_amount', 'monthly_revenue', 'burn_rate'),
            'classes': ('collapse',)
        }),
        ('Team & Market', {
            'fields': ('team_size', 'founder_experience', 'market_size', 'customer_count'),
            'classes': ('collapse',)
        }),
        ('Prediction Results', {
            'fields': (
                'predicted_risk', 
                'risk_level',
                'success_probability',
                'risk_percentage_display',
                'success_percentage_display'
            ),
            'classes': ('collapse',)
        }),
        ('Visualization', {
            'fields': ('chart_preview',),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    actions = ['export_to_csv', 'recalculate_risk']
    
    def funding_display_admin(self, obj):
        """Display formatted funding amount."""
        return obj.funding_display
    funding_display_admin.short_description = 'Funding'
    funding_display_admin.admin_order_field = 'funding_amount'
    
    def risk_level_display(self, obj):
        """Display risk level with color coding."""
        if obj.risk_level:
            colors = {
                'low': '#28a745',
                'medium': '#ffc107', 
                'high': '#fd7e14',
                'very_high': '#dc3545'
            }
            color = colors.get(obj.risk_level, '#6c757d')
            return format_html(
                '<span style="color: {}; font-weight: bold;">{}</span>',
                color,
                obj.get_risk_level_display()
            )
        return '-'
    risk_level_display.short_description = 'Risk Level'
    risk_level_display.admin_order_field = 'risk_level'
    
    def predicted_risk_display(self, obj):
        """Display predicted risk as percentage."""
        if obj.predicted_risk is not None:
            return f"{obj.risk_percentage}%"
        return '-'
    predicted_risk_display.short_description = 'Risk %'
    predicted_risk_display.admin_order_field = 'predicted_risk'
    
    def risk_percentage_display(self, obj):
        """Display risk percentage with visual indicator."""
        if obj.predicted_risk is not None:
            return format_html(
                '<div style="width: 100px; background: #e9ecef; border-radius: 10px; overflow: hidden;">'
                '<div style="width: {}%; background: {}; height: 20px; display: flex; align-items: center; justify-content: center; color: white; font-size: 12px; font-weight: bold;">'
                '{}%'
                '</div></div>',
                obj.risk_percentage,
                obj.get_risk_color(),
                obj.risk_percentage
            )
        return '-'
    risk_percentage_display.short_description = 'Risk Visualization'
    
    def success_percentage_display(self, obj):
        """Display success percentage."""
        if obj.success_probability is not None:
            return f"{obj.success_percentage}%"
        return '-'
    success_percentage_display.short_description = 'Success %'
    
    def chart_preview(self, obj):
        """Display chart preview if available."""
        if obj.chart_image:
            return format_html(
                '<img src="/media/{}" style="max-width: 300px; max-height: 200px;" />',
                obj.chart_image
            )
        return 'No chart available'
    chart_preview.short_description = 'Chart Preview'
    
    def export_to_csv(self, request, queryset):
        """Export selected analyses to CSV."""
        import csv
        from django.http import HttpResponse
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="startup_analyses.csv"'
        
        writer = csv.writer(response)
        writer.writerow([
            'Company Name', 'Industry', 'Product Stage', 'Funding Amount',
            'Team Size', 'Founder Experience', 'Market Size', 'Monthly Revenue',
            'Customer Count', 'Burn Rate', 'Risk Level', 'Risk Percentage',
            'Success Percentage', 'Created At'
        ])
        
        for analysis in queryset:
            writer.writerow([
                analysis.company_name,
                analysis.get_industry_type_display(),
                analysis.get_product_stage_display(),
                analysis.funding_amount,
                analysis.team_size,
                analysis.founder_experience,
                analysis.market_size,
                analysis.monthly_revenue,
                analysis.customer_count,
                analysis.burn_rate,
                analysis.get_risk_level_display(),
                analysis.risk_percentage,
                analysis.success_percentage,
                analysis.created_at.strftime('%Y-%m-%d %H:%M:%S')
            ])
        
        return response
    export_to_csv.short_description = "Export selected analyses to CSV"
    
    def recalculate_risk(self, request, queryset):
        """Recalculate risk for selected analyses."""
        from analyzer.utils import get_prediction_manager
        
        updated_count = 0
        prediction_manager = get_prediction_manager()
        
        for analysis in queryset:
            try:
                # Prepare startup data
                startup_data = {
                    'funding_amount': analysis.funding_amount,
                    'team_size': analysis.team_size,
                    'industry_type': analysis.industry_type,
                    'market_size': analysis.market_size,
                    'founder_experience': analysis.founder_experience,
                    'product_stage': analysis.product_stage,
                    'monthly_revenue': analysis.monthly_revenue,
                    'customer_count': analysis.customer_count,
                    'burn_rate': analysis.burn_rate
                }
                
                # Get new prediction
                prediction_result = prediction_manager.predict_startup_risk(startup_data, use_cache=False)
                
                if 'error' not in prediction_result:
                    analysis.predicted_risk = prediction_result['risk_score']
                    analysis.success_probability = prediction_result['success_probability']
                    analysis.save()
                    updated_count += 1
                    
            except Exception as e:
                self.message_user(request, f"Error updating {analysis.company_name}: {str(e)}", level='ERROR')
        
        self.message_user(request, f"Successfully updated {updated_count} analyses.")
    recalculate_risk.short_description = "Recalculate risk for selected analyses"


@admin.register(PredictionHistory)
class PredictionHistoryAdmin(admin.ModelAdmin):
    list_display = [
        'startup_analysis',
        'model_version',
        'prediction_confidence_display',
        'created_at'
    ]
    list_filter = [
        'model_version',
        ('created_at', DateRangeFilter),
        ('prediction_confidence', NumericRangeFilter)   # ✅ FIXED
    ]
    search_fields = ['startup_analysis__company_name']
    readonly_fields = ['created_at', 'feature_importance_display']
    ordering = ['-created_at']
    
    def prediction_confidence_display(self, obj):
        """Display prediction confidence as percentage."""
        if obj.prediction_confidence is not None:
            confidence_percent = obj.prediction_confidence * 100
            return format_html(
                '<div style="width: 80px; background: #e9ecef; border-radius: 10px; overflow: hidden;">'
                '<div style="width: {}%; background: #007bff; height: 15px; display: flex; align-items: center; justify-content: center; color: white; font-size: 10px;">'
                '{}%'
                '</div></div>',
                confidence_percent,
                round(confidence_percent, 1)
            )
        return '-'
    prediction_confidence_display.short_description = 'Confidence'
    
    def feature_importance_display(self, obj):
        """Display feature importance as formatted JSON."""
        if obj.feature_importance:
            import json
            return format_html(
                '<pre style="font-size: 11px; max-height: 200px; overflow-y: auto;">{}</pre>',
                json.dumps(obj.feature_importance, indent=2)
            )
        return 'No feature importance data'
    feature_importance_display.short_description = 'Feature Importance'


# Customize admin site
admin.site.site_header = "Startup Risk Analyzer Admin"
admin.site.site_title = "Startup Risk Analyzer"
admin.site.index_title = "Welcome to Startup Risk Analyzer Administration"
