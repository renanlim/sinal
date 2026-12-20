"""Aplicação local para simulação de retenção."""
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096
PASTA = Path(__file__).resolve().parent / "modelo"
MODELO = joblib.load(PASTA / "sinal.joblib")
LIMITES = {
    "reclamacao": (0, 1),
    "status": (1, 2),
    "meses": (3, 47),
    "chamadas": (0, 255),
    "sms": (0, 522),
    "falhas": (0, 36),
}


@app.get("/")
def inicio():
    return render_template("index.html", limites=LIMITES)


@app.post("/prever")
def prever():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict) or dados.keys() != LIMITES.keys():
        return jsonify(erro="Envie os seis campos do formulário."), 400

    for campo, (minimo, maximo) in LIMITES.items():
        valor = dados[campo]
        if type(valor) is not int or not minimo <= valor <= maximo:
            return jsonify(erro=f"Valor inválido para {campo}."), 400

    entrada = pd.DataFrame([dados], columns=list(LIMITES))
    classe = int(MODELO.predict(entrada)[0])
    return jsonify(classe=classe, resultado="Cancelamento" if classe else "Permanência")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050)
