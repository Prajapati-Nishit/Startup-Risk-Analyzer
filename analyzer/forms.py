"""
Django forms for startup risk analysis input.
"""

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from django.core.validators import MinValueValidator, MaxValueValidator
from .models import StartupAnalysis


class StartupAnalysisForm(forms.ModelForm):
    """
    Form for collecting startup information for risk analysis.
    """
    
    class Meta:
        model = StartupAnalysis
        fields = [
            'company_name',
            'funding_amount',
            'team_size',
            'industry_type',
            'market_size',
            'founder_experience',
            'product_stage',
            'monthly_revenue',
            'customer_count',
            'burn_rate'
        ]
        
        widgets = {
            'company_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your startup name',
                'required': True
            }),
            'funding_amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Total funding in INR (e.g., 100000)',
                'min': '0',
                'step': '1000'
            }),
            'team_size': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Number of team members',
                'min': '1',
                'max': '1000'
            }),
            'industry_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'market_size': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Target market size in millions INR',
                'min': '0',
                'step': '0.1'
            }),
            'founder_experience': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Years of relevant experience',
                'min': '0',
                'max': '50'
            }),
            'product_stage': forms.Select(attrs={
                'class': 'form-select'
            }),
            'monthly_revenue': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Current monthly revenue in INR',
                'min': '0',
                'step': '100'
            }),
            'customer_count': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Number of active customers',
                'min': '0'
            }),
            'burn_rate': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Monthly expenses in INR',
                'min': '0',
                'step': '100'
            })
        }
        
        labels = {
            'company_name': 'Company Name',
            'funding_amount': 'Total Funding (₹)',
            'team_size': 'Team Size',
            'industry_type': 'Industry',
            'market_size': 'Market Size (₹ Millions)',
            'founder_experience': 'Founder Experience (Years)',
            'product_stage': 'Product Stage',
            'monthly_revenue': 'Monthly Revenue (₹)',
            'customer_count': 'Customer Count',
            'burn_rate': 'Monthly Burn Rate (₹)'
        }
        
        help_texts = {
            'company_name': 'The name of your startup company',
            'funding_amount': 'Total amount of funding raised to date',
            'team_size': 'Current number of full-time team members',
            'industry_type': 'Primary industry sector your startup operates in',
            'market_size': 'Size of your target market in millions of dollars',
            'founder_experience': 'Combined years of relevant industry experience of founding team',
            'product_stage': 'Current stage of your product development',
            'monthly_revenue': 'Current monthly recurring revenue (enter 0 if pre-revenue)',
            'customer_count': 'Number of active paying customers',
            'burn_rate': 'Monthly operating expenses and cash outflow'
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Add Bootstrap classes
        for field_name, field in self.fields.items():
            # Only set if not already styled above
            if isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = field.widget.attrs.get('class', '') + ' form-control'
            
            # Add required attribute for required fields
            if field.required:
                field.widget.attrs['required'] = True
    
    # --- Validation methods (unchanged) ---
    def clean_funding_amount(self):
        funding = self.cleaned_data.get('funding_amount')
        if funding is not None and funding < 0:
            raise forms.ValidationError("Funding amount cannot be negative.")
        return funding
    
    def clean_team_size(self):
        team_size = self.cleaned_data.get('team_size')
        if team_size is not None and team_size < 1:
            raise forms.ValidationError("Team size must be at least 1.")
        if team_size is not None and team_size > 1000:
            raise forms.ValidationError("Team size seems unrealistic. Please enter a valid number.")
        return team_size
    
    def clean_market_size(self):
        market_size = self.cleaned_data.get('market_size')
        if market_size is not None and market_size < 0:
            raise forms.ValidationError("Market size cannot be negative.")
        return market_size
    
    def clean_founder_experience(self):
        experience = self.cleaned_data.get('founder_experience')
        if experience is not None and experience < 0:
            raise forms.ValidationError("Experience cannot be negative.")
        if experience is not None and experience > 50:
            raise forms.ValidationError("Experience seems unrealistic. Please enter a valid number.")
        return experience
    
    def clean_monthly_revenue(self):
        revenue = self.cleaned_data.get('monthly_revenue')
        if revenue is not None and revenue < 0:
            raise forms.ValidationError("Revenue cannot be negative.")
        return revenue
    
    def clean_customer_count(self):
        customers = self.cleaned_data.get('customer_count')
        if customers is not None and customers < 0:
            raise forms.ValidationError("Customer count cannot be negative.")
        return customers
    
    def clean_burn_rate(self):
        burn_rate = self.cleaned_data.get('burn_rate')
        if burn_rate is not None and burn_rate < 0:
            raise forms.ValidationError("Burn rate cannot be negative.")
        return burn_rate
    
    def clean(self):
        cleaned_data = super().clean()
        monthly_revenue = cleaned_data.get('monthly_revenue', 0)
        customer_count = cleaned_data.get('customer_count', 0)
        product_stage = cleaned_data.get('product_stage')
        
        if monthly_revenue > 0 and customer_count == 0:
            raise forms.ValidationError(
                "If you have monthly revenue, you should have at least some customers."
            )
        
        if product_stage in ['idea', 'prototype'] and monthly_revenue > 0:
            self.add_error('monthly_revenue', 
                          "Revenue is unusual for idea/prototype stage. Please verify.")
        
        return cleaned_data


class QuickAnalysisForm(forms.Form):
    """
    Simplified form for quick startup risk analysis.
    """
    
    company_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Your startup name'
        }),
        label='Company Name'
    )
    
    funding_amount = forms.FloatField(
        validators=[MinValueValidator(0)],
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '100000',
            'step': '1000'
        }),
        label='Funding Amount (₹)'
    )
    
    team_size = forms.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(1000)],
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '5'
        }),
        label='Team Size'
    )
    
    industry_type = forms.ChoiceField(
        choices=StartupAnalysis.INDUSTRY_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-select'
        }),
        label='Industry'
    )
    
    product_stage = forms.ChoiceField(
        choices=StartupAnalysis.PRODUCT_STAGE_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-select'
        }),
        label='Product Stage'
    )
    
    founder_experience = forms.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(50)],
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '5'
        }),
        label='Founder Experience (Years)'
    )


