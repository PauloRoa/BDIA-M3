# Tareas con tecnologia que nunca usaste cuestan mas de lo que parece
FACTOR_NOVEDAD = 1.5

# Horas de laboratorio y evidencia que quedan en el modulo
HORAS_DISPONIBLES = 40

# Parte reservada para pruebas, documentacion y ensayo de la defensa
RESERVA_PRUEBAS_DOCS = 0.30

# Parte reservada para imprevistos
MARGEN_IMPREVISTOS = 0.20

CAPAS_OBLIGATORIAS = {"api", "rag", "contenedor"}

funcionalidades = [
    {"id": "RF-01", "horas": 3, "capa": "api",
     "nombre": "Endpoint FastAPI: descripcion entra, borrador sale",
     "tipo": "imprescindible", "novedad": True, "sistema_real": False},
    {"id": "RF-02", "horas": 1, "capa": "rag",
     "nombre": "Recuperacion de buenas practicas con citas",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-03", "horas": 3, "capa": "otra",
     "nombre": "Esquema JSON validado con formato declarado",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-04", "horas": 4, "capa": "otra",
     "nombre": "Script ejecutado y validado en PostgreSQL",
     "tipo": "imprescindible", "novedad": True, "sistema_real": False},
    {"id": "RNF-03", "horas": 3, "capa": "contenedor",
     "nombre": "Compose con PostgreSQL y healthcheck",
     "tipo": "imprescindible", "novedad": True, "sistema_real": False},
    {"id": "RF-05", "horas": 1.5, "capa": "otra",
     "nombre": "Diccionario de datos",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-06", "horas": 3, "capa": "otra",
     "nombre": "Bucle de correccion con maximo 3 intentos",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-07", "horas": 3, "capa": "otra",
     "nombre": "Preguntas aclaratorias y supuestos",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-08", "horas": 2, "capa": "otra",
     "nombre": "Selector de modulos de negocio",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
]


def horas_reales(f):
    return f["horas"] * (FACTOR_NOVEDAD if f["novedad"] else 1)


def presupuesto():
    neto = 1 - RESERVA_PRUEBAS_DOCS - MARGEN_IMPREVISTOS
    return round(HORAS_DISPONIBLES * neto, 2)


def recortar(lista):
    limite = presupuesto()
    usado = 0.0
    dentro, fuera = [], []
    orden = sorted(
        lista,
        key=lambda f: (f["tipo"] != "imprescindible", horas_reales(f)),
    )
    for f in orden:
        h = horas_reales(f)
        if f["sistema_real"]:
            fuera.append((f, "requiere datos o sistemas reales"))
        elif usado + h <= limite:
            dentro.append(f)
            usado += h
        else:
            fuera.append((f, "no cabe en el presupuesto"))
    return dentro, fuera, usado


def informe(lista):
    pedido = sum(horas_reales(f) for f in lista)
    dentro, fuera, usado = recortar(lista)
    print(
        f"Pedido: {pedido:.1f} h | Presupuesto: {presupuesto():.1f} h "
        f"({pedido / presupuesto():.1f} veces lo disponible)"
    )
    print(f"\nDENTRO DEL MVP ({usado:.1f} h):")
    for f in dentro:
        print(
            f"  {f['id']} {f['nombre']} [{f['capa']}, {horas_reales(f):.1f} h]"
        )
    print("\nFUERA DE ALCANCE:")
    for f, motivo in fuera:
        print(f"  {f['id']} {f['nombre']} -> {motivo}")
    faltantes = CAPAS_OBLIGATORIAS - {f["capa"] for f in dentro}
    if faltantes:
        print(
            "\nATENCION: capas obligatorias sin cubrir:",
            ", ".join(sorted(faltantes)),
        )
    else:
        print("\nLas tres capas obligatorias estan cubiertas.")


if __name__ == "__main__":
    informe(funcionalidades)