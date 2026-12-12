# Verificación cruzada del despliegue

Revisor: Natalia Infante - Ing. en Informática

Repositorio revisado: BDIA-M3 (rama main)

Fecha: 2026-12-12

Se siguió únicamente: README.md

Nota de la revisora: se siguió el README, pero algunas comprobaciones de la evidencia (por ejemplo, `git ls-files`, `curl` y la activación del entorno virtual) no figuran en él y se hicieron con conocimiento general.

## Resultado por criterio

- VC-1 (clon limpio): PASA - `git ls-files` en rama main (commit cb6119d): 39 archivos, incluidos Dockerfile, compose.yml, requirements.txt, interfaz/Dockerfile y .env.example; no aparece .env. `docker compose build --no-cache --pull` terminó sin errores y construyó api:0.3 e interfaz:0.1, con instalación de dependencias desde cero.
- VC-2 (configuración documentada): PASA - `cat .env.example` muestra GEMINI_API_KEY (vacía) y ENTORNO=desarrollo; el README explica ambas variables y de dónde sale cada valor. `cp .env.example .env` se ejecutó sin errores y `git status --short` no mostró cambios.
- VC-3 (arranque con un comando): PASA - `docker compose up -d --build` (Docker Compose v5.8.1) construyó ambas imágenes, creó la red, dejó api en Healthy e interfaz en Started, sin pasos adicionales. La construcción usó capas en caché.
- VC-4 (servicios sanos y alcanzables): PASA - `docker compose ps`: api e interfaz en healthy. `curl` a /salud respondió 200 con {"estado":"ok","entorno":"desarrollo","modelo":"sin clave"}; /docs respondió 200 y http://127.0.0.1:8080 respondió 200.
- VC-5 (comportamiento verificable): PASA - Con Python 3.13.0, `python verificar_stack.py` terminó con "7 de 7 comprobaciones cumplidas"; STK-6: 10 de 10 casos en la API. En el navegador, "Una tienda vende productos" devolvió las tablas clientes, productos y pedidos.
- VC-6 (sin secretos y apagado limpio): PASA - `python buscar_secretos.py` terminó con "5 de 5 comprobaciones cumplidas" en asistente-soporte/api:0.3 y en asistente-soporte/interfaz:0.1. Tras `docker compose up -d` y `docker compose down`, `docker compose ps -a` no listó contenedores.

## Hallazgos

- Hallazgo 1 (VC-5): El README no presenta la tabla de casos ni indica en qué archivo está; solo menciona `verificar_stack.py`.
  Decisión: aceptado - Se agregó al README que la tabla de casos está en casos.py y se volvió a verificar desde un clon nuevo (commit d0e32d5).
- Hallazgo 2 (VC-5): El README no escribe el comando para activar el entorno virtual; para continuar se usó `source .venv/Scripts/activate`, que no figura en él.
  Decisión: rechazado - El comando de activación varía según sistema y terminal; el README lo deja general a propósito.
- Hallazgo 3 (VC-6): El README solo indica revisar secretos en la imagen `api`, no en `interfaz`.
  Decisión: aceptado - Se agregó al README el comando para interfaz:0.1 y se volvió a verificar desde un clon nuevo (commit d0e32d5).