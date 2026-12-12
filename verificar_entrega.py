# verificar_entrega.py
# Verificador de la entrega completa (ENT-1 a ENT-7): revisa la composición, el README,
# el registro de la verificación cruzada y que no haya secretos en el repositorio.
# Se ejecuta desde la raíz del repositorio. Complementa a los verificadores anteriores,
# que revisan el Dockerfile, la imagen y la composición en marcha.

import json
import re
import subprocess
import sys
from pathlib import Path

# Secciones que el README debe tener, con el título exacto (nivel "## ").
SECCIONES = (
    "Requisitos",
    "Configuración",
    "Cómo arrancar",
    "Cómo comprobar que funciona",
    "Cómo detener",
    "Problemas frecuentes",
)
# Criterios de la verificación cruzada: VC-1 a VC-6.
CRITERIOS = [f"VC-{n}" for n in range(1, 7)]
ESTADOS = ("PASA", "FALLA")
# Decisiones válidas del autor sobre cada hallazgo del revisor.
DECISIONES = ("aceptado", "rechazado", "aplazado")
RUTA_REVISION = Path("docs/verificacion_cruzada.md")


# Devuelve el texto de un archivo, o None si no existe (cada comprobación decide qué hacer).
def leer(ruta):
    ruta = Path(ruta)
    return ruta.read_text(encoding="utf-8") if ruta.exists() else None


# Devuelve la composición ya resuelta como diccionario, o None si no se puede leer.
# El JSON se procesa en memoria y nunca se imprime: contiene los valores del .env.
def configuracion():
    r = subprocess.run(
        ["docker", "compose", "config", "--format", "json"],
        capture_output=True,
        text=True,
        # Se fuerza UTF-8 porque la ruta del proyecto puede traer tildes (Windows).
        encoding="utf-8",
        errors="replace",
    )
    return json.loads(r.stdout) if r.returncode == 0 else None


# ENT-1: la composición tiene al menos dos servicios, ninguno con "latest" y alguno con depends_on.
def composicion_valida():
    datos = configuracion()
    if datos is None:
        return False, "docker compose config no pudo leer compose.yml"
    servicios = datos["services"]
    if len(servicios) < 2:
        return False, f"hay {len(servicios)} servicio(s) y se piden 2"
    # Una imagen con :latest cambia sin aviso y el despliegue deja de ser reproducible.
    con_latest = [
        n
        for n, s in servicios.items()
        if s.get("image", "").endswith(":latest")
    ]
    if con_latest:
        return False, f"imagen con latest en: {con_latest}"
    dependencias = [
        n for n, s in servicios.items() if "depends_on" in s
    ]
    if not dependencias:
        return False, "ningun servicio declara depends_on"
    return True, f"servicios {sorted(servicios)} con depends_on"


# ENT-2: el README tiene las seis secciones, con el título exacto.
def readme_con_secciones():
    texto = leer("README.md")
    if texto is None:
        return False, "no existe README.md"
    # Títulos de nivel 2 ("## ..."), uno por línea.
    titulos = re.findall(r"^## (.+)$", texto, re.MULTILINE)
    faltan = [s for s in SECCIONES if s not in titulos]
    if faltan:
        return False, f"faltan secciones: {faltan}"
    return True, f"las {len(SECCIONES)} secciones estan"


# ENT-3: cada variable de .env.example aparece escrita en el README.
def variables_documentadas():
    ejemplo, readme = leer(".env.example"), leer("README.md")
    if ejemplo is None or readme is None:
        return False, "falta .env.example o README.md"
    # Nombres a la izquierda del "=" al inicio de línea; los comentarios (#) quedan fuera.
    nombres = re.findall(r"^([A-Z][A-Z0-9_]*)=", ejemplo, re.MULTILINE)
    sin_doc = [n for n in nombres if n not in readme]
    if sin_doc:
        return False, f"variables sin explicar en el README: {sin_doc}"
    return True, f"el README explica {nombres}"


# ENT-4: todo archivo que el README nombra existe en el repositorio.
def archivos_existentes():
    readme = leer("README.md")
    if readme is None:
        return False, "no existe README.md"
    # Nombre con ruta opcional y una extensión conocida. El lookbehind evita tomar
    # fragmentos de otras palabras o de direcciones web. Se busca desde la raíz del repo,
    # por eso en el README conviene escribir la ruta completa (servicio/main.py).
    patron = (
        r"(?<![\w/.:-])[\w./-]+\.(?:py|md|yml|yaml|txt|json|example)\b"
    )
    citados = sorted(set(re.findall(patron, readme)))
    faltan = [a for a in citados if not Path(a).exists()]
    if faltan:
        return False, f"el README cita archivos que no existen: {faltan}"
    return True, f"existen los {len(citados)} archivos que cita"


