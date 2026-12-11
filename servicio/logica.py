from servicio import config
from servicio.esquemas import Borrador, Salud, Tabla

SIMULADA = True

def generar_borrador(descripcion: str) -> Borrador:
    """Genera el borrador de base de datos a partir de la descripción del negocio.

    SIMULADO: devuelve un borrador fijo sin usar la descripción.
    Se reemplaza por la cadena real dentro de H1.
    """

    return Borrador(
        tablas=[
            Tabla(nombre="clientes"),
            Tabla(nombre="productos"),
            Tabla(nombre="pedidos"),
        ]
    )


def consultar_salud() -> Salud:
    modelo = "configurado" if config.modelo_configurado() else "sin clave"
    return Salud(estado="ok", entorno=config.entorno(), modelo=modelo)