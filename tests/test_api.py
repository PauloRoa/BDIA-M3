import pytest
from fastapi.testclient import TestClient

from casos import CASOS, ejecutar_caso
from servicio.main import app

cliente = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize("caso", CASOS, ids=[caso["id"] for caso in CASOS])
def test_caso(caso):
    ok, evidencia = ejecutar_caso(cliente, caso)
    assert ok, f"{caso['id']}: {evidencia}"