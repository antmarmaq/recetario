"""
URL configuration for recetario_core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path

from recetario import views
from recetario.forms import CustomLoginForm

urlpatterns = [
    path("admin/", admin.site.urls),
    path("register/", views.register, name="register"),
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html",
            authentication_form=CustomLoginForm,
        ),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("", views.view_home, name="home"),
    path("categories/", views.view_categories_list, name="categories"),
    path("categories/new/", views.view_new_category, name="new_category"),
    path("categories/<uuid:category_id>/edit/", views.view_edit_category, name="edit_category"),
    path("categories/<uuid:category_id>/delete/", views.view_delete_category, name="delete_category"),
    path("ingredients/", views.view_ingredients_list, name="ingredients"),
    path("ingredients/new/", views.view_new_ingredient, name="new_ingredient"),
    path("ingredients/<uuid:ingredient_id>/edit/", views.view_edit_ingredient, name="edit_ingredient"),
    path("ingredients/<uuid:ingredient_id>/delete/", views.view_delete_ingredient, name="delete_ingredient"),
    path("profile/", views.view_profile, name="view_profile"),
    path("profile/edit/", views.edit_profile, name="edit_profile"),
    path("recipes/", views.view_recipes_list, name="recipes"),
    path("recipes/new/", views.view_new_recipe, name="new_recipe"),
    path("recipes/<uuid:recipe_id>/edit/", views.view_edit_recipe, name="edit_recipe"),
    path("recipes/<uuid:recipe_id>/delete/", views.view_delete_recipe, name="delete_recipe"),
    path("recipes/<uuid:recipe_id>/", views.view_recipe_detail, name="recipe_detail"),
    path("recipes/<uuid:recipe_id>/image/", views.view_show_image, name="recipe_image"),
]
