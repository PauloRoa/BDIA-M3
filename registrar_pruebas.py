import sys
from datetime import datetime
from pathlib import Path

import httpx2

from casos import CASOS, ejecutar_caso
from servicio import logica

URL_BASE = "http://127.0.0.1:8000"
TIMEOUT = 30
ARCHIVO = Path("docs/registro_pruebas.md")


def verificar_cobertura(casos):
    validos = [c for c in casos if c["id"].startswith("V-")]
    invalidos = [c for c in casos if c["id"].startswith("I-")]
    faltantes = {404, 405, 422} - {c["estado"] for c in invalidos}
    ok = len(validos) >= 3 and len(invalidos) >= 5 and not faltantes
    return ok, (
        f"{len(validos)} válidos (mín. 3), {len(invalidos)} inválidos (mín. 5), "
        f"estados faltantes: {sorted(faltantes) or 'ninguno'}"
    )


def ejecutar():
    resultados = []
    with httpx2.Client(base_url=URL_BASE, timeout=TIMEOUT) as cliente:
        for caso in CASOS:
            ok, evidencia = ejecutar_caso(cliente, caso)
            resultados.append((caso, ok, evidencia))
    return resultados


def escribir_registro(resultados):
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M")
    estado_logica = "simulada" if getattr(logica, "SIMULADA", False) else "real"
    lineas = [
        "# Registro de pruebas del servicio",
        "",
        f"Última ejecución: {ahora}. Servicio probado en {URL_BASE} con `registrar_pruebas.py`.",
        f"Lógica de generación: {estado_logica}.",
        "",
        "| Id | Descripción | Petición | Resultado | Evidencia |",
        "|---|---|---|---|---|",
    ]
    for caso, ok, evidencia in resultados:
        lineas.append(
            f"| {caso['id']} | {caso['descripcion']} | {caso['metodo']} {caso['ruta']} "
            f"| {'PASA' if ok else 'FALLA'} | {evidencia} |"
        )
    ARCHIVO.parent.mkdir(exist_ok=True)
    ARCHIVO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main():
    ok_cobertura, evidencia_cobertura = verificar_cobertura(CASOS)
    print(f"{'PASA ' if ok_cobertura else 'FALLA'}  cobertura  {evidencia_cobertura}")
    try:
        resultados = ejecutar()
    except httpx2.ConnectError:
        print(f"No se pudo conectar a {URL_BASE}. ¿Está levantado el servicio con uvicorn?")
        sys.exit(2)
    except httpx2.TimeoutException:
        print(f"El servicio no respondió en {TIMEOUT} s.")
        sys.exit(2)
    for caso, ok, evidencia in resultados:
        print(f"{'PASA ' if ok else 'FALLA'}  {caso['id']}  {evidencia}")
    todo_ok = ok_cobertura and all(ok for _, ok, _ in resultados)
    if todo_ok:
        escribir_registro(resultados)
        print(f"Registro actualizado: {ARCHIVO}")
    else:
        print("Hay casos en FALLA: el registro no se actualiza.")
    sys.exit(0 if todo_ok else 1)


if __name__ == "__main__":
    main()