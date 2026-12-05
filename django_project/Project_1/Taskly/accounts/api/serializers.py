
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework import serializers

from accounts.models import CustomUser



# USER REGISTRATION SERIALIZER

class RegistrationSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True
    )

    confirm_password = serializers.CharField(
        write_only=True
    )

    class Meta:

        model = CustomUser

        fields = [
            'id',
            'username',
            'email',
            'mobile_number',
            'age',
            'profile_photo',
            'password',
            'confirm_password',
            'role',
        ]

        read_only_fields = [
            'id',
            'role',
        ]

        extra_kwargs = {
            'profile_photo': {
                'required': False,
                'allow_null': True,
            }
        }

    def validate_username(self, value):

        if CustomUser.objects.filter(
            username__iexact=value
        ).exists():

            raise serializers.ValidationError(
                'This username already exists.'
            )

        return value

    def validate_email(self, value):

        value = value.strip().lower()

        if CustomUser.objects.filter(
            email__iexact=value
        ).exists():

            raise serializers.ValidationError(
                'This email already exists.'
            )

        return value

    def validate_mobile_number(self, value):

        if CustomUser.objects.filter(
            mobile_number=value
        ).exists():

            raise serializers.ValidationError(
                'This mobile number already exists.'
            )

        return value

    def validate_profile_photo(self, value):

        if value and value.size > 5 * 1024 * 1024:

            raise serializers.ValidationError(
                'Profile photo must be smaller than 5 MB.'
            )

        return value

    def validate(self, attrs):

        if attrs['password'] != attrs['confirm_password']:

            raise serializers.ValidationError({
                'confirm_password': 'Passwords do not match.'
            })

        try:
            validate_password(attrs['password'])

        except DjangoValidationError as error:

            raise serializers.ValidationError({
                'password': error.messages
            })

        return attrs

    def create(self, validated_data):

        password = validated_data.pop('password')

        validated_data.pop('confirm_password')

        # Public registration always creates a normal User
        validated_data['role'] = CustomUser.Role.USER

        validated_data['is_staff'] = False

        validated_data['is_superuser'] = False

        return CustomUser.objects.create_user(
            password=password,
            **validated_data
        )



# USER PROFILE SERIALIZER


class UserSerializer(serializers.ModelSerializer):

    class Meta:

        model = CustomUser

        fields = [
            'id',
            'username',
            'email',
            'mobile_number',
            'age',
            'profile_photo',
            'role',
            'is_active',
            'date_joined',
        ]

        read_only_fields = fields



# LOGIN SERIALIZER

class LoginSerializer(serializers.Serializer):

    identifier = serializers.CharField()

    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False
    )

    def validate(self, attrs):

        identifier = attrs['identifier'].strip()

        user = authenticate(
            request=self.context.get('request'),
            username=identifier,
            password=attrs['password']
        )

        if user is None:

            raise serializers.ValidationError(
                'Invalid username/email or password.'
            )

        attrs['user'] = user

        return attrs


class ProfileSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        validators=[]
    )

    email = serializers.EmailField(
        validators=[]
    )

    mobile_number = serializers.CharField(
        validators=[]
    )

    profile_photo = serializers.ImageField(
        required=False,
        allow_null=True
    )

    class Meta:

        model = CustomUser

        fields = [
            'id',
            'username',
            'email',
            'mobile_number',
            'age',
            'profile_photo',
            'role',
            'date_joined',
        ]

        read_only_fields = [
            'id',
            'role',
            'date_joined',
        ]

    def validate_username(self, value):

        existing = CustomUser.objects.filter(
            username__iexact=value
        ).exclude(
            pk=self.instance.pk
        )

        if existing.exists():

            raise serializers.ValidationError(
                'Username already exists.'
            )

        return value

    def validate_email(self, value):

        value = value.strip().lower()

        existing = CustomUser.objects.filter(
            email__iexact=value
        ).exclude(
            pk=self.instance.pk
        )

        if existing.exists():

            raise serializers.ValidationError(
                'Email already exists.'
            )

        return value

    def validate_mobile_number(self, value):

        existing = CustomUser.objects.filter(
            mobile_number=value
        ).exclude(
            pk=self.instance.pk
        )

        if existing.exists():

            raise serializers.ValidationError(
                'Mobile number already exists.'
            )

        return value

    def validate_profile_photo(self, value):

        if value and value.size > 5 * 1024 * 1024:

            raise serializers.ValidationError(
                'Profile photo must be smaller than 5 MB.'
            )

        return value
