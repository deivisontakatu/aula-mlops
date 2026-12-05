"""Testes unitários da API de previsão de demanda de bicicletas."""
from fastapi.testclient import TestClient
import pytest

from api.main import app, estado


class ModeloFalso:
    def predict(self, X):
        return [123.4] * len(X)


EXEMPLO_HORA = {
    "season": 3,
    "yr": 1,
    "mnth": 8,
    "hr": 17,
    "holiday": 0,
    "weekday": 3,
    "workingday": 1,
    "weathersit": 1,
    "temp": 0.74,
    "atemp": 0.6818,
    "hum": 0.55,
    "windspeed": 0.2836,
}


@pytest.fixture
def client():
    estado["modelo"] = ModeloFalso()
    estado["versao"] = "teste"
    with TestClient(app) as c:
        yield c
    estado["modelo"] = None
    estado["versao"] = "desconhecida"


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "model_version": "teste"}


def test_predict_valido(client):
    r = client.post("/predict", json=EXEMPLO_HORA)
    assert r.status_code == 200
    assert r.json() == {"cnt": 123, "model_version": "teste"}


def test_predict_nao_negativo(client):
    class ModeloNegativo:
        def predict(self, X):
            return [-15.2] * len(X)

    estado["modelo"] = ModeloNegativo()
    r = client.post("/predict", json=EXEMPLO_HORA)
    assert r.status_code == 200
    assert r.json()["cnt"] == 0


def test_predict_hora_invalida(client):
    invalido = {**EXEMPLO_HORA, "hr": 25}
    r = client.post("/predict", json=invalido)
    assert r.status_code == 422


def test_predict_campo_faltando(client):
    incompleto = {k: v for k, v in EXEMPLO_HORA.items() if k != "temp"}
    r = client.post("/predict", json=incompleto)
    assert r.status_code == 422
