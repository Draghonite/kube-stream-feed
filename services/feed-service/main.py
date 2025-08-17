import os
import json
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from confluent_kafka import Consumer
from typing import List
from concurrent.futures import ThreadPoolExecutor

# --- Connection Manager for WebSockets ---
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"New client connected. Total clients: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        print(f"Client disconnected. Total clients: {len(self.active_connections)}")

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()
app = FastAPI()

# --- WebSocket Endpoint ---
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# --- Kafka Consumer Loop for Confluent Cloud ---
def kafka_consumer_loop():
    kafka_config = {
        'bootstrap.servers': os.environ.get("KAFKA_BOOTSTRAP_SERVERS"),
        'sasl.mechanisms': 'PLAIN',
        'security.protocol': 'SASL_SSL',
        'sasl.username': os.environ.get("KAFKA_API_KEY"),
        'sasl.password': os.environ.get("KAFKA_API_SECRET"),
        'group.id': 'feed-group-1',
        'auto.offset.reset': 'earliest'
    }
    consumer = Consumer(kafka_config)
    consumer.subscribe(['posts_topic'])
    
    print("✅ Kafka Consumer thread is running...")
    
    while True:
        msg = consumer.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            print(f"Consumer error: {msg.error()}")
            continue

        post_data = json.loads(msg.value().decode('utf-8'))
        print(f"--> Kafka message received. Pushing to clients: {post_data}")
        asyncio.run(manager.broadcast(json.dumps(post_data)))

    consumer.close()

@app.on_event("startup")
async def startup_event():
    loop = asyncio.get_event_loop()
    executor = ThreadPoolExecutor(max_workers=1)
    loop.run_in_executor(executor, kafka_consumer_loop)

# --- Root Endpoint ---
@app.get("/")
def read_root():
    return {"Hello": "Feed Service"}
