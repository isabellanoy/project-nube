# Demo de microservicios

Ejemplo de comunicación síncrona por HTTP y asíncrona con RabbitMQ. El
inventario es fijo: crear pedidos no reduce el stock.

## 1. Iniciar el proyecto

Abre Docker Desktop y activa su integración con WSL. En una terminal de Ubuntu,
entra en la carpeta del proyecto y ejecuta:

```bash
cd /ruta/al/proyecto
docker compose up --build
```

El comando construye las imágenes y levanta los cuatro contenedores. La primera
vez puede tardar varios minutos. Deja esta terminal abierta para ver los logs.

Abre otra terminal de Ubuntu, entra en la misma carpeta y comprueba el estado:

```bash
cd /ruta/al/proyecto
docker compose ps
```

Deben aparecer los cuatro servicios en ejecución y RabbitMQ con estado
`healthy`. Usa esta segunda terminal para los comandos siguientes.

## 2. Consultar el inventario

```bash
curl http://localhost:8001/stock/laptop
```

La petición consulta directamente al servicio de inventario. La respuesta debe
ser:

```json
{"producto":"laptop","stock":5}
```

También puedes consultar `mouse` (10) y `teclado` (0). Para probar un producto
inexistente:

```bash
curl -i http://localhost:8001/stock/monitor
```

La opción `-i` muestra el estado HTTP: en este caso, **404**.

## 3. Crear un pedido

```bash
curl -X POST http://localhost:8000/pedidos \
  -H "Content-Type: application/json" \
  -d '{"producto":"laptop","cantidad":1}'
```

Pedidos consulta a inventario por HTTP y espera su respuesta. Si hay stock,
publica el pedido en RabbitMQ y devuelve una respuesta como:

```json
{"mensaje":"Pedido creado","pedido":{"id":"...","producto":"laptop","cantidad":1}}
```

El `id` cambia en cada pedido.

## 4. Ver la notificación

```bash
docker compose logs -f servicio-notificaciones
```

Este comando muestra los logs del consumidor y sigue mostrando los nuevos
mensajes. Tras unos dos segundos por pedido, aparece algo como:

```text
Notificación enviada: pedido ... de 1 x laptop
```

Pulsa **Ctrl+C** para salir de los logs sin detener los servicios.

## 5. Probar un pedido sin stock

```bash
curl -i -X POST http://localhost:8000/pedidos \
  -H "Content-Type: application/json" \
  -d '{"producto":"teclado","cantidad":1}'
```

Como el teclado tiene stock 0, la respuesta es **HTTP 400** y contiene
`{"detail":"Stock insuficiente"}`. No se publica una notificación.

## 6. Probar el desacoplamiento

Detén solo el consumidor de notificaciones:

```bash
docker compose stop servicio-notificaciones
```

Crea dos pedidos ejecutando el siguiente comando **dos veces**:

```bash
curl -X POST http://localhost:8000/pedidos \
  -H "Content-Type: application/json" \
  -d '{"producto":"mouse","cantidad":1}'
```

Pedidos sigue funcionando y RabbitMQ guarda los mensajes aunque el consumidor
esté detenido.

Abre el panel de RabbitMQ desde Ubuntu/WSL:

```bash
explorer.exe http://localhost:15672
```

También puedes abrir [http://localhost:15672](http://localhost:15672) en tu
navegador. Inicia sesión con usuario `guest` y contraseña `guest`; entra en
**Queues and Streams** y abre `pedidos_creados`. Debes ver dos mensajes listos
para consumir; la interfaz puede tardar unos segundos en actualizarse.

Reactiva el consumidor y observa cómo procesa los pedidos:

```bash
docker compose start servicio-notificaciones
docker compose logs -f servicio-notificaciones
```

Verás ambas notificaciones, aproximadamente una cada dos segundos. La cola
volverá a quedar vacía. Pulsa **Ctrl+C** para salir de los logs.

## 7. Detener el proyecto

```bash
docker compose down
```

Este comando detiene y elimina los contenedores y la red de la demo. Los mensajes
pendientes se pierden al eliminar el contenedor de RabbitMQ.
