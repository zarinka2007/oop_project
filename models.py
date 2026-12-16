from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from database import Base


class Recipe(Base):
   #рецепт из бд

    __tablename__ = 'recipes'

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)
    cook_time_min = Column(Integer, nullable=False)
    ingredient_count = Column(Integer, nullable=False)
    ingredients = Column(String, nullable=False)
    equipment = Column(String, nullable=False)
    difficulty = Column(String, nullable=False)
    steps = Column(String, nullable=False, default='')

    favorites = relationship(
        'Favorite', back_populates='recipe', cascade='all, delete-orphan' #если удалили рецепт, то отметка тоже удалится
    )

    @property
    def ingredient_list(self):
        return self.ingredients.split(';')

    @property
    def is_quick(self):
        return self.cook_time_min <= 20

    @property
    def step_list(self):
        return [step for step in self.steps.split('|') if step]


class Favorite(Base):
    #избранное
    __tablename__ = 'favorites'

    id = Column(Integer, primary_key=True)
    recipe_id = Column(Integer, ForeignKey('recipes.id'), nullable=False)
    added_at = Column(DateTime, default=datetime.now)

    recipe = relationship('Recipe', back_populates='favorites')