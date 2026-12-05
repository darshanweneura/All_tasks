
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from django.contrib.auth import authenticate, get_user_model
from .models import CustomUser, mobile_validator

class CustomUserCreationForm(UserCreationForm):

    profile_photo = forms.ImageField(
        required=False,
        widget=forms.ClearableFileInput(attrs={
            'accept': 'image/*',
        })
    )

    class Meta:
        model = CustomUser

        fields = (
            'username',
            'email',
            'mobile_number',
            'age',
            'profile_photo',
        )

        widgets = {
            'username': forms.TextInput(attrs={
                'placeholder': 'Enter username',
                'autocomplete': 'username',
            }),

            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter email address',
                'autocomplete': 'email',
            }),

            'mobile_number': forms.TextInput(attrs={
                'placeholder': 'Enter mobile number',
            }),

            'age': forms.NumberInput(attrs={
                'placeholder': 'Enter your age',
                'min': 1,
                'max': 120,
            }),
        }

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if CustomUser.objects.filter(email__iexact=email).exists():
            raise ValidationError(
                "An account with this email already exists."
            )

        return email

    def clean_profile_photo(self):
        photo = self.cleaned_data.get('profile_photo')

        if photo and photo.size > 5 * 1024 * 1024:
            raise ValidationError(
                "Profile photo must be smaller than 5 MB."
            )

        return photo

    def save(self, commit=True):
        user = super().save(commit=False)

        user.email = self.cleaned_data['email']
        user.role = CustomUser.Role.USER

        user.is_staff = False
        user.is_superuser = False

        if commit:
            user.save()
            self.save_m2m()

        return user


class LoginForm(forms.Form):

    identifier = forms.CharField(
        label='Username or Email',
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter username or email',
            'autocomplete': 'username',
        })
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Enter password',
            'autocomplete': 'current-password',
        })
    )

    def __init__(self, *args, request=None, **kwargs):
        self.request = request
        self.user = None
        super().__init__(*args, **kwargs)

    def clean(self):

        cleaned_data = super().clean()

        identifier = cleaned_data.get('identifier')
        password = cleaned_data.get('password')

        if identifier and password:

            self.user = authenticate(
                self.request,
                username=identifier,
                password=password
            )

            if self.user is None:
                raise forms.ValidationError(
                    'Invalid username/email or password.'
                )

        return cleaned_data


class PasswordRecoveryVerificationForm(forms.Form):

    email = forms.EmailField(
        label="Registered Email",
        widget=forms.EmailInput(attrs={
            'placeholder': 'Enter registered email'
        })
    )

    mobile_number = forms.CharField(
        label="Registered Mobile Number",
        max_length=16,
        validators=[mobile_validator],
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter registered mobile number'
        })
    )

    def clean_email(self):
        return self.cleaned_data['email'].strip().lower()

    def clean_mobile_number(self):
        return self.cleaned_data['mobile_number'].strip()

User = get_user_model()


class ProfileUpdateForm(forms.ModelForm):

    class Meta:

        model = User

        fields = [
            'username',
            'email',
            'mobile_number',
            'age',
            'profile_photo',
        ]

        widgets = {

            'username': forms.TextInput(attrs={
                'placeholder': 'Enter username'
            }),

            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter email'
            }),

            'mobile_number': forms.TextInput(attrs={
                'placeholder': 'Enter mobile number'
            }),

            'age': forms.NumberInput(attrs={
                'min': 1,
                'max': 120
            }),

        }

    def clean_username(self):

        username = self.cleaned_data['username'].strip()

        existing = User.objects.filter(
            username__iexact=username
        ).exclude(
            pk=self.instance.pk
        )

        if existing.exists():

            raise forms.ValidationError(
                'This username is already taken.'
            )

        return username

    def clean_email(self):

        email = self.cleaned_data['email'].strip().lower()

        existing = User.objects.filter(
            email__iexact=email
        ).exclude(
            pk=self.instance.pk
        )

        if existing.exists():

            raise forms.ValidationError(
                'This email is already registered.'
            )

        return email

    def clean_mobile_number(self):

        mobile = self.cleaned_data['mobile_number'].strip()

        existing = User.objects.filter(
            mobile_number=mobile
        ).exclude(
            pk=self.instance.pk
        )

        if existing.exists():

            raise forms.ValidationError(
                'This mobile number is already registered.'
            )

        return mobile

    def clean_profile_photo(self):

        photo = self.cleaned_data.get('profile_photo')

        if photo and photo.size > 5 * 1024 * 1024:

            raise forms.ValidationError(
                'Profile photo must be smaller than 5 MB.'
            )

        return photo
