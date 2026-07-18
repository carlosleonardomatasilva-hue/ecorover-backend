from pymongo import MongoClient
from django.conf import settings

cliente = MongoClient(settings.MONGODB_URI)
base_datos = cliente[settings.MONGODB_DATABASE]
lecturas = base_datos["lecturas"]
comandos = base_datos["comandos"]
