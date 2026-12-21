import base64

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, permission_required
from django.db import transaction
from django.db.models import Avg
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from recetario_core.logger import logger

from .forms import (
    CategoryForm,
    CustomRegisterForm,
    IngredientForm,
    ProfilenameForm,
    RecipeForm,
    RecipeIngredientFormSet,
    UsernameForm,
)
from .models import Category, Ingredient, Profile, Recipe


def view_home(request):
    """Vista de la pantalla de inicio."""
    return render(request, "home.html")


# VISTAS DE LAS CATEGORÍAS:
def view_categories_list(request):
    """Vista ver todas las categorías"""
    all_categories = Category.objects.all()
    return render(request, "categories/list.html", {"categories": all_categories})


@permission_required("recetario.add_category", raise_exception=True)
def view_new_category(request):
    """Vista para crear una nueva categoría"""
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save()
            logger.info(f"New category: {category.name}")
            return redirect("categories")

    else:
        form = CategoryForm()

    return render(request, "categories/form.html", {"form": form})


@permission_required("recetario.change_category", raise_exception=True)
def view_edit_category(request, category_id):
    """Vista para editar una categoría"""
    old_category = get_object_or_404(Category, id=category_id)
    old_name = old_category.name
    if request.method == "POST":
        form = CategoryForm(request.POST, instance=old_category)
        if form.is_valid():
            category = form.save()
            logger.info(f"Category {old_name} renamed to {category.name}")
            return redirect("categories")
        else:
            form = CategoryForm(instance=old_category)
        return render(request, "categories/form.html", {"form": form})


@permission_required("recetario.delete_category", raise_exception=True)
def view_delete_category(request, category_id):
    """Vista para borrar una categoría"""
    category = get_object_or_404(Category, id=category_id)
    if request.method == "POST":
        category.delete()
        return redirect("categories")
    return render(request, "categories/confirm_delete.html")


# VISTAS DE LAS RECETAS:
def view_recipes_list(request):
    """Vista de la lista de todas las recetas"""
    all_recipes = (
        Recipe.objects.defer("image_base64")
        .select_related("user")
        .annotate(avg_rating=Avg("ratings__score"))
    )
    return render(request, "recipes/list.html", {"recipes": all_recipes})


def view_recipe_detail(request, recipe_id):
    """Vista que muestra los detalles de una receta en concreto por su id"""
    selected_recipe = get_object_or_404(Recipe, id=recipe_id)
    return render(request, "recipes/detail.html", {"recipe": selected_recipe})


def view_show_image(request, recipe_id):
    """Vista de la imagen de una receta"""
    recipe = get_object_or_404(Recipe, id=recipe_id)
    if recipe.image_base64:
        content_bytes = base64.b64decode(recipe.image_base64)
        return HttpResponse(content_bytes, content_type=recipe.image_mime)
    else:
        return HttpResponse("This recipe doesn't have an image", status=404)


@login_required
def view_new_recipe(request):
    """Vista para crear una receta nueva"""
    if request.method == "POST":
        form = RecipeForm(request.POST, request.FILES)
        formset = RecipeIngredientFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            # Guardamos muchos formularios a la vez
            with transaction.atomic():
                instance = form.save(commit=False)
                instance.user = request.user  # The author is always the logged account

                uploaded_file = request.FILES.get("file")
                if uploaded_file:
                    file_bytes = uploaded_file.read()
                    base64_str = base64.b64encode(file_bytes).decode("utf-8")
                    instance.image_base64 = base64_str
                    instance.image_mime = uploaded_file.content_type
                instance.save()
                form.save()

                formset.instance = instance
                formset.save()

                return redirect("recipe_detail", recipe_id=instance.id)

    else:
        form = RecipeForm()
        formset = RecipeIngredientFormSet()

    return render(request, "recipes/form.html", {"form": form, "formset": formset})


