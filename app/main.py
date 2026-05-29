from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import json

app = FastAPI()

clients = set()

@app.get('/')
def root():
    return {'status': 'ok'}

@app.websocket('/ws')
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    clients.add(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Echo received message to all clients (placeholder)
            payload = json.loads(data)
            for client in list(clients):
                try:
                    await client.send_text(json.dumps(payload))
                except Exception:
                    clients.discard(client)
    except WebSocketDisconnect:
        clients.discard(websocket)
