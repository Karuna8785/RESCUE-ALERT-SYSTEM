import asyncio

from app.core.security import create_access_token
from app.main import app


def test_websocket_sensor_stream_rejects_missing_token():
    async def run_test():
        scope = {
            "type": "websocket",
            "path": "/api/ws/sensors",
            "query_string": b"",
            "headers": [],
        }
        messages = []

        async def receive():
            return {"type": "websocket.connect"}

        async def send(msg):
            messages.append(msg)

        await app(scope, receive, send)
        assert any(m["type"] == "websocket.close" for m in messages)

    asyncio.run(run_test())


def test_websocket_sensor_stream_classifies_packet():
    token = create_access_token(subject="1", extra_claims={"role": "user"})

    async def run_test():
        scope = {
            "type": "websocket",
            "path": "/api/ws/sensors",
            "query_string": f"token={token}".encode("utf-8"),
            "headers": [],
        }
        incoming = iter(
            [
                {"type": "websocket.connect"},
                {
                    "type": "websocket.receive",
                    "text": '{"accel_x": 0.1, "accel_y": -0.2, "accel_z": 9.81, "gyro_x": 1.0, "gyro_y": 0.5, "gyro_z": 0.2}',
                },
                {"type": "websocket.disconnect", "code": 1000},
            ]
        )
        sent = []

        async def receive():
            return next(incoming)

        async def send(msg):
            sent.append(msg)

        await app(scope, receive, send)
        assert any(m["type"] == "websocket.accept" for m in sent)
        payloads = [m for m in sent if m["type"] == "websocket.send"]
        assert len(payloads) == 1
        assert "normal" in payloads[0]["text"]

    asyncio.run(run_test())
