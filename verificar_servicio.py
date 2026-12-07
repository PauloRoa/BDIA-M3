import sys

from fastapi.testclient import TestClient

from servicio import logica
from servicio.main import app

cliente = TestClient(app)

DESCRIPCION_CA01 = "Una tienda vende productos a clientes que hacen pedidos"
MODELOS_PROPIOS = ("SolicitudBorrador", "Tabla", "Borrador", "Salud", "CampoInvalido", "ErrorRespuesta")


def doc_1():
    rutas = cliente.get("/openapi.json").json()["paths"]
    docs = cliente.get("/docs").status_code
    ok = docs == 200 and {"/salud", "/propuestas"} <= set(rutas)
    return ok, f"/docs responde {docs}; rutas: {sorted(rutas)}"


def doc_2():
    esquemas = cliente.get("/openapi.json").json()["components"]["schemas"]
    sin_descripcion = [
        f"{modelo}.{campo}"
        for modelo in MODELOS_PROPIOS
        for campo, definicion in esquemas[modelo]["properties"].items()
        if not definicion.get("description")
    ]
    return not sin_descripcion, f"campos sin descripción: {sin_descripcion or 'ninguno'}"


def ca_01():
    r = cliente.post("/propuestas", json={"descripcion": DESCRIPCION_CA01})
    tablas = r.json().get("tablas", []) if r.status_code == 200 else []
    return r.status_code == 200 and len(tablas) >= 1, f"estado {r.status_code}, {len(tablas)} tablas"


def ca_02():
    r = cliente.post("/propuestas", json={"descripcion": ""})
    cuerpo = r.json()
    ok = r.status_code >= 400 and "tablas" not in cuerpo
    return ok, f"estado {r.status_code}, 'tablas' en la respuesta: {'tablas' in cuerpo}"


CHECKS = [
    ("DOC-1", doc_1),
    ("DOC-2", doc_2),
    ("CA-01", ca_01),
    ("CA-02", ca_02),
]


def main():
    if getattr(logica, "SIMULADA", False):
        print("AVISO: la lógica de generación es SIMULADA; CA-01 pasa con un resultado fijo.\n")
    fallas = 0
    for id_check, funcion in CHECKS:
        try:
            ok, evidencia = funcion()
        except Exception as error:
            ok, evidencia = False, f"excepción: {error!r}"
        print(f"{'PASA ' if ok else 'FALLA'}  {id_check}  {evidencia}")
        fallas += not ok
    sys.exit(1 if fallas else 0)


if __name__ == "__main__":
    main()