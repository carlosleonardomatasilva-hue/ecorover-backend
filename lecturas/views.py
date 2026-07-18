from datetime import datetime
from zoneinfo import ZoneInfo

from rest_framework.response import Response
from rest_framework.views import APIView

from .mongodb import lecturas, comandos


ZONA_MEXICO = ZoneInfo("America/Mexico_City")


def convertir_fecha_mexico(fecha):
    if not fecha:
        return None

    if fecha.tzinfo is None:
        fecha = fecha.replace(tzinfo=ZoneInfo("UTC"))

    return fecha.astimezone(ZONA_MEXICO).isoformat()


class LecturasAPI(APIView):

    def get(self, request):
        try:
            page = int(request.GET.get("page", 1))
            limit = int(request.GET.get("limit", 20))

            if page < 1:
                page = 1

            if limit < 1:
                limit = 20

            if limit > 10000:
                limit = 10000

            skip = (page - 1) * limit

            total = lecturas.count_documents({})

            cursor = (
                lecturas
                .find()
                .sort("fecha", -1)
                .skip(skip)
                .limit(limit)
            )

            datos = []

            for lectura in cursor:
                lectura["_id"] = str(lectura["_id"])

                if "fecha" in lectura:
                    lectura["fecha"] = convertir_fecha_mexico(lectura["fecha"])

                datos.append(lectura)

            total_paginas = (total + limit - 1) // limit

            return Response({
                "page": page,
                "limit": limit,
                "total": total,
                "total_paginas": total_paginas,
                "datos": datos
            })

        except Exception as e:
            return Response({
                "error": "Error al obtener lecturas",
                "detalle": str(e)
            }, status=500)

    def post(self, request):
        lectura = {
            "dispositivo": request.data.get("dispositivo", "EcoRover01"),
            "temperatura": request.data.get("temperatura"),
            "humedad": request.data.get("humedad"),
            "estado": request.data.get("estado", "Activo"),
            "rssi": request.data.get("rssi"),
            "fecha": datetime.now(ZONA_MEXICO)
        }

        resultado = lecturas.insert_one(lectura)

        return Response({
            "mensaje": "Lectura guardada",
            "id": str(resultado.inserted_id),
            "fecha": convertir_fecha_mexico(lectura["fecha"])
        }, status=201)


class ComandoVehiculoAPI(APIView):

    def post(self, request):
        comando = request.data.get("comando", "stop")
        velocidad = request.data.get("velocidad", 180)

        comandos_validos = [
            "forward",
            "backward",
            "left",
            "right",
            "stop"
        ]

        if comando not in comandos_validos:
            return Response({
                "error": "Comando invalido",
                "comandos_validos": comandos_validos
            }, status=400)

        try:
            velocidad = int(velocidad)
        except:
            velocidad = 180

        velocidad = max(100, min(255, velocidad))

        comandos.delete_many({
            "dispositivo": "EcoRover01"
        })

        fecha_actual = datetime.now(ZONA_MEXICO)

        comandos.insert_one({
            "dispositivo": "EcoRover01",
            "comando": comando,
            "velocidad": velocidad,
            "fecha": fecha_actual
        })

        return Response({
            "mensaje": "Comando actualizado",
            "dispositivo": "EcoRover01",
            "comando": comando,
            "velocidad": velocidad,
            "fecha": convertir_fecha_mexico(fecha_actual)
        }, status=200)


class ComandoActualAPI(APIView):

    def get(self, request):
        comando_actual = comandos.find_one(
            {"dispositivo": "EcoRover01"},
            sort=[("fecha", -1)]
        )

        if not comando_actual:
            return Response({
                "dispositivo": "EcoRover01",
                "comando": "stop",
                "velocidad": 180,
                "fecha": None
            })

        return Response({
            "dispositivo": comando_actual.get("dispositivo", "EcoRover01"),
            "comando": comando_actual.get("comando", "stop"),
            "velocidad": comando_actual.get("velocidad", 180),
            "fecha": convertir_fecha_mexico(comando_actual.get("fecha"))
        })

