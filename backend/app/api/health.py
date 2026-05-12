from fastapi import APIRouter
from app.config import get_settings

router = APIRouter()


@router.get("/health")
def health() -> dict:
    s = get_settings()
    return {
        "status": "ok",
        "data_dir": str(s.data_dir),
        "default_generator": s.default_generator,
    }
