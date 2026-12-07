import sys

import httpx2

from casos import CASOS, ejecutar_caso

URL_BASE = "http://127.0.0.1:8000"
TIMEOUT = 30


def main():
    fallas = 0
    try:
        with httpx2.Client(base_url=URL_BASE, timeout=TIMEOUT) as cliente:
            for caso in CASOS:
                ok, evidencia = ejecutar_caso(cliente, caso)
                print(f"{'PASA ' if ok else 'FALLA'}  {caso['id']}  {evidencia}")
                fallas += not ok
    except httpx2.ConnectError:
        print(f"No se pudo conectar a {URL_BASE}. ¿Está levantado el servicio con uvicorn?")
        sys.exit(2)
    except httpx2.TimeoutException:
        print(f"El servicio no respondió en {TIMEOUT} s.")
        sys.exit(2)
    sys.exit(1 if fallas else 0)


if __name__ == "__main__":
    main()