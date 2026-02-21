import random
import time
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

rooms = {}

def generate_question():
    a = random.randint(1, 20)
    b = random.randint(1, 20)
    return {
        "question": f"{a} + {b}",
        "answer": a + b
    }

@app.websocket("/ws/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str):
    await websocket.accept()

    if room_id not in rooms:
        rooms[room_id] = {
            "players": [],
            "rope_position": 0,
            "question": generate_question(),
            "start_time": time.time()
        }

    room = rooms[room_id]
    room["players"].append(websocket)

    try:
        while True:
            data = await websocket.receive_json()
            answer = int(data["answer"])
            current_time = time.time()

            if answer == room["question"]["answer"]:
                speed = current_time - room["start_time"]
                power = max(1, int(5 - speed))

                room["rope_position"] += power

                room["question"] = generate_question()
                room["start_time"] = time.time()

                for player in room["players"]:
                    await player.send_json({
                        "rope": room["rope_position"],
                        "question": room["question"]["question"]
                    })

    except WebSocketDisconnect:
        room["players"].remove(websocket)