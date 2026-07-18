from django.urls import re_path
from .consumers import ComandoVehiculoConsumer

websocket_urlpatterns = [
    re_path(r"ws/comando/$", ComandoVehiculoConsumer.as_asgi()),
]