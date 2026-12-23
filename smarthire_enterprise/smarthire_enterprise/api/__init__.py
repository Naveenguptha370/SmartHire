"""FastAPI REST API application, dependencies, middleware, and routers."""

from smarthire_enterprise.api.app import create_app
from smarthire_enterprise.api.state import AppState

__all__ = ["create_app", "AppState"]