class FilterForm(forms.Form):
    """
    Form for filtering startup analysis history.
    """
    
    industry = forms.ChoiceField(
        choices=[('', 'All Industries')] + StartupAnalysis.INDUSTRY_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    risk_level = forms.ChoiceField(
        choices=[('', 'All Risk Levels')] + StartupAnalysis.RISK_LEVEL_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    product_stage = forms.ChoiceField(
        choices=[('', 'All Stages')] + StartupAnalysis.PRODUCT_STAGE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )


class SignupForm(forms.ModelForm):
    """
    User signup form using email and password.
    """
    email = forms.EmailField(widget=forms.EmailInput(attrs={
        'class': 'form-control',
        'placeholder': 'you@example.com',
    }))
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Enter password',
    }))
    password2 = forms.CharField(label='Confirm Password', widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Confirm password',
    }))

    username = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Choose a username (optional)'
    }))

    class Meta:
        model = User
        fields = ['username', 'email']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password1')
        p2 = cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Passwords do not match.')
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if not user.username:
            user.username = self.cleaned_data['email']
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
        return user


class EmailAuthenticationForm(AuthenticationForm):
    """
    Login form that labels username as email for UX clarity.
    """
    username = forms.EmailField(label='Email', widget=forms.EmailInput(attrs={
        'class': 'form-control',
        'placeholder': 'you@example.com',
        'autofocus': True,
    }))
    password = forms.CharField(label='Password', strip=False, widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Your password',
    }))


class EmailOrUsernameLoginForm(forms.Form):
    """
    Simple login form that accepts either email or username.
    """
    identifier = forms.CharField(label='Email or Username', widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'you@example.com or username',
        'autofocus': True,
    }))
    password = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Your password',
    }))


class SimplePasswordResetForm(forms.Form):
    """
    Simple in-app password reset: identify user and set a new password.
    """
    identifier = forms.CharField(label='Email or Username', widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'you@example.com or username',
        'autofocus': True,
    }))
    password1 = forms.CharField(label='New password', widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Enter new password',
    }))
    password2 = forms.CharField(label='Confirm new password', widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Confirm new password',
    }))

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1')
        p2 = cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Passwords do not match.')
        return cleaned
