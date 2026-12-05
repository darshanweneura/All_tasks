
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.validators import validate_email
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


class JWTLoginSerializer(serializers.Serializer):

    identifier = serializers.CharField(
        max_length=254,
        trim_whitespace=True
    )

    password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'}
    )

    def validate(self, attrs):

        identifier = attrs.get('identifier')
        password = attrs.get('password')

        # Validate whether input is email or username
        if '@' in identifier:

            try:
                validate_email(identifier)
            except DjangoValidationError:
                raise serializers.ValidationError({
                    'identifier': 'Enter a valid email address.'
                })

            user = User.objects.filter(
                email__iexact=identifier
            ).first()

            if not user:
                raise serializers.ValidationError({
                    'identifier': 'No account exists with this email.'
                })

        else:

            if len(identifier) < 3:
                raise serializers.ValidationError({
                    'identifier': 'Username must be at least 3 characters.'
                })

            user = User.objects.filter(
                username__iexact=identifier
            ).first()

            if not user:
                raise serializers.ValidationError({
                    'identifier': 'Username does not exist.'
                })

        # Validate password
        if not user.check_password(password):
            raise serializers.ValidationError({
                'password': 'Incorrect password.'
            })

        if not user.is_active:
            raise serializers.ValidationError({
                'identifier': 'This account is inactive.'
            })

        attrs['user'] = user
        return attrs


class JWTLoginResponseSerializer(serializers.Serializer):

    def create(self, validated_data):

        user = validated_data['user']

        refresh = RefreshToken.for_user(user)

        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
            }
        }
