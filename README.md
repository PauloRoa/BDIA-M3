# Asistente de soporte

Servicio que recibe la descripción de un negocio y devuelve una propuesta de
diseño de tablas, con una interfaz web mínima para probarlo. La lógica es
simulada por ahora.

## Requisitos

- Docker con Compose. Comprueba con `docker compose version`.
- Los puertos 8000 y 8080 libres en tu equipo.
- Opcional, para ejecutar los verificadores: Python 3.13 y las librerías de
  `requirements-dev.txt`.

## Configuración

1. Copia el archivo de ejemplo: `cp .env.example .env`
2. Completa los valores en `.env`. El archivo `.env` no se sube a git.

- `GEMINI_API_KEY` (secreto): clave de la API de Gemini. Puede quedar vacía:
  el servicio arranca y `/salud` dice "sin clave".
- `ENTORNO` (configuración): `desarrollo` o `produccion`. Por omisión,
  `desarrollo`.

## Cómo arrancar

```bash
docker compose up -d --build
```

Cuando termine, la solución queda en estas direcciones:

- API y su documentación: http://127.0.0.1:8000/docs
- Interfaz web: http://127.0.0.1:8080

## Cómo comprobar que funciona

1. `docker compose ps` debe mostrar `api` e `interfaz` en `healthy`.
2. Abre http://127.0.0.1:8080, escribe "Una tienda vende productos" y pulsa
   Generar propuesta: debe aparecer un JSON con la lista `tablas`, que
   contiene `clientes`, `productos` y `pedidos`.
3. Opcional: `python verificar_stack.py` ejecuta siete comprobaciones y
   termina con "7 de 7 comprobaciones cumplidas". Si Python no está
   instalado, omite este paso.

## Cómo detener

```bash
docker compose down
```

## Problemas frecuentes

- **Docker no responde.** Docker Desktop no está iniciado. Ábrelo, espera a
  que indique que está en ejecución y repite el comando.
- **Bind for 0.0.0.0:8000 failed: port is already allocated.** Otro programa
  usa el puerto. Detenlo o cambia el número de la izquierda en `ports` de
  `compose.yml`, y actualiza este README.
- **`/salud` dice "sin clave".** Es normal si no definiste GEMINI_API_KEY en
  `.env`. Si la definiste, recrea los contenedores con `docker compose up -d`.
- **La interfaz responde 502.** La API no está disponible: mira
  `docker compose logs api`.
- **La interfaz responde 422.** El texto enviado está vacío: escribe una
  descripción.