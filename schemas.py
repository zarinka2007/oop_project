from dataclasses import dataclass, field


@dataclass
class RecipeFilter:
    #анкета фильтров
    products: list[str] = field(default_factory=list)
    max_time: int = 120
    category: str = ''
    equipment: str = ''
    difficulty: str = ''


@dataclass
class ExternalRecipe:
    #блюдо из апи
    meal_id: str
    name: str
    category: str
    area: str
    image: str
    source: str
    instructions: str = ''
    ingredients: list[str] = field(default_factory=list)