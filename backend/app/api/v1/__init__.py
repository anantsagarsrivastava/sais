from fastapi import APIRouter

from app.api.v1 import (
    auth,
    crop_recommendation,
    dashboard,
    farms,
    harvest,
    leaf_disease,
    market,
    users,
    weather_risk,
)

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(farms.router, prefix="/farms", tags=["Farms"])
api_router.include_router(dashboard.router, tags=["Dashboard & Insights"])
api_router.include_router(
    crop_recommendation.router,
    prefix="/crop-recommendation",
    tags=["AI Crop Recommendation"],
)
api_router.include_router(
    weather_risk.router,
    prefix="/weather-risk",
    tags=["Weather & Risk Analysis"],
)
api_router.include_router(
    market.router,
    prefix="/market",
    tags=["Crop Market Intelligence"],
)
api_router.include_router(
    harvest.router,
    prefix="/harvest",
    tags=["Harvest Prediction"],
)
api_router.include_router(
    leaf_disease.router,
    prefix="/leaf-disease",
    tags=["AI Leaf Disease Detection"],
)
