from pydantic import BaseModel, Field


class SolicitudBorrador(BaseModel):
    """Descripción de un negocio para el que se quiere un borrador de base de datos."""

    descripcion: str = Field(
        min_length=1,
        description="Descripción en lenguaje natural del negocio cuya base de datos se quiere diseñar.",
        examples=["Una tienda vende productos a clientes que hacen pedidos"],
    )


class Tabla(BaseModel):
    nombre: str = Field(
        description="Nombre de la tabla propuesta en el borrador.",
        examples=["clientes"],
    )


class Borrador(BaseModel):
    """Borrador de la base de datos propuesto para el negocio descrito."""
    
    tablas: list[Tabla] = Field(
        description="Tablas propuestas para el negocio descrito.",
    )


class Salud(BaseModel):
    estado: str = Field(
        description="Estado del servicio.",
        examples=["ok"],
    )