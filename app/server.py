"""Aplikasi yang dijalankan server: endpoint di main.py ditambah layanan gRPC untuk FE di /rpc."""

import os

from .main import app
from .rpc.service import rpc_app

app.mount("/rpc", rpc_app)

# Endpoint REST /api hanya dibuka bila diminta (dipakai tes). Selain itu semua lewat /rpc.
if os.environ.get("REST_API", "false").lower() != "true":
    app.router.routes = [r for r in app.router.routes if not getattr(r, "path", "").startswith("/api")]
