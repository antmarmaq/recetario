from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.forms import inlineformset_factory

from .models import Category, Ingredient, Profile, Recipe, RecipeIngredient, User


class CategoryForm(forms.ModelForm):
    """Formulario de nueva categoría"""

    class Meta:
        model = Category
        fields = ["name"]


class IngredientForm(forms.ModelForm):
    """Formulario de nuevos ingredientes"""

    class Meta:
        model = Ingredient
        fields = ["name"]


class RecipeForm(forms.ModelForm):
    """Formulario de nueva receta"""

    file = forms.FileField(label="Select a file", required=False)

    class Meta:
        model = Recipe
        fields = ["name", "instructions", "categories"]


class RecipeIngredientForm(forms.ModelForm):
    """Formulario para los ingredientes y las cantidades de una receta"""

    class Meta:
        model = RecipeIngredient
        fields = ["ingredient", "quantity"]


"""Definición del formset para el formulario de ingredientes y cantidades de una receta
ya que son multiples formularios en línea en lugar de formularios individuales"""
RecipeIngredientFormSet = inlineformset_factory(
    Recipe,
    RecipeIngredient,
    form=RecipeIngredientForm,
    extra=1,
    can_delete=True,
    min_num=0,
    validate_min=True,
)


class UsernameForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["username"]
        labels = {"username": "Login username"}


class ProfilenameForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["name"]
        labels = {"name": "Display name"}


class CustomLoginForm(AuthenticationForm):
    error_messages = {
        "invalid_login": "Your credentials do not match any existing account.",
        "inactive": "This account is deactivated.",
    }


class CustomRegisterForm(UserCreationForm):
    error_messages = {
        "password_mismatch": "The passwords do not match.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].error_messages = {
            "unique": "This username is already taken.",
            "required": "You must choose a username.",
        }
