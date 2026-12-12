# Asistente de soporte

Servicio que recibe la descripción de un negocio y devuelve una propuesta de
diseño de tablas, con una interfaz web mínima para probarlo. La lógica es
simulada por ahora.

Todos los comandos de este documento se ejecutan desde la carpeta raíz del
repositorio, la que contiene `compose.yml`.

## Requisitos

- Docker con Compose. Compruebe la instalación con `docker compose version`.
- Los puertos 8000 y 8080 libres en el equipo.
- Opcional, para ejecutar los verificadores automáticos: Python 3.13 (la
  versión con la que se desarrolló) y las librerías de `requirements-dev.txt`.

## Configuración

1. Copie el archivo de ejemplo: `cp .env.example .env`. En el símbolo del
   sistema de Windows (CMD), use `copy .env.example .env`.
2. Complete los valores en `.env`. El archivo `.env` no se sube a git. Si
   omite este paso, la solución arranca con los valores por omisión.

- `GEMINI_API_KEY` (secreto, opcional): clave de la API de Gemini, que se
  obtiene en Google AI Studio. Puede quedar vacía: el servicio arranca y
  `/salud` indica "sin clave". En esta versión la clave aún no se utiliza,
  porque la lógica es simulada: solo se informa si está configurada.
- `ENTORNO` (configuración, opcional): lo elige quien ejecuta la solución, y
  puede ser `desarrollo` o `produccion`. Por omisión, `desarrollo`.

Si modifica `.env` con la solución en marcha, ejecute `docker compose up -d`
para que los contenedores se recreen con los valores nuevos.

## Cómo arrancar

```bash
docker compose up -d --build
```

La primera vez se descarga la imagen base y se construyen las dos imágenes,
lo que puede tardar unos minutos. Cuando el comando termine, la solución
queda disponible en estas direcciones:

- API y su documentación: http://127.0.0.1:8000/docs
- Estado de la API: http://127.0.0.1:8000/salud
- Interfaz web: http://127.0.0.1:8080

## Cómo comprobar que funciona

1. `docker compose ps` debe mostrar `api` e `interfaz` en `healthy`. Si
   alguno aparece en `starting`, espere unos segundos y repita el comando.
2. Abra http://127.0.0.1:8080, escriba "Una tienda vende productos" y pulse
   Generar propuesta: debe aparecer un JSON con la lista `tablas`, que
   contiene `clientes`, `productos` y `pedidos`.
3. Verificación automática (requiere Python 3.13). Primero detenga la
   solución con `docker compose down`, porque el verificador la levanta y la
   apaga por su cuenta y necesita los puertos 8000 y 8080 libres. Luego,
   en un entorno virtual de Python (se crea con `python -m venv .venv` y se
   activa según el sistema operativo), instale las librerías y ejecútelo:

   ```bash
   pip install -r requirements-dev.txt
   python verificar_stack.py
   ```

   Debe terminar con "7 de 7 comprobaciones cumplidas". La comprobación
   STK-6 ejecuta contra la API los casos definidos en `casos.py`.
4. Búsqueda de secretos. Con las imágenes ya construidas, ejecute el
   comando para cada una de las dos:

   ```bash
   python buscar_secretos.py asistente-soporte/api:0.3
   python buscar_secretos.py asistente-soporte/interfaz:0.1
   ```

   Cada ejecución debe terminar con "5 de 5 comprobaciones cumplidas".

## Cómo detener

```bash
docker compose down
```

Para confirmar que no quedan restos, `docker compose ps -a` no debe listar
ningún contenedor. Las imágenes se conservan; para eliminarlas también, use
`docker compose down --rmi all`.

## Problemas frecuentes

- **Docker no responde.** El motor de Docker no está en ejecución. Inícielo
  según su sistema operativo (por ejemplo, abriendo Docker Desktop), espere a
  que indique que está en ejecución y repita el comando.
- **Error de puerto en uso.** Si Compose informa `ports are not available`,
  otro programa usa el puerto 8000 o el 8080, o la solución ya está en
  marcha. El texto que sigue al mensaje depende del sistema operativo; en
  Windows termina en `Only one usage of each socket address`. Detenga lo que
  usa el puerto, o cambie el número de la izquierda en `ports` de
  `compose.yml` y actualice este documento. Si la solución ya está en
  marcha, ejecute `docker compose down` primero.
- **`/salud` indica "sin clave".** Es lo esperado si no se definió
  GEMINI_API_KEY en `.env`. Si se definió, recree los contenedores con
  `docker compose up -d`.
- **La interfaz responde 502.** La API no está disponible: revise
  `docker compose logs api`.
- **La interfaz responde 422.** El texto enviado está vacío: escriba una
  descripción.
