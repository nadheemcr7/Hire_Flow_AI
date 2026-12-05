from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import User


class Registration(serializers.ModelSerializer):
    password = serializers.CharField(trim_whitespace=False, write_only=True, max_length=256)

    class Meta:
        model = User
        fields = ["username", "role", "password"]

    def validate(self, attrs):
        try:
            validate_password(attrs["password"], User(username=attrs["username"]))
        except ValidationError as exc:
            raise serializers.ValidationError({"password": exc.messages}) from exc
        return attrs


def identity(user):
    return {"username": user.username, "role": user.workspace_role}


@ensure_csrf_cookie
@api_view(["GET"])
def session(request):
    return Response(identity(request.user) if request.user.is_authenticated else {"user": None})


@api_view(["POST"])
@csrf_protect
def register(request):
    form = Registration(data=request.data)
    form.is_valid(raise_exception=True)
    try:
        with transaction.atomic():
            user = User.objects.create_user(**form.validated_data)
    except IntegrityError:
        return Response({"detail": "Username unavailable."}, status=400)
    login(request, user)
    return Response(identity(user), status=201)


@api_view(["POST"])
@csrf_protect
def sign_in(request):
    if not isinstance(request.data, dict):
        return Response({"detail": "Expected an object."}, status=400)
    username = request.data.get("username")
    password = request.data.get("password")
    if not isinstance(username, str) or not isinstance(password, str):
        return Response({"detail": "Enter a username and password."}, status=400)
    user = authenticate(request, username=username, password=password)
    if user is None:
        return Response({"detail": "Invalid username or password."}, status=401)
    login(request, user)
    return Response(identity(user))


@api_view(["POST"])
@csrf_protect
def sign_out(request):
    logout(request)
    return Response(status=204)


@api_view(["GET"])
def workspace(request, role):
    if not request.user.is_authenticated or request.user.workspace_role != role:
        return Response({"detail": "Access denied."}, status=403)
    return Response(identity(request.user))


@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})
