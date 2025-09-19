"""
Django views for startup risk analysis.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, Http404
from django.core.paginator import Paginator
from django.db.models import Q, Avg, Count
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from datetime import datetime, timedelta
import json
import os

from .models import StartupAnalysis, PredictionHistory
from .forms import StartupAnalysisForm, QuickAnalysisForm, FilterForm, SignupForm, EmailOrUsernameLoginForm, SimplePasswordResetForm
from ml_model.predictor import get_predictor





def analysis_detail(request, pk):
    record = get_object_or_404(AnalysisRecord, pk=pk)
    return render(request, 'analysis_detail.html', {'record': record})

def home(request):
    """
    Home page with startup analysis form.
    """
    if request.method == 'POST':
        form = StartupAnalysisForm(request.POST)
        if form.is_valid():
            # Save form data to session for analysis
            startup_data = form.cleaned_data
            request.session['startup_data'] = startup_data
            request.session['startup_data']['industry_type'] = startup_data['industry_type']
            request.session['startup_data']['product_stage'] = startup_data['product_stage']
            
            return redirect('analyzer:analyze')
    else:
        form = StartupAnalysisForm()
    
    # Get user-scoped statistics for the homepage
    base_qs = StartupAnalysis.objects.all()
    if request.user.is_authenticated:
        base_qs = base_qs.filter(owner=request.user)
    else:
        # For anonymous users, do not expose global stats
        base_qs = base_qs.none()

    stats = {
        'total_analyses': base_qs.count(),
        'avg_risk': base_qs.filter(
            predicted_risk__isnull=False
        ).aggregate(avg_risk=Avg('predicted_risk'))['avg_risk'],
        'recent_analyses': base_qs.filter(
            created_at__gte=timezone.now() - timedelta(days=30)
        ).count()
    }
    
    # Format average risk as percentage
    if stats['avg_risk']:
        stats['avg_risk_percent'] = round(stats['avg_risk'] * 100, 1)
    else:
        stats['avg_risk_percent'] = None
    
    context = {
        'form': form,
        'stats': stats,
        'page_title': 'Startup Risk Analyzer'
    }
    
    return render(request, 'analyzer/home.html', context)


def analyze_startup(request):
    """
    Analyze startup risk using ML model.
    """
    # Get startup data from session
    startup_data = request.session.get('startup_data')
    if not startup_data:
        messages.error(request, 'No startup data found. Please fill out the form first.')
        return redirect('analyzer:home')
    
    try:
        # Get predictor instance
        predictor = get_predictor()
        
        # Make prediction
        prediction_result = predictor.predict_risk(startup_data)
        
        if 'error' in prediction_result:
            messages.error(request, f"Prediction failed: {prediction_result['error']}")
            return redirect('analyzer:home')
        
        # Create StartupAnalysis instance
        analysis = StartupAnalysis()
        
        # Set form data
        for field, value in startup_data.items():
            if hasattr(analysis, field):
                setattr(analysis, field, value)
        
        # Set prediction results
        analysis.predicted_risk = prediction_result['risk_score']
        analysis.success_probability = prediction_result['success_probability']
        analysis.risk_level = prediction_result['risk_level']
        
        # Assign owner if authenticated
        if request.user.is_authenticated:
            analysis.owner = request.user

        # Save to database
        analysis.save()
        
        # Create prediction history record
        PredictionHistory.objects.create(
            startup_analysis=analysis,
            model_version=prediction_result.get('model_version', 'v1.0'),
            prediction_confidence=0.85,  # Default confidence
            feature_importance=prediction_result.get('feature_importance')
        )
        
        # Generate visualization
        chart_path = generate_analysis_chart(analysis, prediction_result)
        if chart_path:
            analysis.chart_image = chart_path
            analysis.save()
        
        # Store analysis ID in session for results page
        request.session['analysis_id'] = analysis.id
        request.session['prediction_result'] = prediction_result
        
        messages.success(request, 'Analysis completed successfully!')
        return redirect('analyzer:results')
        
    except Exception as e:
        messages.error(request, f'An error occurred during analysis: {str(e)}')
        return redirect('analyzer:home')


def results(request):
    """
    Display analysis results.
    """
    analysis_id = request.session.get('analysis_id')
    prediction_result = request.session.get('prediction_result')
    
    if not analysis_id:
        messages.error(request, 'No analysis results found.')
        return redirect('analyzer:home')
    
    try:
        analysis = get_object_or_404(StartupAnalysis, id=analysis_id)
        
        # Get prediction history
        prediction_history = PredictionHistory.objects.filter(
            startup_analysis=analysis
        ).first()
        
        # Prepare context
        context = {
            'analysis': analysis,
            'prediction_result': prediction_result,
            'prediction_history': prediction_history,
            'page_title': f'Analysis Results - {analysis.company_name}'
        }
        
        # Clear session data
        if 'startup_data' in request.session:
            del request.session['startup_data']
        if 'analysis_id' in request.session:
            del request.session['analysis_id']
        if 'prediction_result' in request.session:
            del request.session['prediction_result']
        
        return render(request, 'analyzer/results.html', context)
        
    except Exception as e:
        messages.error(request, f'Error loading results: {str(e)}')
        return redirect('analyzer:home')


@login_required(login_url='analyzer:login')
def history(request):
    """
    Display analysis history with filtering and pagination.
    """
    # Get all analyses
    analyses = StartupAnalysis.objects.filter(owner=request.user).order_by('-created_at')
    
    # Apply filters
    filter_form = FilterForm(request.GET)
    if filter_form.is_valid():
        industry = filter_form.cleaned_data.get('industry')
        risk_level = filter_form.cleaned_data.get('risk_level')
        product_stage = filter_form.cleaned_data.get('product_stage')
        date_from = filter_form.cleaned_data.get('date_from')
        date_to = filter_form.cleaned_data.get('date_to')

        if industry:
            analyses = analyses.filter(industry_type=industry)

        if risk_level:
            analyses = analyses.filter(risk_level=risk_level)

        if product_stage:
            analyses = analyses.filter(product_stage=product_stage)

        if date_from:
            analyses = analyses.filter(created_at__date__gte=date_from)

        if date_to:
            analyses = analyses.filter(created_at__date__lte=date_to)
    
    # Search functionality
    search_query = request.GET.get('search')
    if search_query:
        analyses = analyses.filter(
            Q(company_name__icontains=search_query) |
            Q(industry_type__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(analyses, 10)  # Show 10 analyses per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Statistics
    stats = {
        'total_count': analyses.count(),
        'risk_distribution': analyses.values('risk_level').annotate(count=Count('risk_level')),
        'industry_distribution': analyses.values('industry_type').annotate(count=Count('industry_type'))[:5]
    }
    
    context = {
        'page_obj': page_obj,
        'filter_form': filter_form,
        'search_query': search_query,
        'stats': stats,
        'page_title': 'Analysis History'
    }
    
    return render(request, 'analyzer/history.html', context)


@login_required(login_url='analyzer:login')
def analysis_detail(request, analysis_id):
    """
    Display detailed view of a specific analysis.
    """
    analysis = get_object_or_404(StartupAnalysis, id=analysis_id, owner=request.user)
    
    # Get prediction history
    prediction_history = PredictionHistory.objects.filter(
        startup_analysis=analysis
    ).order_by('-created_at')
    
    context = {
        'analysis': analysis,
        'prediction_history': prediction_history,
        'page_title': f'Analysis Detail - {analysis.company_name}'
    }
    
    return render(request, 'analyzer/analysis_detail.html', context)


@require_http_methods(["POST"])
def quick_analysis(request):
    """
    Quick analysis API endpoint for AJAX requests.
    """
    try:
        form = QuickAnalysisForm(request.POST)
        if form.is_valid():
            # Prepare data for prediction
            startup_data = form.cleaned_data.copy()
            
            # Add default values for missing fields
            startup_data.update({
                'market_size': 100.0,  # Default market size
                'monthly_revenue': 0.0,
                'customer_count': 0,
                'burn_rate': startup_data['funding_amount'] * 0.1 / 12  # Estimate burn rate
            })
            
            # Get predictor and make prediction
            predictor = get_predictor()
            prediction_result = predictor.predict_risk(startup_data)
            
            if 'error' in prediction_result:
                return JsonResponse({
                    'success': False,
                    'error': prediction_result['error']
                })
            
            return JsonResponse({
                'success': True,
                'risk_score': prediction_result['risk_score'],
                'risk_percentage': prediction_result['risk_percentage'],
                'success_percentage': prediction_result['success_percentage'],
                'risk_level': prediction_result['risk_level'],
                'risk_description': prediction_result['risk_description']
            })
        else:
            return JsonResponse({
                'success': False,
                'errors': form.errors
            })
            
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })


def generate_analysis_chart(analysis, prediction_result):
    """
    Generate visualization chart for analysis results.
    """
    try:
        import matplotlib.pyplot as plt
        import matplotlib
        matplotlib.use('Agg')  # Use non-interactive backend
        
        # Create figure with subplots
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 10))
        fig.suptitle(f'Risk Analysis: {analysis.company_name}', fontsize=16, fontweight='bold')
        
        # 1. Risk vs Success Probability
        categories = ['Risk', 'Success']
        values = [analysis.risk_percentage, analysis.success_percentage]
        colors = ['#dc3545', '#28a745']
        
        ax1.bar(categories, values, color=colors, alpha=0.7)
        ax1.set_ylabel('Percentage (%)')
        ax1.set_title('Risk vs Success Probability')
        ax1.set_ylim(0, 100)
        
        # Add value labels on bars
        for i, v in enumerate(values):
            ax1.text(i, v + 2, f'{v}%', ha='center', fontweight='bold')
        
        # 2. Key Metrics Radar (simplified as bar chart)
        metrics = ['Funding', 'Team Size', 'Experience', 'Market Size']
        # Normalize values to 0-100 scale for visualization
        normalized_values = [
            min(100, analysis.funding_amount / 1000000 * 20),  # Funding in millions
            min(100, analysis.team_size * 5),  # Team size
            min(100, analysis.founder_experience * 4),  # Experience
            min(100, analysis.market_size / 10)  # Market size
        ]
        
        ax2.barh(metrics, normalized_values, color='skyblue', alpha=0.7)
        ax2.set_xlabel('Normalized Score (0-100)')
        ax2.set_title('Key Metrics Overview')
        ax2.set_xlim(0, 100)
        
        # 3. Industry Risk Comparison (mock data)
        industries = ['Technology', 'Healthcare', 'Finance', 'Your Startup']
        industry_risks = [45, 35, 30, analysis.risk_percentage]
        colors = ['lightgray', 'lightgray', 'lightgray', analysis.get_risk_color()]
        
        ax3.bar(industries, industry_risks, color=colors, alpha=0.7)
        ax3.set_ylabel('Risk Percentage (%)')
        ax3.set_title('Industry Risk Comparison')
        ax3.tick_params(axis='x', rotation=45)
        
        # 4. Risk Level Indicator
        risk_levels = ['Low', 'Medium', 'High', 'Very High']
        risk_colors = ['#28a745', '#ffc107', '#fd7e14', '#dc3545']
        current_risk_index = ['low', 'medium', 'high', 'very_high'].index(analysis.risk_level)
        
        # Create a horizontal bar showing risk level
        ax4.barh(range(len(risk_levels)), [25, 25, 25, 25], 
                color=risk_colors, alpha=0.3, height=0.6)
        ax4.barh(current_risk_index, 25, color=risk_colors[current_risk_index], 
                height=0.8, alpha=0.9)
        
        ax4.set_yticks(range(len(risk_levels)))
        ax4.set_yticklabels(risk_levels)
        ax4.set_xlabel('Risk Level')
        ax4.set_title('Current Risk Level')
        ax4.set_xlim(0, 25)
        
        # Add risk level text
        ax4.text(12.5, current_risk_index, 'YOUR STARTUP', 
                ha='center', va='center', fontweight='bold', color='white')
        
        plt.tight_layout()
        
        # Save chart
        chart_dir = 'media/charts'
        os.makedirs(chart_dir, exist_ok=True)
        chart_filename = f'analysis_{analysis.id}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
        chart_path = os.path.join(chart_dir, chart_filename)
        
        plt.savefig(chart_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return f'charts/{chart_filename}'
        
    except Exception as e:
        print(f"Error generating chart: {str(e)}")
        return None


def signup_view(request):
    """
    Handle user registration with email and password.
    """
    if request.user.is_authenticated:
        return redirect('analyzer:home')

    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('analyzer:home')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = SignupForm()

    return render(request, 'analyzer/signup.html', {'form': form, 'page_title': 'Create Account'})


def login_view(request):
    """
    Handle user login using email (username field) and password.
    """
    if request.user.is_authenticated:
        return redirect('analyzer:home')

    if request.method == 'POST':
        form = EmailOrUsernameLoginForm(request.POST)
        if form.is_valid():
            identifier = form.cleaned_data.get('identifier')
            password = form.cleaned_data.get('password')

            # Try direct username auth first
            user = authenticate(request, username=identifier, password=password)

            if user is None:
                # Try email -> username
                from django.contrib.auth.models import User
                try:
                    existing_user = User.objects.get(email__iexact=identifier)
                    user = authenticate(request, username=existing_user.username, password=password)
                except User.DoesNotExist:
                    user = None

            if user is not None:
                login(request, user)
                messages.success(request, 'Logged in successfully!')
                next_url = request.GET.get('next') or 'analyzer:home'
                return redirect(next_url)
            messages.error(request, 'Invalid credentials. Please try again.')
    else:
        form = EmailOrUsernameLoginForm()

    return render(request, 'analyzer/login.html', {'form': form, 'page_title': 'Login'})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('analyzer:login')


def simple_password_reset(request):
    """
    Simple password reset: user enters email/username and new password.
    """
    if request.method == 'POST':
        form = SimplePasswordResetForm(request.POST)
        if form.is_valid():
            identifier = form.cleaned_data['identifier']
            new_password = form.cleaned_data['password1']
            from django.contrib.auth.models import User
            try:
                try:
                    user = User.objects.get(username__iexact=identifier)
                except User.DoesNotExist:
                    user = User.objects.get(email__iexact=identifier)
                user.set_password(new_password)
                user.save()
                messages.success(request, 'Password updated. You can now log in.')
                return redirect('analyzer:login')
            except User.DoesNotExist:
                messages.error(request, 'No user found with that email or username.')
    else:
        form = SimplePasswordResetForm()

    return render(request, 'analyzer/simple_password_reset.html', {'form': form, 'page_title': 'Reset Password'})