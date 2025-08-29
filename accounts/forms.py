
from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm 

class LoginForm(AuthenticationForm):
    username= forms.CharField(
        widget= forms.TextInput(
            attrs={"class": "form-control", "placeholder": "username"}
        ),
    )
    password= forms.CharField(
        widget=forms.PasswordInput(
            attrs={"class":"form-control", "placeholder": "Password" }
        ),
    )
class RegistrationForm(UserCreationForm):
    email= forms.EmailField(
        required=True,
        widget=forms.EmailInput(
            attrs={"class":"form-control", "placeholder": "Enter your email" }
        ),
    )
