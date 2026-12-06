
import os
import uvicorn

from server import mcp
from mcp.server.transport_security import TransportSecuritySettings


TOKEN = os.environ["MCP_TOKEN"]

HOSTNAME = "wallapop-mcp.onrender.com"


class BearerAuth:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            headers = dict(scope.get("headers", []))
            authorization = headers.get(
                b"authorization", b""
            ).decode()

            if authorization != f"Bearer {TOKEN}":
                body = b"Unauthorized"
                await send({
                    "type": "http.response.start",
                    "status": 401,
                    "headers": [
                        (b"content-type", b"text/plain"),
                        (b"content-length", str(len(body)).encode()),
                    ],
                })
                await send({
                    "type": "http.response.body",
                    "body": body,
                })
                return

        await self.app(scope, receive, send)


security = TransportSecuritySettings(
    allowed_hosts=[
        HOSTNAME,
        HOSTNAME + ":*",
    ],
    allowed_origins=[
        "https://claude.ai",
        "https://claude.com",
    ],
)

mcp_app = mcp.streamable_http_app(
    transport_security=security,
)

app = BearerAuth(mcp_app)


if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "10000")),
    )
