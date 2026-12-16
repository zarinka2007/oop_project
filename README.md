# Веб-приложение для подбора рецептов по имеющимся продуктам, времени, технике и сложности, Сафина Зарина
# Что приготовить?



## Требования

- Python 3.10 или новее
- Интернет — для раздела «Рецепты мира» (внешний API TheMealDB)

## Запуск

### Вариант 1: скачать ZIP (без Git)

1. На странице репозитория нажать **Code → Download ZIP**, распаковать архив.
2. Открыть распакованную папку в PyCharm или в терминале.
3. Выполнить:
```bash
pip install -r requirements.txt
python main.py
```
4. Открыть в браузере: http://127.0.0.1:8080

### Вариант 2: через Git
```bash
git clone https://github.com/zarinka2007/oop_project.git
cd oop_project
pip install -r requirements.txt
python main.py
```
Открыть: http://127.0.0.1:8080


- База `recipes.db` **создаётся автоматически** при первом запуске: 100 рецептов загружаются из `data/recipes.csv` и `data/steps.csv`.
- Если менялись CSV-файлы — удалите `recipes.db` и запустите снова, база пересоздастся.

## Технологии
FastAPI · SQLAlchemy + SQLite · Jinja2 + Bootstrap 5 · requests · pandas · numpy

---

Учебный проект. С наступающим Новым годом! 🎄
