import os
from django.core.asgi import get_asgi_application
from starlette.applications import Starlette
from starlette.routing import Mount

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'green_sports_planner.settings')

# Django ASGI app
django_asgi_app = get_asgi_application()

# Import existing FastAPI app and mount it under /api
try:
    from fastapi_service.main import app as fastapi_app
except Exception:
    fastapi_app = None

routes = []
if fastapi_app is not None:
    routes.append(Mount('/api', app=fastapi_app))

# Mount Django at root
routes.append(Mount('/', app=django_asgi_app))

application = Starlette(routes=routes)
