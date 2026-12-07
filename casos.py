DESCRIPCION_VALIDA = "Una tienda vende productos a clientes que hacen pedidos"

CASOS = [
    {
        "id": "V-01",
        "descripcion": "Estado del servicio. Sin CA en la ficha.",
        "metodo": "GET",
        "ruta": "/salud",
        "estado": 200,
        "contiene": "ok",
    },
    {
        "id": "V-02",
        "descripcion": "Descripción de negocio válida devuelve la propuesta con tablas (CA-01).",
        "metodo": "POST",
        "ruta": "/propuestas",
        "json": {"descripcion": DESCRIPCION_VALIDA},
        "estado": 200,
        "contiene": "tablas",
    },
    {
        "id": "V-03",
        "descripcion": "Segunda descripción válida, de otro negocio. Sin CA en la ficha.",
        "metodo": "POST",
        "ruta": "/propuestas",
        "json": {"descripcion": "Una clínica agenda citas de pacientes con médicos"},
        "estado": 200,
        "contiene": "tablas",
    },
    {
        "id": "I-01",
        "descripcion": "Descripción vacía no devuelve propuesta (CA-02).",
        "metodo": "POST",
        "ruta": "/propuestas",
        "json": {"descripcion": ""},
        "estado": 422,
        "contiene": "entrada_invalida",
    },
    {
        "id": "I-02",
        "descripcion": "Descripción de solo espacios: tras recortar espacios equivale a vacía (CA-02).",
        "metodo": "POST",
        "ruta": "/propuestas",
        "json": {"descripcion": "   "},
        "estado": 422,
        "contiene": "entrada_invalida",
    },
    {
        "id": "I-03",
        "descripcion": "Falta el campo descripcion. Sin CA en la ficha.",
        "metodo": "POST",
        "ruta": "/propuestas",
        "json": {},
        "estado": 422,
        "contiene": "entrada_invalida",
    },
    {
        "id": "I-04",
        "descripcion": "Tipo incorrecto: descripcion es un número. Sin CA en la ficha.",
        "metodo": "POST",
        "ruta": "/propuestas",
        "json": {"descripcion": 123},
        "estado": 422,
        "contiene": "entrada_invalida",
    },
    {
        "id": "I-05",
        "descripcion": "Cuerpo que no es JSON. Sin CA en la ficha.",
        "metodo": "POST",
        "ruta": "/propuestas",
        "contenido": "esto no es json",
        "estado": 422,
        "contiene": "entrada_invalida",
    },
    {
        "id": "I-06",
        "descripcion": "Ruta inexistente. Sin CA en la ficha.",
        "metodo": "GET",
        "ruta": "/inexistente",
        "estado": 404,
        "contiene": "no_encontrado",
    },
    {
        "id": "I-07",
        "descripcion": "GET sobre una ruta que solo acepta POST. Sin CA en la ficha.",
        "metodo": "GET",
        "ruta": "/propuestas",
        "estado": 405,
        "contiene": "metodo_no_permitido",
    },
]


def ejecutar_caso(cliente, caso):
    if "contenido" in caso:
        r = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        r = cliente.request(caso["metodo"], caso["ruta"], json=caso.get("json"))
    contiene = caso["contiene"] in r.text
    ok = r.status_code == caso["estado"] and contiene
    return ok, f"estado {r.status_code} (esperado {caso['estado']}); contiene {caso['contiene']!r}: {contiene}"