# ENT-5: cada puerto que la composición publica aparece en el README.
def puertos_documentados():
    readme = leer("README.md")
    datos = configuracion()
    if readme is None or datos is None:
        return False, "falta README.md o la composicion no se pudo leer"
    # Puertos de la máquina (lado izquierdo de "ports"), sin repetir.
    puertos = sorted(
        {
            str(p["published"])
            for s in datos["services"].values()
            for p in s.get("ports", [])
            if p.get("published")
        }
    )
    # El número debe aparecer completo: 8000 no cuenta si solo aparece dentro de 18000.
    sin_doc = [p for p in puertos if not re.search(rf"(?<!\d){p}(?!\d)", readme)]
    if sin_doc:
        return False, f"puertos sin documentar: {sin_doc}"
    return True, f"el README documenta los puertos {puertos}"


# ENT-6: el registro de la verificación cruzada tiene el formato exigido.
def revision_valida():
    texto = leer(RUTA_REVISION)
    if texto is None:
        return False, f"no existe {RUTA_REVISION}"
    errores = []
    # Encabezado: quién revisó, qué repositorio y cuándo.
    for campo in ("Revisor", "Repositorio revisado", "Fecha"):
        if not re.search(rf"^{campo}: .+$", texto, re.MULTILINE):
            errores.append(f"falta '{campo}:'")
    # Declaración de que el revisor no usó otra ayuda: si no, la revisión no es válida.
    if "Se siguió únicamente: README.md" not in texto:
        errores.append("falta 'Se siguió únicamente: README.md'")
    # Resultado de cada criterio: "- VC-n (nombre): PASA|FALLA - evidencia".
    estados = {}
    for c in CRITERIOS:
        m = re.search(rf"^- {c} \([^)]*\): (\w+) - .+$", texto, re.M)
        if not m or m.group(1) not in ESTADOS:
            errores.append(f"{c} sin resultado PASA o FALLA")
        else:
            estados[c] = m.group(1)
    # Hallazgos: la línea "- Hallazgo n (VC-k): ..." y, justo debajo y con dos espacios
    # de sangría, "  Decisión: <decisión> - motivo". Una línea en blanco entre ambas rompe el formato.
    hallazgos = re.findall(
        r"^- Hallazgo \d+ \((VC-\d)\): .+\n  Decisión: (\w+) - .+$",
        texto,
        re.MULTILINE,
    )
    for _, decision in hallazgos:
        if decision not in DECISIONES:
            errores.append(f"decision invalida: {decision}")
    # Un criterio en FALLA sin hallazgo no le sirve al autor: no dice qué corregir.
    citados = {c for c, _ in hallazgos}
    for c, estado in estados.items():
        if estado == "FALLA" and c not in citados:
            errores.append(f"{c} falla y no tiene hallazgo")
    # Sin hallazgos, el archivo debe decirlo expresamente: distingue una revisión limpia de una incompleta.
    if "Sin hallazgos" not in texto and not hallazgos:
        errores.append("sin hallazgos ni la frase 'Sin hallazgos'")
    if errores:
        return False, "; ".join(errores)
    return (
        True,
        f"{len(estados)} criterios y {len(hallazgos)} hallazgos",
    )


# ENT-7: buscar_secretos.py cumple sus 5 comprobaciones sobre el repositorio.
def sin_secretos():
    r = subprocess.run(
        [sys.executable, "buscar_secretos.py"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    # La última línea resume el resultado ("5 de 5 ..."); el código de salida decide el PASA.
    ultima = r.stdout.strip().splitlines()[-1] if r.stdout else ""
    return r.returncode == 0, ultima or "buscar_secretos.py fallo"


# (identificador, descripción, función).
COMPROBACIONES = [
    ("ENT-1", "composicion con dos servicios", composicion_valida),
    ("ENT-2", "README con las secciones", readme_con_secciones),
    ("ENT-3", "variables explicadas", variables_documentadas),
    ("ENT-4", "archivos citados existen", archivos_existentes),
    ("ENT-5", "puertos documentados", puertos_documentados),
    ("ENT-6", "verificacion cruzada registrada", revision_valida),
    ("ENT-7", "sin secretos", sin_secretos),
]


# Corre todas las comprobaciones e imprime una línea por cada una, sin detenerse en la primera falla.
def ejecutar():
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            # Un error inesperado cuenta como FALLA y no corta el resto del script.
            ok, evidencia = False, f"error: {error!r}"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    # Código de salida 0 si cumple todo y 1 si no, para poder usarlo en automatizaciones.
    sys.exit(0 if ejecutar() else 1)