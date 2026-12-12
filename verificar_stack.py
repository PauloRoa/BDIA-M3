# verificar_stack.py
# Verificador de la composición de servicios (STK-1 a STK-7): levanta la API y la interfaz
# con Docker Compose, comprueba de punta a punta que funcionan y las apaga siempre al terminar.
# Se ejecuta desde la raíz del repositorio, con los puertos 8000 y 8080 libres.

import json
import subprocess
import sys

import httpx2

# Reutiliza la tabla de casos del bloque anterior: la misma que ya se probó contra la API local.
from casos import CASOS, ejecutar_caso

# Direcciones desde la máquina: la API en el 8000 y la interfaz en el 8080 (ver compose.yml).
API = "http://127.0.0.1:8000"
INTERFAZ = "http://127.0.0.1:8080"
# Texto de prueba que se envía a la interfaz: una descripción de negocio, como la que usaría una persona.
PREGUNTA = "Una tienda vende productos"


# Ejecuta "docker compose <args>" y devuelve (código de salida, salida de texto).
def compose(*args):
    r = subprocess.run(
        ["docker", "compose", *args],
        capture_output=True,
        text=True,
        # En Windows el texto se decodifica con la página de códigos local; forzar UTF-8 evita
        # errores si Docker imprime caracteres especiales en su salida.
        encoding="utf-8",
        errors="replace",
    )
    return r.returncode, (r.stdout + r.stderr).strip()


# Devuelve la última línea no vacía de una salida, recortada, para usarla como mensaje de error.
def ultima_linea(texto):
    lineas = [ln for ln in texto.splitlines() if ln.strip()]
    return lineas[-1][:150] if lineas else "sin mensaje"


# STK-1: compose.yml es válido. Se usa --quiet para validar sin imprimir los valores resueltos
# (podrían incluir una clave real).
def configuracion_valida():
    codigo, texto = compose("config", "--quiet")
    if codigo != 0:
        return False, ultima_linea(texto)
    return True, "compose.yml es valido"


# STK-2: construye las imágenes y levanta los servicios. --wait hace que "up" no termine hasta
# que los servicios estén sanos; sin él, STK-3 podría ejecutarse antes de que arranquen.
def arranca():
    codigo, texto = compose(
        "up", "-d", "--build", "--wait", "--wait-timeout", "120"
    )
    if codigo != 0:
        return False, ultima_linea(texto)
    return True, "docker compose up --wait termino sin errores"


# STK-3: todos los servicios están en estado "healthy" (su HEALTHCHECK responde).
def servicios_sanos():
    _, texto = compose("ps", "--format", "json")
    # "ps --format json" entrega un objeto JSON por línea, uno por servicio.
    filas = [json.loads(ln) for ln in texto.splitlines() if ln]
    # Se usa Health si existe; si no, el estado general del contenedor (por ejemplo "running").
    estados = {f["Service"]: f["Health"] or f["State"] for f in filas}
    # La lista no puede estar vacía: sin servicios, "todos sanos" sería verdadero por vacuidad.
    ok = bool(estados) and set(estados.values()) == {"healthy"}
    return ok, f"servicios: {estados}"


# STK-4: la API responde 200 en /salud desde fuera de Docker (puerto 8000 publicado).
def api_responde():
    r = httpx2.get(API + "/salud", timeout=5)
    return r.status_code == 200, f"GET {API}/salud -> {r.json()}"


# STK-5: la interfaz alcanza a la API por la red interna de Compose (http://api:8000) y devuelve
# las tablas. Si falla mientras STK-4 pasa, el problema está en la dirección que usa la interfaz.
def interfaz_llega_a_api():
    r = httpx2.get(
        INTERFAZ + "/preguntar", params={"texto": PREGUNTA}, timeout=5
    )
    ok = r.status_code == 200 and "tablas" in r.json()
    return ok, f"estado {r.status_code}: {r.text[:60]}"


# STK-6: los casos de la unidad anterior pasan contra la API ya publicada en el contenedor.
def casos_pasan():
    with httpx2.Client(base_url=API, timeout=10) as cliente:
        resultados = [ejecutar_caso(cliente, c) for c in CASOS]
    # Cada resultado es (ok, estado, cuerpo): solo se cuenta el primer valor.
    bien = sum(1 for ok, _, _ in resultados if ok)
    return bien == len(CASOS), f"{bien} de {len(CASOS)} casos en la API"


# STK-7: "down" no deja ningún contenedor del proyecto (ps -q lista solo los identificadores).
def baja_limpia():
    compose("down")
    _, restantes = compose("ps", "-q")
    return restantes == "", "no queda ningun contenedor del proyecto"


# (identificador, descripción, función). El orden importa: STK-1 y STK-2 son precondiciones
# del resto, porque sin servicios arrancados las demás fallarían todas por la misma causa.
COMPROBACIONES = [
    ("STK-1", "compose.yml valido", configuracion_valida),
    ("STK-2", "los servicios arrancan", arranca),
    ("STK-3", "todos los servicios sanos", servicios_sanos),
    ("STK-4", "la API responde", api_responde),
    ("STK-5", "la interfaz llega a la API", interfaz_llega_a_api),
    ("STK-6", "la tabla de casos pasa", casos_pasan),
    ("STK-7", "se apaga sin dejar restos", baja_limpia),
]


# Corre las comprobaciones, imprime una línea por cada una y apaga la composición al final.
def ejecutar():
    cumplidas = 0
    try:
        for i, (id_, descripcion, prueba) in enumerate(COMPROBACIONES):
            try:
                ok, evidencia = prueba()
            except Exception as error:
                # Un error inesperado cuenta como FALLA y no corta el resto del script.
                ok, evidencia = False, f"error: {error!r}"
            estado = "PASA " if ok else "FALLA"
            print(f"{estado} {id_} {descripcion} -> {evidencia}")
            cumplidas += 1 if ok else 0
            # Si fallan STK-1 o STK-2 no tiene sentido seguir: no hay servicios que comprobar.
            if i <= 1 and not ok:
                break
    finally:
        # Se apaga pase lo que pase (éxito, falla o error): el script no deja contenedores vivos.
        compose("down")
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    # Código de salida 0 si cumple todo y 1 si no, para poder usarlo en automatizaciones.
    sys.exit(0 if ejecutar() else 1)