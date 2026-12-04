from fastapi import APIRouter

from app.api.endpoints import (
    admin,
    ai,
    auth,
    contacts,
    emergencies,
    gps,
    notifications,
    reports,
    sensors,
    users,
    ws,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(contacts.router)
api_router.include_router(sensors.router)
api_router.include_router(ai.router)
api_router.include_router(emergencies.router)
api_router.include_router(gps.router)
api_router.include_router(notifications.router)
api_router.include_router(admin.router)
api_router.include_router(reports.router)
api_router.include_router(ws.router)
