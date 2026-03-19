from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Count, Avg
from django.core.paginator import Paginator

from .models import Recipe, Category, Review, UserProfile, Ingredient, Step
from .forms import (
    RegisterForm, ProfileForm, RecipeForm,
    IngredientFormSet, StepFormSet, ReviewForm, SearchForm
)


# ── Helpers ──────────────────────────────────────────────────────────────────

def get_or_create_profile(user):
    profile, _ = UserProfile.objects.get_or_create(user=user)
    return profile


# ── Home ─────────────────────────────────────────────────────────────────────

def home(request):
    trending = Recipe.objects.annotate(
        like_total=Count('likes')
    ).order_by('-like_total', '-created_at')[:6]

    newest = Recipe.objects.order_by('-created_at')[:4]
    categories = Category.objects.annotate(count=Count('recipes')).order_by('-count')
    total_recipes = Recipe.objects.count()
    total_chefs = User.objects.count()
    total_categories = categories.count()

    context = {
        'trending': trending,
        'newest': newest,
        'categories': categories,
        'total_recipes': total_recipes,
        'total_chefs': total_chefs,
        'total_categories': total_categories,
    }
    return render(request, 'recipes/home.html', context)


# ── Auth ─────────────────────────────────────────────────────────────────────

def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            get_or_create_profile(user)
            login(request, user)
            messages.success(request, f'Welcome to RecipeLab, {user.username}!')
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'recipes/auth/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'recipes/auth/login.html')


def logout_view(request):
    logout(request)
    return redirect('home')


# ── Recipe List & Search ──────────────────────────────────────────────────────

def recipe_list(request):
    form = SearchForm(request.GET)
    recipes = Recipe.objects.all().select_related('author', 'category')

    q = request.GET.get('q', '').strip()
    category_slug = request.GET.get('category', '')
    difficulty = request.GET.get('difficulty', '')
    max_time = request.GET.get('max_time', '')
    vegan = request.GET.get('vegan', '')

    if q:
        recipes = recipes.filter(
            Q(title__icontains=q) |
            Q(description__icontains=q) |
            Q(author__username__icontains=q) |
            Q(ingredients__name__icontains=q)
        ).distinct()

    if category_slug:
        recipes = recipes.filter(category__slug=category_slug)

    if difficulty:
        recipes = recipes.filter(difficulty=difficulty)

    if max_time:
        try:
            mt = int(max_time)
            recipes = [r for r in recipes if r.total_time() <= mt]
        except ValueError:
            pass

    if vegan:
        recipes = recipes.filter(is_vegan=True)

    paginator = Paginator(recipes, 9)
    page = request.GET.get('page', 1)
    recipes_page = paginator.get_page(page)

    categories = Category.objects.all()
    context = {
        'recipes': recipes_page,
        'categories': categories,
        'form': form,
        'query': q,
        'selected_category': category_slug,
    }
    return render(request, 'recipes/recipe_list.html', context)


# ── Recipe Detail ─────────────────────────────────────────────────────────────

def recipe_detail(request, slug):
    recipe = get_object_or_404(Recipe, slug=slug)
    reviews = recipe.reviews.select_related('author').all()
    user_review = None
    review_form = ReviewForm()

    if request.user.is_authenticated:
        user_review = reviews.filter(author=request.user).first()

    if request.method == 'POST' and request.user.is_authenticated:
        if 'submit_review' in request.POST:
            if user_review:
                review_form = ReviewForm(request.POST, instance=user_review)
            else:
                review_form = ReviewForm(request.POST)

            if review_form.is_valid():
                review = review_form.save(commit=False)
                review.author = request.user
                review.recipe = recipe
                review.save()
                messages.success(request, 'Review submitted!')
                return redirect('recipe_detail', slug=slug)

    related = Recipe.objects.filter(
        category=recipe.category
    ).exclude(pk=recipe.pk)[:3]

    context = {
        'recipe': recipe,
        'reviews': reviews,
        'review_form': review_form,
        'user_review': user_review,
        'related': related,
        'is_liked': request.user in recipe.likes.all() if request.user.is_authenticated else False,
        'is_bookmarked': request.user in recipe.bookmarks.all() if request.user.is_authenticated else False,
    }
    return render(request, 'recipes/recipe_detail.html', context)


# ── Create / Edit / Delete Recipe ────────────────────────────────────────────

