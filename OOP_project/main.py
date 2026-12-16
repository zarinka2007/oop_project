from pathlib import Path

import uvicorn
from fastapi import FastAPI, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from api_client import MealDbClient, WORLD_PRODUCTS
from schemas import RecipeFilter
from seed import seed_recipes
from services import (
    CATEGORIES, DIFFICULTIES, EQUIPMENT, TIME_OPTIONS, RecipeService,
)

app = FastAPI(title='Что приготовить?')
app.mount('/static', StaticFiles(directory='static'), name='static')
templates = Jinja2Templates(directory='templates')

service = RecipeService()
meal_client = MealDbClient()

seed_recipes()

GRAPH_FILES = (
    ('graph1_time.png', 'Быстрые и долгие рецепты'),
    ('graph1b_avg_time.png', 'Среднее время по категориям'),
    ('graph2_ingredients.png', 'Количество ингредиентов'),
    ('graph3_equipment.png', 'Необходимая техника'),
    ('graph4_difficulty.png', 'Сложность рецептов'),
    ('graph5_survey.png', 'Опрос: время выбора рецепта'),
)


def render(request, name, **context):
    return templates.TemplateResponse(
        request=request, name=name, context=context
    )


@app.get('/', response_class=HTMLResponse)
def index(request: Request,
          products: list[str] = Query(default=[]),
          max_time: int = Query(default=120),
          category: str = '',
          equipment: str = '',
          difficulty: str = ''):
    filters = RecipeFilter(products, max_time, category,
                           equipment, difficulty)
    return render(
        request, 'index.html', active='home',
        recipes=service.find(filters), filters=filters,
        popular=service.popular_products(),
        categories=CATEGORIES, equipment_options=EQUIPMENT,
        difficulties=DIFFICULTIES, time_options=TIME_OPTIONS,
    )


@app.get('/recipe/{recipe_id}', response_class=HTMLResponse)
def recipe_page(request: Request, recipe_id: int):
    recipe = service.get(recipe_id)
    if recipe is None:
        return index(request)
    return render(
        request, 'recipe.html', active='home', recipe=recipe,
        similar=service.similar(recipe),
        is_favorite=service.is_favorite(recipe_id),
    )


@app.get('/random', response_class=HTMLResponse)
def random_recipe(request: Request):
    recipe_id = service.random_recipe_id()
    if recipe_id is None:
        return index(request)
    return recipe_page(request, recipe_id)


@app.get('/favorites', response_class=HTMLResponse)
def favorites_page(request: Request):
    return render(request, 'favorites.html', active='favorites',
                  items=service.favorites())


@app.post('/favorites/add/{recipe_id}', response_class=HTMLResponse)
def add_favorite(request: Request, recipe_id: int):
    service.add_favorite(recipe_id)
    return favorites_page(request)


@app.post('/favorites/delete/{favorite_id}', response_class=HTMLResponse)
def delete_favorite(request: Request, favorite_id: int):
    service.remove_favorite(favorite_id)
    return favorites_page(request)


@app.get('/world', response_class=HTMLResponse)
def world_page(request: Request, ingredient: str = ''):
    meals = []
    if ingredient:
        try:
            meals = meal_client.search_by_ingredient(ingredient)
        except Exception:
            meals = []
    return render(
        request, 'world.html', active='world', meals=meals,
        ingredient=ingredient, products=WORLD_PRODUCTS,
        featured=None, failed=bool(ingredient) and not meals,
    )


@app.get('/world/random', response_class=HTMLResponse)
def world_random(request: Request):
    try:
        featured = meal_client.random_meal()
    except Exception:
        featured = None
    return render(
        request, 'world.html', active='world', meals=[],
        ingredient='', products=WORLD_PRODUCTS,
        featured=featured, failed=featured is None,
    )


@app.get('/world/meal/{meal_id}', response_class=HTMLResponse)
def world_meal(request: Request, meal_id: str):
    meal = meal_client.get_meal(meal_id)
    if meal is None:
        return world_page(request)
    return render(request, 'world_meal.html', active='world', meal=meal)


@app.get('/stats', response_class=HTMLResponse)
def stats_page(request: Request):
    graphs = [
        (f'/static/graphs/{name}', caption)
        for name, caption in GRAPH_FILES
        if Path('static/graphs', name).exists()
    ]
    return render(request, 'stats.html', active='stats',
                  stats=service.stats(), graphs=graphs)


if __name__ == '__main__':
    uvicorn.run(app, host='127.0.0.1', port=8080)