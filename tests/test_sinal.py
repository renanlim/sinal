import pandas as pd
import pytest
from sklearn.metrics import f1_score, recall_score

from app import LIMITES, MODELO, PASTA, app


def test_desempenho_do_modelo_embarcado():
    teste = pd.read_csv(PASTA / "teste.csv")
    y = teste.pop("churn")
    assert len(y) == 627 and y.sum() == 97
    assert list(teste.columns) == list(LIMITES)
    previsto = MODELO.predict(teste)
    f1 = f1_score(y, previsto)
    recall = recall_score(y, previsto)
    print(f"F1 = {f1:.2%} | Recall = {recall:.2%}")
    assert f1 >= 0.65, f"F1 insuficiente: {f1:.3f}"
    assert recall >= 0.65, f"Recall insuficiente: {recall:.3f}"


@pytest.mark.parametrize("valores", [[0, 1, 38, 71, 5, 8], [1, 2, 36, 44, 34, 9]])
def test_api_usa_modelo(valores):
    dados = dict(zip(LIMITES, valores))
    esperado = MODELO.predict(pd.DataFrame([dados]))[0]
    resposta = app.test_client().post("/prever", json=dados)
    assert resposta.status_code == 200
    assert resposta.json["classe"] == esperado


@pytest.mark.parametrize("valor", [-1, 523, True, "5", 1.5, None])
def test_sms_invalido(valor):
    dados = {campo: limites[0] for campo, limites in LIMITES.items()}
    dados["sms"] = valor
    assert app.test_client().post("/prever", json=dados).status_code == 400


def test_campos_ausentes():
    assert app.test_client().post("/prever", json={}).status_code == 400
