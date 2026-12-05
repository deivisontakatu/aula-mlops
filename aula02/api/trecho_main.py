# Cole as duas classes abaixo logo depois da classe Previsao em api/main.py:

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


# Cole o endpoint abaixo no final de api/main.py:

@app.post("/predict/batch")
def predict_batch(lote: Lote) -> PrevisaoLote:
    X = pd.DataFrame([hora.model_dump() for hora in lote.horas]).astype("float64")
    cnt = [max(0, round(float(valor))) for valor in estado["modelo"].predict(X)]
    return PrevisaoLote(cnt=cnt, total=sum(cnt), model_version=estado["versao"])
