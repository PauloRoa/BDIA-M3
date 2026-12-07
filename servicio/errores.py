import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from servicio.esquemas import CampoInvalido, ErrorRespuesta

registro = logging.getLogger("servicio.errores")

CODIGOS = {404: "no_encontrado", 405: "metodo_no_permitido"}
MENSAJES = {
    404: "Recurso no encontrado.",
    405: "Método no permitido para este recurso.",
    422: "La entrada no es válida.",
    500: "Error interno del servicio.",
}


def error(estado, codigo, mensaje, campos=None, headers=None):
    cuerpo = ErrorRespuesta(codigo=codigo, mensaje=mensaje, campos=campos)
    return JSONResponse(
        status_code=estado,
        content=cuerpo.model_dump(exclude_none=True),
        headers=headers,
    )


def respuestas(*estados):
    return {
        estado: {"model": ErrorRespuesta, "description": MENSAJES[estado]}
        for estado in estados
    }


def entrada_invalida(request: Request, exc: RequestValidationError):
    campos = [
        CampoInvalido(
            campo="cuerpo" if e["type"] == "json_invalid" else ".".join(str(p) for p in e["loc"][1:]),
            problema=e["msg"],
        )
        for e in exc.errors()
    ]
    return error(422, "entrada_invalida", MENSAJES[422], campos)


def error_http(request: Request, exc: StarletteHTTPException):
    codigo = CODIGOS.get(exc.status_code, "error_http")
    mensaje = MENSAJES.get(exc.status_code, str(exc.detail))
    return error(exc.status_code, codigo, mensaje, headers=exc.headers)


def error_interno(request: Request, exc: Exception):
    registro.error(
        "Error no controlado en %s %s: %s",
        request.method,
        request.url.path,
        type(exc).__name__,
    )
    return error(500, "error_interno", MENSAJES[500])


def registrar(app: FastAPI):
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(StarletteHTTPException, error_http)
    app.add_exception_handler(Exception, error_interno)