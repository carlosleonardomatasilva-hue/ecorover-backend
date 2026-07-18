import json
from datetime import datetime
from zoneinfo import ZoneInfo

from channels.generic.websocket import AsyncWebsocketConsumer

from .mongodb import comandos


ZONA_MEXICO = ZoneInfo("America/Mexico_City")


def convertir_fecha_mexico(fecha):
    if not fecha:
        return None

    if fecha.tzinfo is None:
        fecha = fecha.replace(tzinfo=ZoneInfo("UTC"))

    return fecha.astimezone(ZONA_MEXICO).isoformat()


class ComandoVehiculoConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        await self.channel_layer.group_add(
            "ecorover_comandos",
            self.channel_name
        )

        await self.accept()

        await self.send(text_data=json.dumps({
            "mensaje": "WebSocket conectado",
            "dispositivo": "EcoRover01"
        }))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            "ecorover_comandos",
            self.channel_name
        )

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
        except:
            await self.send(text_data=json.dumps({
                "error": "JSON invalido"
            }))
            return

        comando = data.get("comando", "stop")
        velocidad = data.get("velocidad", 180)

        comandos_validos = [
            "forward",
            "backward",
            "left",
            "right",
            "stop"
        ]

        if comando not in comandos_validos:
            await self.send(text_data=json.dumps({
                "error": "Comando invalido",
                "comandos_validos": comandos_validos
            }))
            return

        try:
            velocidad = int(velocidad)
        except:
            velocidad = 180

        velocidad = max(100, min(255, velocidad))

        fecha_actual = datetime.now(ZONA_MEXICO)

        comandos.delete_many({
            "dispositivo": "EcoRover01"
        })

        comandos.insert_one({
            "dispositivo": "EcoRover01",
            "comando": comando,
            "velocidad": velocidad,
            "fecha": fecha_actual
        })

        mensaje = {
            "dispositivo": "EcoRover01",
            "comando": comando,
            "velocidad": velocidad,
            "fecha": convertir_fecha_mexico(fecha_actual)
        }

        await self.channel_layer.group_send(
            "ecorover_comandos",
            {
                "type": "enviar_comando",
                "mensaje": mensaje
            }
        )

    async def enviar_comando(self, event):
        await self.send(text_data=json.dumps(event["mensaje"]))