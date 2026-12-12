import json
import os
import time

import pika

rabbitmq_host = os.environ["RABBITMQ_HOST"]


def notificar(canal, metodo, propiedades, cuerpo):
    pedido = json.loads(cuerpo)
    time.sleep(2)
    print(
        f"Notificación enviada: pedido {pedido['id']} de "
        f"{pedido['cantidad']} x {pedido['producto']}",
        flush=True,
    )
    canal.basic_ack(delivery_tag=metodo.delivery_tag)


for intento in range(1, 11):
    try:
        conexion = pika.BlockingConnection(pika.ConnectionParameters(host=rabbitmq_host))
        break
    except pika.exceptions.AMQPConnectionError:
        print(f"No se pudo conectar a RabbitMQ (intento {intento}/10)", flush=True)
        if intento == 10:
            raise
        time.sleep(3)

canal = conexion.channel()
canal.queue_declare(queue="pedidos_creados", durable=True)
canal.basic_qos(prefetch_count=1)
canal.basic_consume(queue="pedidos_creados", on_message_callback=notificar)
print("Esperando pedidos", flush=True)
canal.start_consuming()
