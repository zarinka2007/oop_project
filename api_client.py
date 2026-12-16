import requests

from schemas import ExternalRecipe

BASE_URL = 'https://www.themealdb.com/api/json/v1/1'

WORLD_PRODUCTS = (
    ('chicken', 'Курица'),
    ('beef', 'Говядина'),
    ('salmon', 'Лосось'),
    ('rice', 'Рис'),
    ('potatoes', 'Картофель'),
    ('eggs', 'Яйца'),
    ('milk', 'Молоко'),
    ('cheese', 'Сыр'),
    ('mushrooms', 'Грибы'),
    ('tomatoes', 'Помидоры'),
    ('onion', 'Лук'),
    ('carrots', 'Морковь'),
)


class MealDbClient:
    """Клиент открытого API TheMealDB."""

    def search_by_ingredient(self, ingredient):
        response = requests.get(BASE_URL + '/filter.php',
                                params={'i': ingredient}, timeout=10)
        data = response.json()
        meals = data.get('meals') or []
        return [self._to_recipe(meal) for meal in meals[:12] if meal]

    def random_meal(self):
        response = requests.get(BASE_URL + '/random.php', timeout=10)
        data = response.json()
        meals = data.get('meals') or []
        return self._to_recipe(meals[0], full=True) if meals else None

    def get_meal(self, meal_id):
        response = requests.get(BASE_URL + '/lookup.php',
                                params={'i': meal_id}, timeout=10)
        data = response.json()
        meals = data.get('meals') or []
        return self._to_recipe(meals[0], full=True) if meals else None

    def _to_recipe(self, meal, full=False):
        recipe = ExternalRecipe(
            meal_id=meal.get('idMeal', ''),
            name=meal.get('strMeal', 'Без названия'),
            category=meal.get('strCategory') or '',
            area=meal.get('strArea') or '',
            image=meal.get('strMealThumb') or '',
            source=f"https://www.themealdb.com/meal/{meal.get('idMeal', '')}",
        )
        if full:
            recipe.instructions = meal.get('strInstructions') or ''
            recipe.ingredients = self._collect_ingredients(meal)
        return recipe

    @staticmethod
    def _collect_ingredients(meal):
        items = []
        for number in range(1, 21):
            name = meal.get(f'strIngredient{number}') or ''
            measure = meal.get(f'strMeasure{number}') or ''
            if name.strip():
                items.append(f'{name.strip()} — {measure.strip()}')
        return items