from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User

class UserSignupForm(UserCreationForm):
    USER_TYPE_CHOICES = [
        ('BUYER', 'Buyer'),
        ('SELLER', 'Seller'),
    ]
    
    # Personal information fields
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    email = forms.EmailField(required=True)
    
    # Birthday fields
    month = forms.IntegerField(min_value=1, max_value=12, required=True)
    day = forms.IntegerField(min_value=1, max_value=31, required=True)
    year = forms.IntegerField(min_value=1900, max_value=2025, required=True)
    
    # User role selection
    user_type = forms.ChoiceField(choices=USER_TYPE_CHOICES, required=True, initial='BUYER')
    
    address = forms.CharField(
        widget=forms.Textarea(attrs={
            'rows': 3, 
            'class': 'form-control',
            'placeholder': 'Enter your address'
        }), 
        required=False
    )
    
    class Meta:
        model = User
        fields = [
            'username', 
            'first_name', 
            'last_name', 
            'email', 
            'password1', 
            'password2',  # for password confirmation
            'month', 
            'day', 
            'year', 
            'user_type',  
            'address'
        ]
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Note: password1 will be the main password field
        self.fields['password1'].widget = forms.PasswordInput(attrs={
            'class': 'form-control',
            'id': 'userPassword',
            'placeholder': 'Enter your password'
        })
        self.fields['password2'].widget = forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm your password'
        })
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.birth_month = self.cleaned_data['month']
        user.birth_day = self.cleaned_data['day']
        user.birth_year = self.cleaned_data['year']
        
        if commit:
            user.save()
        return user


class UserLoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)