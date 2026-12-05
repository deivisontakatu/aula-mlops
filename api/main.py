"""API de previsão de demanda de bicicletas compartilhadas (Bike Sharing)."""
from contextlib import asynccontextmanager
import os

from fastapi import FastAPI, HTTPException
import mlflow
import pandas as pd
from pydantic import BaseModel, Field


MODEL_NAME = os.getenv("MODEL_NAME", "bike-demand")
MODEL_ALIAS = os.getenv("MODEL_ALIAS", "champion")
MODEL_URI = os.getenv("MODEL_URI", f"models:/{MODEL_NAME}@{MODEL_ALIAS}")

estado: dict = {"modelo": None, "versao": "desconhecida"}


def carregar_modelo() -> None:
    """Carrega o modelo campeão do MLflow Model Registry."""
    tracking_uri = os.getenv("MLFLOW_TRACKING_URI")
    if tracking_uri:
        mlflow.set_tracking_uri(tracking_uri)

    estado["modelo"] = mlflow.pyfunc.load_model(MODEL_URI)
    try:
        client = mlflow.MlflowClient()
        mv = client.get_model_version_by_alias(MODEL_NAME, MODEL_ALIAS)
        estado["versao"] = str(mv.version)
    except Exception:
        estado["versao"] = MODEL_ALIAS


@asynccontextmanager
async def lifespan(_: FastAPI):
    if estado["modelo"] is None:
        try:
            carregar_modelo()
        except Exception as exc:
            # Permite que /health informe o estado sem derrubar o startup em dev local
            estado["erro"] = str(exc)
    yield


app = FastAPI(
    title="Bike Demand API",
    description="Previsão horária de aluguéis de bicicletas compartilhadas.",
    version="0.2.0",
    lifespan=lifespan,
)


class Hora(BaseModel):
    season: int = Field(..., ge=1, le=4, description="estação (1=inverno, 2=primavera, 3=verão, 4=outono)")
    yr: int = Field(..., ge=0, le=1, description="ano (0=2011, 1=2012)")
    mnth: int = Field(..., ge=1, le=12, description="mês (1 a 12)")
    hr: int = Field(..., ge=0, le=23, description="hora do dia (0 a 23)")
    holiday: int = Field(..., ge=0, le=1, description="feriado (0 ou 1)")
    weekday: int = Field(..., ge=0, le=6, description="dia da semana (0 a 6)")
    workingday: int = Field(..., ge=0, le=1, description="dia útil (0 ou 1)")
    weathersit: int = Field(..., ge=1, le=4, description="condição climática (1 a 4)")
    temp: float = Field(..., ge=0.0, le=1.0, description="temperatura normalizada")
    atemp: float = Field(..., ge=0.0, le=1.0, description="sensação térmica normalizada")
    hum: float = Field(..., ge=0.0, le=1.0, description="umidade normalizada")
    windspeed: float = Field(..., ge=0.0, le=1.0, description="velocidade do vento normalizada")


class Previsao(BaseModel):
    cnt: int = Field(description="aluguéis previstos")
    model_version: str = Field(description="versão do modelo que respondeu")


class Lote(BaseModel):
    horas: list[Hora] = Field(
        ...,
        min_length=1,
        max_length=168,
        description="de 1 a 168 horas (uma semana)",
    )


class PrevisaoLote(BaseModel):
    cnt: list[int] = Field(description="aluguéis previstos, na ordem das horas enviadas")
    total: int = Field(description="soma das previsões")
    model_version: str = Field(description="versão do modelo que respondeu")


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok" if estado["modelo"] is not None else "sem_modelo",
        "model_version": estado["versao"],
    }


@app.post("/predict")
def predict(hora: Hora) -> Previsao:
    if estado["modelo"] is None:
        raise HTTPException(status_code=503, detail="Modelo não carregado")
    X = pd.DataFrame([hora.model_dump()]).astype("float64")
    cnt = max(0, round(float(estado["modelo"].predict(X)[0])))
    return Previsao(cnt=cnt, model_version=estado["versao"])


@app.post("/predict/batch")
def predict_batch(lote: Lote) -> PrevisaoLote:
    if estado["modelo"] is None:
        raise HTTPException(status_code=503, detail="Modelo não carregado")
    X = pd.DataFrame([hora.model_dump() for hora in lote.horas]).astype("float64")
    cnt = [max(0, round(float(valor))) for valor in estado["modelo"].predict(X)]
    return PrevisaoLote(cnt=cnt, total=sum(cnt), model_version=estado["versao"])
