from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Recipe, Ingredient, Step, Review, UserProfile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50, required=False)
    last_name = forms.CharField(max_length=50, required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']


class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=50, required=False)
    last_name = forms.CharField(max_length=50, required=False)
    email = forms.EmailField(required=False)

    class Meta:
        model = UserProfile
        fields = ['bio', 'avatar', 'location', 'website']

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if self.user:
            self.fields['first_name'].initial = self.user.first_name
            self.fields['last_name'].initial = self.user.last_name
            self.fields['email'].initial = self.user.email

    def save(self, commit=True):
        profile = super().save(commit=commit)
        if self.user:
            self.user.first_name = self.cleaned_data['first_name']
            self.user.last_name = self.cleaned_data['last_name']
            self.user.email = self.cleaned_data['email']
            self.user.save()
        return profile


class RecipeForm(forms.ModelForm):
    class Meta:
        model = Recipe
        fields = [
            'title', 'category', 'description', 'image',
            'prep_time', 'cook_time', 'servings', 'difficulty',
            'is_vegan', 'is_vegetarian',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }


class IngredientForm(forms.ModelForm):
    class Meta:
        model = Ingredient
        fields = ['name', 'quantity', 'unit', 'order']


class StepForm(forms.ModelForm):
    class Meta:
        model = Step
        fields = ['order', 'instruction', 'tip']
        widgets = {
            'instruction': forms.Textarea(attrs={'rows': 3}),
        }


IngredientFormSet = forms.inlineformset_factory(
    Recipe, Ingredient,
    form=IngredientForm,
    extra=5,
    can_delete=True,
)

StepFormSet = forms.inlineformset_factory(
    Recipe, Step,
    form=StepForm,
    extra=3,
    can_delete=True,
)


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 4}),
            'rating': forms.Select(choices=[(i, f"{i} Stars") for i in range(1, 6)]),
        }


class SearchForm(forms.Form):
    q = forms.CharField(max_length=200, required=False, label='Search')
    category = forms.CharField(max_length=100, required=False)
    difficulty = forms.ChoiceField(
        choices=[('', 'Any'), ('easy', 'Easy'), ('medium', 'Medium'), ('advanced', 'Advanced')],
        required=False
    )
    max_time = forms.IntegerField(required=False, min_value=1)
    vegan = forms.BooleanField(required=False)
