from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login,logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from .forms import RegistrationForm
from .models import User,LoginActivity


# Create your views here.

def get_client_ip(request):
    return request.META.get('REMOTE_ADDR')

def home(request):
    Users = User.objects.all()

    return render(request,'students/home.html',{
        'users':Users
    })

def add_user(request):

    if request.method=='POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        age = request.POST.get('age')

        User.objects.create(
            name=name,
            email=email,
            age=age
        )
        return redirect('home')

    return render(request,'students/add_user.html')

def delete_user(request,id):
    user = get_object_or_404(User,id=id)

    if request.method == 'POST':
        user.delete()
    return redirect('home')

def register(request):

    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()

            LoginActivity.objects.create(
                user=user,
                activity = 'REGISTER',
                ip_address = get_client_ip(request)
            )

            login(request, user)

            LoginActivity.objects.create(
                user=user,
                activity = 'LOGIN',
                ip_address = get_client_ip(request)
            )

            return redirect('home')

    else:
        form = RegistrationForm()

    return render(request, 'students/register.html', {
        'form': form
    })



def user_login(request):

    if request.method == 'POST':
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():
            user = form.get_user()

            LoginActivity.objects.create(
                user=user,
                activity = 'LOGIN',
                ip_address = get_client_ip(request)
            )

            login(request, user)
            return redirect('home')

    else:
        form = AuthenticationForm(request)

    return render(request, 'students/login.html', {
        'form': form
    })


@login_required(login_url='login')
def home(request):

    return render(request, 'students/dashboard.html')



@login_required(login_url='login')
def user_logout(request):

    if request.method == 'POST':
        
        current_user = request.user

        LoginActivity.objects.create(
            user = current_user,
            activity = 'LOGOUT',
            ip_address = get_client_ip(request)
        )

        logout(request)

    return redirect('login')


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

from .serializers import JWTLoginSerializer
from .models import LoginActivity


# JWT LOGIN API
class JWTLoginView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = JWTLoginSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        user = serializer.validated_data['user']

        # Create JWT tokens
        refresh = RefreshToken.for_user(user)

        # Log activity
        LoginActivity.objects.create(
            user=user,
            activity='LOGIN',
            ip_address=request.META.get('REMOTE_ADDR')
        )

        return Response({
            'message': 'Login successful',
            'username': user.username,
            'email': user.email,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }, status=status.HTTP_200_OK)


# JWT LOGOUT API
class JWTLogoutView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        refresh_token = request.data.get('refresh')

        if not refresh_token:
            return Response({
                'error': 'Refresh token is required.'
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            token = RefreshToken(refresh_token)
            token.blacklist()

        except TokenError:
            return Response({
                'error': 'Invalid or expired refresh token.'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Log logout
        LoginActivity.objects.create(
            user=request.user,
            activity='LOGOUT',
            ip_address=request.META.get('REMOTE_ADDR')
        )

        return Response({
            'message': 'Logout successful. Refresh token revoked.'
        }, status=status.HTTP_200_OK)


# PROTECTED API EXAMPLE
class ProtectedProfileView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        return Response({
            'message': 'JWT authentication successful!',
            'user_id': request.user.id,
            'username': request.user.username,
            'email': request.user.email,
        })
