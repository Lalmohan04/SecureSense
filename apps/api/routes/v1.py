from fastapi import APIRouter, HTTPException, status

from apps.api.schemas.sensor import SensorEventIn, SensorEventOut
from securesense.services.sensor_service import SensorService

router = APIRouter(tags=["sensor"])
service = SensorService()


@router.post("/sensor/events", response_model=SensorEventOut, status_code=status.HTTP_202_ACCEPTED)
def ingest_sensor_event(event: SensorEventIn) -> SensorEventOut:
    # Development telemetry endpoint only. It is not the secure ciphertext endpoint.
    # Do not send sensitive plaintext over an untrusted network.
    try:
        result = service.accept_simulated_event(event)
        return SensorEventOut(**result)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        # Do not leak internal exception details through the API response.
        raise HTTPException(status_code=500, detail="Unable to process sensor event") from exc
