from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User

class SignUpForm(UserCreationForm):
    role = forms.ChoiceField(choices=[(User.Role.CUSTOMER, "Customer"), (User.Role.PARTNER, "Delivery Partner")])
    phone = forms.CharField(max_length=20, required=False)

    class Meta:
        model = User
        fields = ("username", "email", "phone", "role", "password1", "password2")