from fastapi import APIRouter, Depends, HTTPException, Request

from app.api.dependencies import verify_api_key
from app.core.schemas import IngestionEnvelope, PredictRequest, PredictResponse

router = APIRouter()


@router.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/ingest", dependencies=[Depends(verify_api_key)])
async def ingest_event(payload: IngestionEnvelope, request: Request) -> dict[str, str]:
    engine = request.app.state.engine
    await engine.enqueue(payload)
    return {"status": "accepted"}


@router.post("/predict", response_model=PredictResponse, dependencies=[Depends(verify_api_key)])
async def predict(payload: PredictRequest, request: Request) -> PredictResponse:
    engine = request.app.state.engine

    if payload.cell_id:
        cell_id = payload.cell_id
    elif payload.latitude is not None and payload.longitude is not None:
        cell_id = engine.lat_lng_to_cell(payload.latitude, payload.longitude)
    else:
        raise HTTPException(
            status_code=422,
            detail="Provide either cell_id or latitude/longitude",
        )

    prediction = engine.predict_for_cell(cell_id, payload.anpr_watchlist_match)
    return PredictResponse(**prediction)