@login_required
def recipe_create(request):
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES)
        ingredient_formset = IngredientFormSet(request.POST, prefix='ingredients')
        step_formset = StepFormSet(request.POST, prefix='steps')

        if form.is_valid() and ingredient_formset.is_valid() and step_formset.is_valid():
            recipe = form.save(commit=False)
            recipe.author = request.user
            recipe.save()

            ingredients = ingredient_formset.save(commit=False)
            for ing in ingredients:
                ing.recipe = recipe
                ing.save()

            steps = step_formset.save(commit=False)
            for step in steps:
                step.recipe = recipe
                step.save()

            messages.success(request, 'Recipe published successfully!')
            return redirect('recipe_detail', slug=recipe.slug)
    else:
        form = RecipeForm()
        ingredient_formset = IngredientFormSet(prefix='ingredients')
        step_formset = StepFormSet(prefix='steps')

    return render(request, 'recipes/recipe_form.html', {
        'form': form,
        'ingredient_formset': ingredient_formset,
        'step_formset': step_formset,
        'action': 'Create',
    })


@login_required
def recipe_edit(request, slug):
    recipe = get_object_or_404(Recipe, slug=slug, author=request.user)

    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES, instance=recipe)
        ingredient_formset = IngredientFormSet(request.POST, instance=recipe, prefix='ingredients')
        step_formset = StepFormSet(request.POST, instance=recipe, prefix='steps')

        if form.is_valid() and ingredient_formset.is_valid() and step_formset.is_valid():
            form.save()
            ingredient_formset.save()
            step_formset.save()
            messages.success(request, 'Recipe updated!')
            return redirect('recipe_detail', slug=recipe.slug)
    else:
        form = RecipeForm(instance=recipe)
        ingredient_formset = IngredientFormSet(instance=recipe, prefix='ingredients')
        step_formset = StepFormSet(instance=recipe, prefix='steps')

    return render(request, 'recipes/recipe_form.html', {
        'form': form,
        'ingredient_formset': ingredient_formset,
        'step_formset': step_formset,
        'recipe': recipe,
        'action': 'Edit',
    })


@login_required
def recipe_delete(request, slug):
    recipe = get_object_or_404(Recipe, slug=slug, author=request.user)
    if request.method == 'POST':
        recipe.delete()
        messages.success(request, 'Recipe deleted.')
        return redirect('home')
    return render(request, 'recipes/recipe_confirm_delete.html', {'recipe': recipe})


# ── AJAX Actions ─────────────────────────────────────────────────────────────

@login_required
def toggle_like(request, slug):
    recipe = get_object_or_404(Recipe, slug=slug)
    if request.user in recipe.likes.all():
        recipe.likes.remove(request.user)
        liked = False
    else:
        recipe.likes.add(request.user)
        liked = True
    return JsonResponse({'liked': liked, 'count': recipe.like_count()})


@login_required
def toggle_bookmark(request, slug):
    recipe = get_object_or_404(Recipe, slug=slug)
    if request.user in recipe.bookmarks.all():
        recipe.bookmarks.remove(request.user)
        bookmarked = False
    else:
        recipe.bookmarks.add(request.user)
        bookmarked = True
    return JsonResponse({'bookmarked': bookmarked})


# ── Profile ───────────────────────────────────────────────────────────────────

def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    profile = get_or_create_profile(profile_user)
    recipes = profile_user.recipes.order_by('-created_at')
    is_following = (
        request.user.is_authenticated and
        request.user in profile.followers.all()
    )
    context = {
        'profile_user': profile_user,
        'profile': profile,
        'recipes': recipes,
        'is_following': is_following,
    }
    return render(request, 'recipes/profile.html', context)


@login_required
def profile_edit(request):
    profile = get_or_create_profile(request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated!')
            return redirect('profile', username=request.user.username)
    else:
        form = ProfileForm(instance=profile, user=request.user)
    return render(request, 'recipes/profile_edit.html', {'form': form})


@login_required
def toggle_follow(request, username):
    target_user = get_object_or_404(User, username=username)
    profile = get_or_create_profile(target_user)
    if request.user in profile.followers.all():
        profile.followers.remove(request.user)
        following = False
    else:
        profile.followers.add(request.user)
        following = True
    return JsonResponse({'following': following, 'count': profile.follower_count()})


# ── Bookmarks ────────────────────────────────────────────────────────────────

@login_required
def bookmarks_view(request):
    recipes = request.user.bookmarked_recipes.all().select_related('author', 'category')
    return render(request, 'recipes/bookmarks.html', {'recipes': recipes})


# ── Category ─────────────────────────────────────────────────────────────────

def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug)
    recipes = category.recipes.select_related('author').order_by('-created_at')
    paginator = Paginator(recipes, 9)
    page_obj = paginator.get_page(request.GET.get('page', 1))
    return render(request, 'recipes/category_detail.html', {
        'category': category,
        'recipes': page_obj,
    })
