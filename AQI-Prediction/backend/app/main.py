from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import APP_NAME, APP_VERSION, FRONTEND_ORIGINS, MODEL_PATH
from app.database.database import engine, initialize_database
from app.routes import analytics, health, history, prediction
from app.services.prediction_service import load_model

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
	try:
		initialize_database()
		application.state.model = load_model(MODEL_PATH)
		if application.state.model is None:
			logger.warning("No AQI model found at %s; prediction requests will return 503", MODEL_PATH)
		else:
			logger.info("Loaded AQI model from %s", MODEL_PATH)
		yield
	finally:
		application.state.model = None
		engine.dispose()
		logger.info("AQI Prediction API shut down")


app = FastAPI(
	title=APP_NAME,
	version=APP_VERSION,
	description="Air Quality Index prediction and analytics API.",
	lifespan=lifespan,
)
app.state.model = None

app.add_middleware(
	CORSMiddleware,
	allow_origins=FRONTEND_ORIGINS,
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

app.include_router(prediction.router)
app.include_router(analytics.router)
app.include_router(history.router)
app.include_router(health.router)


@app.get("/", tags=["root"])
def root() -> dict[str, str]:
	return {
		"name": APP_NAME,
		"version": APP_VERSION,
		"status": "running",
		"docs": "/docs",
	}


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
	request: Request,
	exception: RequestValidationError,
) -> JSONResponse:
	return JSONResponse(
		status_code=422,
		content=jsonable_encoder({"detail": exception.errors()}),
	)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
	request: Request,
	exception: StarletteHTTPException,
) -> JSONResponse:
	return JSONResponse(
		status_code=exception.status_code,
		content={"detail": exception.detail},
		headers=exception.headers,
	)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exception: Exception) -> JSONResponse:
	logger.exception("Unhandled application error for %s %s", request.method, request.url.path)
	return JSONResponse(
		status_code=500,
		content={
			"detail": "An unexpected server error occurred.",
			"error": "internal_server_error",
		},
	)
