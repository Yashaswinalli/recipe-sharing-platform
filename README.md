# RecipeLab 🍽️ — Recipe Sharing Platform

A full-featured Django recipe sharing platform with a premium dark-gold 3D animated UI.

---

## Features

- 🔐 **User Auth** — Register, login, logout with profile pages
- 📝 **Share Recipes** — Full create/edit/delete with ingredients & step-by-step instructions
- ⭐ **Rating & Reviews** — Star ratings + written reviews per recipe (one per user)
- ❤️ **Likes & Bookmarks** — AJAX-powered, no page reload
- 👤 **Chef Profiles** — Bio, avatar, location, follower system
- 🔍 **Search & Filter** — By keyword, category, difficulty, max time
- 📊 **Live Stats** — Recipe count, active chefs, cuisine count, avg rating on homepage
- 🗂️ **Categories** — Browse by cuisine with emoji labels
- 🔗 **Slugs** — All URLs use human-readable slugs (e.g. `/recipes/butter-chicken-masala/`)
- 📱 **Responsive** — Mobile-friendly grid layouts
- 🛠️ **Django Admin** — Full backend management

---

## Quick Start

### 1. Clone / extract the project

```bash
cd RecipeLab
```

### 2. Create a virtual environment & install dependencies

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Run migrations

```bash
python manage.py migrate
```

### 4. Seed sample data (categories + demo users)

```bash
python manage.py seed_data
```

This creates:
- 8 cuisine categories
- Admin user: `admin` / `admin123`
- Demo chef: `priya` / `demo1234` with a sample recipe

### 5. Start the development server

```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser.

---

## URL Structure (all slug-based)

| URL | Description |
|-----|-------------|
| `/` | Homepage — trending, newest, stats |
| `/recipes/` | Browse & search all recipes |
| `/recipes/<slug>/` | Recipe detail page |
| `/recipes/create/` | Create new recipe (login required) |
| `/recipes/<slug>/edit/` | Edit recipe (author only) |
| `/recipes/<slug>/delete/` | Delete recipe (author only) |
| `/category/<slug>/` | Browse by cuisine category |
| `/profile/<username>/` | Chef profile page |
| `/settings/profile/` | Edit your profile |
| `/bookmarks/` | Your saved recipes |
| `/login/` | Login |
| `/register/` | Sign up |
| `/admin/` | Django admin panel |

---

## Project Structure

```
RecipeLab/
├── manage.py
├── requirements.txt
├── RecipeLab/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── recipes/
│   ├── models.py          # Recipe, Category, Ingredient, Step, Review, UserProfile
│   ├── views.py           # All views including AJAX endpoints
│   ├── urls.py            # Slug-based URL patterns
│   ├── forms.py           # All forms + inline formsets
│   ├── admin.py           # Admin configuration
│   ├── migrations/
│   ├── management/
│   │   └── commands/
│   │       └── seed_data.py
│   └── templates/
│       └── recipes/
│           ├── base.html
│           ├── home.html
│           ├── recipe_list.html
│           ├── recipe_detail.html
│           ├── recipe_form.html
│           ├── recipe_confirm_delete.html
│           ├── profile.html
│           ├── profile_edit.html
│           ├── bookmarks.html
│           ├── category_detail.html
│           └── auth/
│               ├── login.html
│               └── register.html
├── static/
├── media/
└── db.sqlite3  (created after migrate)
```

---

## Production Notes

- Change `SECRET_KEY` in `settings.py` (use environment variable)
- Set `DEBUG = False`
- Configure `ALLOWED_HOSTS`
- Use PostgreSQL instead of SQLite
- Serve static files with WhiteNoise or a CDN
