from fastapi import FastAPI

from servicio import logica
from servicio.esquemas import Borrador, Salud, SolicitudBorrador

app = FastAPI(
    title="Generador de propuestas de diseño de base de datos",
    description="Recibe la descripción de un negocio y devuelve una propuesta de diseño de su base de datos relacional.",
    version="0.1.0",
)


@app.get(
    "/salud",
    response_model=Salud,
    summary="Consultar el estado del servicio",
    tags=["servicio"],
)
def salud():
    return logica.consultar_salud()


@app.post(
    "/propuestas",
    response_model=Borrador,
    summary="Generar la propuesta de diseño de una base de datos",
    tags=["propuestas"],
)
def crear_propuesta(solicitud: SolicitudBorrador):
    return logica.generar_borrador(solicitud.descripcion)