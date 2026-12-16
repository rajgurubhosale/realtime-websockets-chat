from email.mime import text

from fastapi import FastAPI,Form,WebSocket,WebSocketDisconnect
from fastapi.responses import HTMLResponse,FileResponse
from pathlib import Path
import uvicorn
from contextlib import asynccontextmanager
import json


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.users = []
    yield 

app = FastAPI(title="Real-time Chat", version="1.0.0", lifespan=lifespan)



FRONTEND = Path(__file__).parent.parent / "frontend"

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/")
def welcome():
    return {"message": f"welcome to realtime chat application"}


@app.post("/login")
def login(user_name: str = Form()):
    user_name = user_name.strip()
    html = (FRONTEND / "chat_app.html").read_text(encoding="utf-8")
    html = html.replace("__USER__", json.dumps(user_name))
    return HTMLResponse(html)


@app.websocket("/ws")
async def ws_msg(websocket:WebSocket):
    # accept the ws connection

    await websocket.accept()

    app.state.users.append(websocket)

    try:
        while True:
            data = await websocket.receive_json()

            for user in app.state.users:
                username = data.get("username")
                text = data.get("message")
                await user.send_text(username + ": " + text)
    except WebSocketDisconnect:
        app.state.users.remove(websocket)
        print("user left")



if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000,)