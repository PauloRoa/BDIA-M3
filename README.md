# Asistente de soporte

Servicio que recibe la descripción de un negocio y devuelve una propuesta de
diseño de tablas, con una interfaz web mínima para probarlo. La lógica es
simulada por ahora.

## Requisitos

- Docker con Compose. Compruebe la instalación con `docker compose version`.
- Los puertos 8000 y 8080 libres en el equipo.
- Opcional, para ejecutar el verificador automático: Python 3.13 y las
  librerías de `requirements-dev.txt`.

## Configuración

1. Copie el archivo de ejemplo: `cp .env.example .env`
2. Complete los valores en `.env`. El archivo `.env` no se sube a git.

- `GEMINI_API_KEY` (secreto): clave de la API de Gemini. Puede quedar vacía:
  el servicio arranca y `/salud` indica "sin clave".
- `ENTORNO` (configuración): `desarrollo` o `produccion`. Por omisión,
  `desarrollo`.

## Cómo arrancar

```bash
docker compose up -d --build
```

La primera vez se descarga la imagen base y se construyen las dos imágenes,
lo que puede tardar unos minutos. Cuando el comando termine, la solución
queda disponible en estas direcciones:

- API y su documentación: http://127.0.0.1:8000/docs
- Interfaz web: http://127.0.0.1:8080

## Cómo comprobar que funciona

1. `docker compose ps` debe mostrar `api` e `interfaz` en `healthy`. Si
   alguno aparece en `starting`, espere unos segundos y repita el comando.
2. Abra http://127.0.0.1:8080, escriba "Una tienda vende productos" y pulse
   Generar propuesta: debe aparecer un JSON con la lista `tablas`, que
   contiene `clientes`, `productos` y `pedidos`.
3. Verificación automática (requiere Python 3.13). Primero detenga la
   solución con `docker compose down`, porque el verificador la levanta y la
   apaga por su cuenta y necesita los puertos 8000 y 8080 libres. Luego
   instale las librerías y ejecútelo:

   ```bash
   pip install -r requirements-dev.txt
   python verificar_stack.py
   ```

   Debe terminar con "7 de 7 comprobaciones cumplidas".

## Cómo detener

```bash
docker compose down
```

## Problemas frecuentes

- **Docker no responde.** Docker Desktop no está iniciado. Ábralo, espere a
  que indique que está en ejecución y repita el comando.
- **Bind for 0.0.0.0:8000 failed: port is already allocated.** Otro programa
  usa el puerto. Deténgalo o cambie el número de la izquierda en `ports` de
  `compose.yml`, y actualice este documento.
- **`/salud` indica "sin clave".** Es lo esperado si no se definió
  GEMINI_API_KEY en `.env`. Si se definió, recree los contenedores con
  `docker compose up -d`.
- **La interfaz responde 502.** La API no está disponible: revise
  `docker compose logs api`.
- **La interfaz responde 422.** El texto enviado está vacío: escriba una
  descripción.