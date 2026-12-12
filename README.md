# Demo de microservicios

Ejemplo sencillo de comunicación síncrona por HTTP y asíncrona con RabbitMQ.
El inventario es fijo: consultar o crear pedidos no reduce el stock.

## Iniciar

Con Docker Desktop y la integración de WSL activados, ejecuta desde esta carpeta:

```bash
docker compose up --build
```

En otra terminal, consulta el inventario y crea un pedido:

```bash
curl http://localhost:8001/stock/laptop
curl -X POST http://localhost:8000/pedidos -H "Content-Type: application/json" -d '{"producto":"laptop","cantidad":1}'
docker compose logs -f servicio-notificaciones
```

Para comprobar que no hay stock:

```bash
curl -X POST http://localhost:8000/pedidos -H "Content-Type: application/json" -d '{"producto":"teclado","cantidad":1}'
```

## Probar el desacoplamiento

1. Detén el consumidor: `docker compose stop servicio-notificaciones`.
2. Ejecuta dos veces el comando de creación de pedidos anterior.
3. Abre http://localhost:15672 con usuario `guest` y contraseña `guest`.
   En **Queues and Streams**, consulta los mensajes acumulados en `pedidos_creados`.
4. Reactiva el consumidor: `docker compose start servicio-notificaciones`.
5. Observa cómo procesa los mensajes: `docker compose logs -f servicio-notificaciones`.

Para detener todo, ejecuta `docker compose down`.
