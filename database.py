from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = 'sqlite:///recipes.db'

engine = create_engine(
    DATABASE_URL, connect_args={'check_same_thread': False}
)
SessionLocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base()

def init_db():
    Base.metadata.create_all(engine) #если нет таблиц, то создает их