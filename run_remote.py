
import os
import uvicorn

from server import mcp

TOKEN = os.environ["MCP_TOKEN"]


class BearerAuth:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            headers = dict(scope.get("headers", []))
            expected = f"Bearer {TOKEN}".encode()

            if headers.get(b"authorization") != expected:
                body = b"Unauthorized"
                await send({
                    "type": "http.response.start",
                    "status": 401,
                    "headers": [
                        (b"content-type", b"text/plain"),
                    ],
                })
                await send({
                    "type": "http.response.body",
                    "body": body,
                })
                return

        await self.app(scope, receive, send)


if __name__ == "__main__":
    app = BearerAuth(mcp.streamable_http_app())

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "10000"))
    )
