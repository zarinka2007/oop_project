import random
import numpy as np
import pandas as pd
from database import SessionLocal
from models import Favorite, Recipe
from schemas import RecipeFilter

CATEGORIES = ('Завтрак', 'Обед', 'Ужин')
EQUIPMENT = (
    'Плита', 'Духовка', 'Микроволновка',
    'Мультиварка', 'Блендер', 'Без готовки',
)
DIFFICULTIES = ('Легко', 'Средне', 'Сложно')
TIME_OPTIONS = (15, 20, 30, 45, 60, 120)


class RecipeService:
    def popular_products(self):
        with SessionLocal() as session:
            rows = session.query(Recipe.ingredients).all()
        names = [name for row in rows for name in row[0].split(';')]
        counts = pd.Series(names).value_counts()
        return list(counts.index)

    def find(self, filters: RecipeFilter):
        with SessionLocal() as session:
            query = session.query(Recipe)
            if filters.category:
                query = query.filter(Recipe.category == filters.category)
            if filters.difficulty:
                query = query.filter(Recipe.difficulty == filters.difficulty)
            if filters.equipment:
                allowed = [filters.equipment, 'Без готовки']
                query = query.filter(Recipe.equipment.in_(allowed))
            query = query.filter(Recipe.cook_time_min <= filters.max_time)
            recipes = query.order_by(Recipe.cook_time_min).all()

        for recipe in recipes:
            recipe.matched = 0
        if not filters.products:
            return recipes

        selected = set(filters.products)
        result = []
        for recipe in recipes:
            matched = len(selected.intersection(recipe.ingredient_list))
            if matched:
                recipe.matched = matched
                result.append(recipe)
        result.sort(key=lambda r: (-r.matched, r.cook_time_min))
        return result

    def get(self, recipe_id):
        with SessionLocal() as session:
            recipe = session.query(Recipe).filter(
                Recipe.id == recipe_id
            ).first()
        return recipe

    def similar(self, recipe, limit=3):
        with SessionLocal() as session:
            recipes = session.query(Recipe).filter(
                Recipe.category == recipe.category,
                Recipe.id != recipe.id,
            ).order_by(Recipe.cook_time_min).limit(limit).all()
        return recipes

    def random_recipe_id(self):
        with SessionLocal() as session:
            ids = [row[0] for row in session.query(Recipe.id).all()]
        return random.choice(ids) if ids else None

    def favorites(self):
        with SessionLocal() as session:
            items = session.query(Favorite).all()
            result = [
                {'id': item.id, 'recipe': item.recipe,
                 'added_at': item.added_at}
                for item in items
            ]
        return result

    def is_favorite(self, recipe_id):
        with SessionLocal() as session:
            item = session.query(Favorite).filter(
                Favorite.recipe_id == recipe_id
            ).first()
        return item is not None

    def add_favorite(self, recipe_id):
        with SessionLocal() as session:
            exists = session.query(Favorite).filter(
                Favorite.recipe_id == recipe_id
            ).first()
            if exists is None:
                session.add(Favorite(recipe_id=recipe_id))
                session.commit()

    def remove_favorite(self, favorite_id):
        with SessionLocal() as session:
            item = session.query(Favorite).filter(
                Favorite.id == favorite_id
            ).first()
            if item is not None:
                session.delete(item)
                session.commit()

    def stats(self):
        with SessionLocal() as session:
            recipes = session.query(Recipe).all()

        times = [r.cook_time_min for r in recipes]
        total = len(recipes)
        quick = sum(1 for r in recipes if r.is_quick)
        easy = sum(1 for r in recipes if r.difficulty == 'Легко')
        stove = sum(1 for r in recipes if r.equipment == 'Плита')
        frame = pd.DataFrame({
            'category': [r.category for r in recipes],
            'cook_time_min': times,
        })
        by_category = frame.groupby('category')['cook_time_min'].mean()
        return {
            'total': total,
            'quick_percent': int(quick / total * 100),
            'avg_time': int(np.mean(times)),
            'median_time': int(np.median(times)),
            'avg_ingredients': np.mean([r.ingredient_count for r in recipes]),
            'easy_percent': int(easy / total * 100),
            'stove_percent': int(stove / total * 100),
            'by_category': by_category.to_dict(),
        }