@login_required
def view_edit_recipe(request, recipe_id):
    """Vista para editar una receta"""
    old_recipe = get_object_or_404(Recipe, id=recipe_id, user=request.user)
    if request.method == "POST":
        form = RecipeForm(request.POST, request.FILES, instance=old_recipe)
        formset = RecipeIngredientFormSet(request.POST, instace=old_recipe)
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                form.save()
                formset.save()
                return redirect("recipe_detail", recipe_id=old_recipe.id)

    else:
        form = RecipeForm(instance=old_recipe)
        formset = RecipeIngredientFormSet(instance=old_recipe)
    return render(request, "recipes/form.html", {"form": form, "formset": formset})


@login_required
def view_delete_recipe(request, recipe_id):
    """Vista para borrar una receta"""
    recipe = get_object_or_404(Recipe, id=recipe_id, user=request.user)
    if request.method == "POST":
        recipe.delete()
        return redirect("recipes")
    return render(request, "recipes/confirm_delete.html", {"recipe": recipe})


# VISTAS DE INGREDIENTES
def view_ingredients_list(request):
    """Vista de la lista de todos los ingredientes"""
    all_ingredients = Ingredient.objects.all()
    return render(request, "ingredients/list.html", {"recipes": all_ingredients})


@permission_required("recetario.add_ingredient", raise_exception=True)
def view_new_ingredient(request):
    """Vista para crear un nuevo ingrediente"""
    if request.method == "POST":
        form = IngredientForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("ingredients")
    else:
        form = IngredientForm()

    return render(request, "ingredients/form.html", {"form": form})

@permission_required("recetario.change_ingredient", raise_exception=True)
def view_edit_ingredient(request, ingredient_id):
    """Vista para editar un ingrediente existente"""
    old_ingrredient = get_object_or_404(Ingredient, id=ingredient_id)
    if request.method == "POST":
        form = IngredientForm(request.POST, instance=old_ingrredient)
        if form.is_valid():
            form.save()
            return redirect("ingredients")
        else:
            form = CategoryForm(instance=old_ingrredient)
        return render(request, "ingredients/form.html", {"form": form})


@permission_required("recetario.delete_ingredient", raise_exception=True)
def view_delete_ingredient(request, ingredient_id):
    """Vista para borrar un ingrediente"""
    ingredient = get_object_or_404(Ingredient, id=ingredient_id)
    if request.method == "POST":
        ingredient.delete()
        return redirect("ingredients")
    return render(request, "ingredients/confirm_delete.html")


# VISTAS DEL PERFIL:
@login_required
def view_profile(request):
    """Vista del perfil de usuario, crea el perfil asociado al usuario si no tiene uno"""
    profile, _ = Profile.objects.get_or_create(
        user=request.user, defaults={"name": request.user.username[:30]}
    )
    my_recipes = request.user.recipes.defer("image_base64")
    return render(
        request, "profiles/detail.html", {"profile": profile, "recipes": my_recipes}
    )


@login_required
def edit_profile(request):
    """Vista de la página de edición del perfil"""
    profile = get_object_or_404(Profile, user=request.user)
    if request.method == "POST":
        user_form = UsernameForm(request.POST, instance=request.user)
        profile_form = ProfilenameForm(request.POST, instance=profile)
        # Al ser más de un formulario que se pueden guardar a la vez, usamos transaction.atomic()
        if user_form.is_valid() and profile_form.is_valid():
            with transaction.atomic():
                user_form.save()
                profile_form.save()
                return redirect("view_profile")
    else:
        user_form = UsernameForm(instance=request.user)
        profile_form = ProfilenameForm(instance=profile)
    return render(
        request,
        "profiles/form.html",
        {"user_form": user_form, "profile_form": profile_form},
    )


# VISTAS DEL REGISTRO
def register(request):
    """Vista de la pagina de registro"""
    if request.method == "POST":
        form = CustomRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.create(user=user, name=user.username[:30])
            login(request, user)
            return redirect("home")
    else:
        form = CustomRegisterForm()
    return render(request, "registration/register.html", {"form": form})
