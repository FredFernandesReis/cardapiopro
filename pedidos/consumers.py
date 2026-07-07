from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
import json


class PedidoConsumer(AsyncWebsocketConsumer):
    """WebSocket para atualização em tempo real dos pedidos."""

    async def connect(self):
        self.loja_id = self.scope['url_route']['kwargs']['loja_id']
        self.room_group_name = f'pedidos_loja_{self.loja_id}'

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name,
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name,
        )

    async def receive(self, text_data):
        pass

    async def novo_pedido(self, event):
        await self.send(text_data=json.dumps({
            'type': 'novo_pedido',
            'pedido': event['pedido'],
        }))

    async def status_atualizado(self, event):
        await self.send(text_data=json.dumps({
            'type': 'status_atualizado',
            'pedido': event['pedido'],
        }))
