from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from recipes.models import Category, Recipe, Ingredient, Step, UserProfile


class Command(BaseCommand):
    help = 'Seed the database with sample categories and a demo admin user'

    def handle(self, *args, **options):
        # Categories
        cats = [
            ('Italian', 'italian', '🍝'),
            ('Asian', 'asian', '🍜'),
            ('Indian', 'indian', '🫕'),
            ('Mexican', 'mexican', '🌮'),
            ('Mediterranean', 'mediterranean', '🫙'),
            ('French', 'french', '🥖'),
            ('Middle Eastern', 'middle-eastern', '🥙'),
            ('Seafood', 'seafood', '🐟'),
            ('Breakfast', 'breakfast', '🍳'),
            ('Desserts', 'desserts', '🍰'),
            ('Vegan', 'vegan', '🌿'),
            ('Baking', 'baking', '🍞'),
            ('Grilling', 'grilling', '🍖'),
            ('Quick Meals', 'quick-meals', '⚡'),
            ('Comfort Food', 'comfort-food', '🥣'),
            ('Healthy', 'healthy', '🥗'),
            ('Street Food', 'street-food', '🌭'),
            ('Beverages', 'beverages', '🥤'),
            ('Keto', 'keto', '🥑'),
        ]
        for name, slug, emoji in cats:
            Category.objects.get_or_create(slug=slug, defaults={'name': name, 'emoji': emoji})
        self.stdout.write(self.style.SUCCESS('✅  Categories created'))

        # Admin user
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser('admin', 'admin@recipelab.com', 'admin123')
            UserProfile.objects.get_or_create(user=admin)
            self.stdout.write(self.style.SUCCESS('✅  Admin user created  (username: admin / password: admin123)'))

        # Demo chef
        if not User.objects.filter(username='priya').exists():
            chef = User.objects.create_user('priya', 'priya@recipelab.com', 'demo1234', first_name='Priya', last_name='Sharma')
            UserProfile.objects.get_or_create(user=chef, defaults={'bio': 'Spice expert from Jaipur 🌶️', 'location': 'Jaipur, India'})

            indian = Category.objects.get(slug='indian')
            recipe = Recipe.objects.create(
                title='Butter Chicken Masala',
                author=chef,
                category=indian,
                description='Rich, creamy, and deeply spiced — this is the butter chicken recipe that will make you forget takeout forever.',
                prep_time=20,
                cook_time=40,
                servings=4,
                difficulty='medium',
            )
            Ingredient.objects.bulk_create([
                Ingredient(recipe=recipe, quantity='500', unit='g', name='Chicken breast', order=1),
                Ingredient(recipe=recipe, quantity='2', unit='tbsp', name='Butter', order=2),
                Ingredient(recipe=recipe, quantity='1', unit='cup', name='Tomato puree', order=3),
                Ingredient(recipe=recipe, quantity='½', unit='cup', name='Heavy cream', order=4),
                Ingredient(recipe=recipe, quantity='2', unit='tsp', name='Garam masala', order=5),
            ])
            Step.objects.bulk_create([
                Step(recipe=recipe, order=1, instruction='Marinate chicken in yogurt and spices for at least 30 minutes.', tip='Overnight marination gives the best flavour.'),
                Step(recipe=recipe, order=2, instruction='Grill or pan-fry the chicken until charred at the edges. Set aside.'),
                Step(recipe=recipe, order=3, instruction='Melt butter in a pan, add onions and cook until golden. Add ginger-garlic paste.'),
                Step(recipe=recipe, order=4, instruction='Add tomato puree and cook down for 10 minutes. Add cream and garam masala.'),
                Step(recipe=recipe, order=5, instruction='Add grilled chicken to the sauce. Simmer 10 minutes. Serve with naan.', tip='Finish with a swirl of butter for extra richness.'),
            ])
            self.stdout.write(self.style.SUCCESS('✅  Sample recipe created'))

        self.stdout.write(self.style.SUCCESS('\n🚀  Seed complete! Run the server: python manage.py runserver'))
