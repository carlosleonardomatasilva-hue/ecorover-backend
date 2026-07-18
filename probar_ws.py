import asyncio
import websockets

async def probar():
    uri = "ws://127.0.0.1:8001/ws/comando/"

    async with websockets.connect(uri) as websocket:
        print("Conectado al WebSocket")

        await websocket.send('{"comando":"forward","velocidad":180}')
        print("Comando enviado")

        respuesta = await websocket.recv()
        print("Respuesta:", respuesta)

asyncio.run(probar())
