
import os
import uvicorn

from server import mcp


TOKEN = os.environ.get("MCP_TOKEN")

if not TOKEN:
    raise RuntimeError("Falta configurar MCP_TOKEN en Render")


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


# FastMCP 1.x: la configuración del host
# se establece en el constructor de server.py.
mcp_app = mcp.streamable_http_app()

app = BearerAuth(mcp_app)


if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "10000")),
    )
