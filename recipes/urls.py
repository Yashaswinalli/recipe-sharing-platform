from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Home
    path('', views.home, name='home'),

    # Auth
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Recipes
    path('recipes/', views.recipe_list, name='recipe_list'),
    path('recipes/create/', views.recipe_create, name='recipe_create'),
    path('recipes/<slug:slug>/', views.recipe_detail, name='recipe_detail'),
    path('recipes/<slug:slug>/edit/', views.recipe_edit, name='recipe_edit'),
    path('recipes/<slug:slug>/delete/', views.recipe_delete, name='recipe_delete'),

    # AJAX actions
    path('recipes/<slug:slug>/like/', views.toggle_like, name='toggle_like'),
    path('recipes/<slug:slug>/bookmark/', views.toggle_bookmark, name='toggle_bookmark'),

    # Categories
    path('category/<slug:slug>/', views.category_detail, name='category_detail'),

    # Profile
    path('profile/<str:username>/', views.profile_view, name='profile'),
    path('profile/<str:username>/follow/', views.toggle_follow, name='toggle_follow'),
    path('settings/profile/', views.profile_edit, name='profile_edit'),

    # Bookmarks
    path('bookmarks/', views.bookmarks_view, name='bookmarks'),
]
