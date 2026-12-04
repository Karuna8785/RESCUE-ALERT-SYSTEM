import jwt
from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect, status

from app.core.security import decode_access_token
from app.ml.detector import get_detector

router = APIRouter(tags=["WebSocket Telemetry"])


@router.websocket("/ws/sensors")
async def sensor_telemetry_stream(
    websocket: WebSocket,
    token: str = Query(default=""),
):
    """Real-time WebSocket stream for MPU6050 + MAX30102 AI classification."""
    if not token:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    try:
        decode_access_token(token)
    except jwt.PyJWTError:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await websocket.accept()
    detector = get_detector()

    try:
        while True:
            payload = await websocket.receive_json()
            result = detector.predict(
                accel_x=float(payload.get("accel_x", 0.0)),
                accel_y=float(payload.get("accel_y", 0.0)),
                accel_z=float(payload.get("accel_z", 9.81)),
                gyro_x=float(payload.get("gyro_x", 0.0)),
                gyro_y=float(payload.get("gyro_y", 0.0)),
                gyro_z=float(payload.get("gyro_z", 0.0)),
                heart_rate_bpm=payload.get("heart_rate_bpm"),
                spo2_percent=payload.get("spo2_percent"),
            )
            await websocket.send_json(result)
    except WebSocketDisconnect:
        return
