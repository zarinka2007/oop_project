from pathlib import Path

import pandas as pd

from database import SessionLocal, init_db
from models import Recipe


def seed_recipes(csv_path='data/recipes.csv'):
    #заполнить бд
    init_db()
    with SessionLocal() as session:
        if session.query(Recipe).count() > 0:
            return
        frame = pd.read_csv(csv_path)
        steps_path = Path('data/steps.csv')
        if steps_path.exists():
            steps = pd.read_csv(steps_path)
            frame = frame.merge(steps, on='name', how='left')
            frame['steps'] = frame['steps'].fillna('')
        else:
            frame['steps'] = ''
        for row in frame.itertuples(index=False):
            session.add(Recipe(
                name=row.name,
                category=row.category,
                cook_time_min=int(row.cook_time_min),
                ingredient_count=int(row.ingredient_count),
                ingredients=row.ingredients,
                equipment=row.equipment,
                difficulty=row.difficulty,
                steps=row.steps,
            ))
        session.commit()