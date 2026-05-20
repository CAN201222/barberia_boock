from django.contrib.auth import authenticate
from rest_framework import serializers
import random
import string

from .models import User


def generate_username(first_name, last_name):
    base = f"{first_name.lower()}{last_name.lower()}"
    base = ''.join(c for c in base if c.isalnum())
    random_num = ''.join(random.choices(string.digits, k=4))
    username = f"{base}{random_num}"
    
    if User.objects.filter(username=username).exists():
        username = f"{base}{random.randint(1000, 9999)}"
    
    return username


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'full_name', 'phone', 'role']
        read_only_fields = ['id', 'role']

    def get_full_name(self, obj):
        return obj.get_full_name().strip() or obj.username


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=1)
    confirm_password = serializers.CharField(write_only=True, min_length=1)
    role = serializers.ChoiceField(choices=User.ROLE_CHOICES, default=User.ROLE_CUSTOMER, required=False)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'phone', 'role', 'password', 'confirm_password']
        read_only_fields = ['id']
        extra_kwargs = {
            'password': {'write_only': True},
            'confirm_password': {'write_only': True},
            'username': {'required': False}
        }

    def validate_email(self, value):
        user = getattr(self, 'instance', None)
        if User.objects.filter(email=value).exclude(pk=getattr(user, 'pk', None)).exists():
            raise serializers.ValidationError('Este correo ya está registrado')
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError({'confirm_password': 'Las contraseñas no coinciden'})
        return attrs

    def create(self, validated_data):
        first_name = validated_data.get('first_name', '')
        last_name = validated_data.get('last_name', '')
        role = validated_data.pop('role', User.ROLE_CUSTOMER)

        if not validated_data.get('username'):
            validated_data['username'] = generate_username(first_name, last_name)
        
        validated_data.pop('confirm_password')
        user = User(**validated_data, role=role)
        user.set_password(validated_data['password'])
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        username = attrs.get('username')
        
        if '@' in username:
            try:
                user = User.objects.get(email=username)
                username = user.username
            except User.DoesNotExist:
                raise serializers.ValidationError('Credenciales inválidas.')
        
        user = authenticate(
            request=self.context.get('request'),
            username=username,
            password=attrs.get('password'),
        )
        if not user:
            raise serializers.ValidationError('Credenciales inválidas.')
        if not user.is_active:
            raise serializers.ValidationError('El usuario está inactivo.')
        attrs['user'] = user
        return attrs