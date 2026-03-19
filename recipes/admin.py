from django.contrib import admin
from .models import Recipe, Category, Ingredient, Step, Review, UserProfile


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'emoji']
    prepopulated_fields = {'slug': ('name',)}


class IngredientInline(admin.TabularInline):
    model = Ingredient
    extra = 3


class StepInline(admin.TabularInline):
    model = Step
    extra = 2


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'category', 'difficulty', 'created_at']
    list_filter = ['category', 'difficulty', 'is_vegan', 'is_vegetarian']
    search_fields = ['title', 'author__username']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [IngredientInline, StepInline]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['recipe', 'author', 'rating', 'created_at']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'location']
