from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import DATABASE_URL


class Base(DeclarativeBase):
	pass


engine_options = {}
connect_args = {}
if DATABASE_URL.startswith("sqlite"):
	connect_args["check_same_thread"] = False
	if DATABASE_URL in {"sqlite://", "sqlite:///:memory:"}:
		engine_options["poolclass"] = StaticPool

engine = create_engine(
	DATABASE_URL,
	connect_args=connect_args,
	pool_pre_ping=True,
	**engine_options,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def initialize_database() -> None:
	from app.database.models import PredictionRecord

	Base.metadata.create_all(bind=engine)


def get_db() -> Generator[Session, None, None]:
	database = SessionLocal()
	try:
		yield database
	finally:
		database.close()
