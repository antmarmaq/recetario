import uuid

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


# Voy a crear mi propio modelo para asignar uuids en lugar de los ids standar de django:
class BaseModel(models.Model):
    """Modelo del que todos los demás modelos heredan el campo de id usando un uuid"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True  # Le dice a django que esto es una plantilla y no una table


# Definimos un nuevo usuario que utilice uuid y lo conectamos al usuario que Django ya trae:
class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)


# Create your models here.
class Category(BaseModel):
    name = models.CharField(max_length=20, unique=True)

    class Meta:
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Ingredient(BaseModel):
    name = models.CharField(max_length=30, unique=True)

    def __str__(self):
        return self.name

    
class Profile(BaseModel):
    """tabla de perfiles de usuarios"""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    name = models.CharField(max_length=30)

    def __str__(self):
        return self.name


class Recipe(BaseModel):
    name = models.CharField(max_length=50)

    image_base64 = models.TextField(blank=True, default="", null=True)
    image_mime = models.CharField(max_length=100, blank=True)

    instructions = models.TextField()

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="recipes"
    )

    categories = models.ManyToManyField(
        Category, related_name="recipes", blank=True
    )  # Una receta puede no tener categorías

    ingredients = models.ManyToManyField(
        Ingredient, through="RecipeIngredient", related_name="recipes"
    )

    saved_by = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name="saved_recipes", blank=True
    )  # ya que puede haber recetas que nadie haya guardado

    def average_rating(self):
        """Calculates the average rating of the recipe, or returns None if there are no ratings yet"""
        return self.ratings.aggregate(avg=models.Avg("score"))["avg"]

    def __str__(self):
        return self.name


class RecipeIngredient(BaseModel):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)

    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE)

    quantity = models.CharField(max_length=20)

    # Nos aseguramos de que cada ingrediente solo pueda añadirse una vez
    class Meta:
        constraints = [  # noqa: RUF012
            models.UniqueConstraint(
                fields=["recipe", "ingredient"], name="unique_recipe_ingredient"
            )
        ]


class Rating(BaseModel):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name="ratings")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ratings"
    )
    score = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )  # Valor entre 1 y 5

    class Meta:
        constraints = [  # noqa: RUF012
            models.UniqueConstraint(
                fields=["recipe", "user"], name="unique_recipe_rating"
            )
        ]