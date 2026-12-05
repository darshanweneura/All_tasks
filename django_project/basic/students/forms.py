from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from students.models import Profile

class RegistrationForm(UserCreationForm):
    
    full_name = forms.CharField(
        max_length=150,
        label="Full Name",
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter your full name'
        })
    )
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': 'Enter your email'
        })
    )

    phone = forms.CharField(
        max_length=10,
        min_length=10,
        validators=[
            RegexValidator(
                regex=r'^[0-9]{10}$',
                message='Enter exactly 10 digits.'
            )
        ],
        widget=forms.TextInput(attrs={
            'placeholder': '10-digit phone number',
            'maxlength': '10',
            'inputmode': 'numeric'
        })
    )

    age = forms.IntegerField(
        min_value=1,
        max_value=120,
        widget=forms.NumberInput(attrs={
            'placeholder': 'Enter your age'
        })
    )

    image = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'accept': 'image/*'
        })
    )

    class Meta:
        model = User
        fields = [
            'username',
            'full_name',
            'email',
            'phone',
            'age',
            'image',
            'password1',
            'password2'
        ]


        widgets = {
            'username': forms.TextInput(attrs={
                'placeholder': 'Enter your username'
            }),
        }

    def clean_email(self):
        email = self.cleaned_data['email']

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'This email is already registered.'
            )

        return email
   
    def clean_phone(self):
        phone = self.cleaned_data['phone']

        if Profile.objects.filter(phone=phone).exists():
            raise forms.ValidationError(
                'This phone number is already registered.'
            )

        return phone

class LoginForm(forms.Form):
    identifier = forms.CharField(
        label="Username or Email",
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter username or email'
        })
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Enter password'
        })
    )
