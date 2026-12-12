import json
import os
import time
from urllib.parse import quote
from uuid import uuid4

import pika
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()
inventario_url = os.environ["INVENTARIO_URL"]
rabbitmq_host = os.environ["RABBITMQ_HOST"]


class Pedido(BaseModel):
    producto: str = Field(min_length=1)
    cantidad: int = Field(gt=0)


def conectar_rabbitmq():
    for intento in range(1, 11):
        try:
            return pika.BlockingConnection(pika.ConnectionParameters(host=rabbitmq_host))
        except pika.exceptions.AMQPConnectionError:
            print(f"No se pudo conectar a RabbitMQ (intento {intento}/10)", flush=True)
            if intento == 10:
                raise
            time.sleep(3)


@app.post("/pedidos")
def crear_pedido(datos: Pedido):
    try:
        respuesta = requests.get(
            f"{inventario_url}/stock/{quote(datos.producto, safe='')}", timeout=5
        )
        if respuesta.status_code == 404:
            raise HTTPException(status_code=404, detail="Producto no encontrado")
        respuesta.raise_for_status()
    except requests.RequestException as error:
        raise HTTPException(status_code=503, detail="Inventario no disponible") from error

    if respuesta.json()["stock"] < datos.cantidad:
        raise HTTPException(status_code=400, detail="Stock insuficiente")

    pedido = {"id": str(uuid4()), "producto": datos.producto, "cantidad": datos.cantidad}
    try:
        conexion = conectar_rabbitmq()
        try:
            canal = conexion.channel()
            canal.queue_declare(queue="pedidos_creados", durable=True)
            canal.confirm_delivery()
            canal.basic_publish(
                exchange="",
                routing_key="pedidos_creados",
                body=json.dumps(pedido, ensure_ascii=False).encode("utf-8"),
                properties=pika.BasicProperties(delivery_mode=2),
                mandatory=True,
            )
        finally:
            if conexion.is_open:
                conexion.close()
    except pika.exceptions.AMQPError as error:
        raise HTTPException(status_code=503, detail="RabbitMQ no disponible") from error

    return {"mensaje": "Pedido creado", "pedido": pedido}
