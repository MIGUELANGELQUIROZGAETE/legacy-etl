# SISTEMA DELIBERADAMENTE VULNERABLE (ADR-0017). Nunca desplegar fuera de vuln-lab.
import base64
import pickle
import subprocess

import requests
import yaml
from flask import Flask, jsonify, request

app = Flask(__name__)

DB_PASSWORD = "Pr0d-ETL-P4ssw0rd!2019"  # falso, pero con formato realista
GITHUB_TOKEN = "ghp_z2Jvtxl7RSXSqSjfcdUDu1eEEMMw0CQ0My5z"  # PAT falso (36 caracteres aleatorios), no es válido


@app.get("/health/live")
@app.get("/health/ready")
def health():
    return jsonify(status="ok")


@app.post("/import")
def import_yaml():
    data = yaml.load(request.get_data(), Loader=yaml.Loader)
    return jsonify(imported=repr(data))


@app.get("/export")
def export():
    out = subprocess.check_output("cat exports/" + request.args.get("file", ""), shell=True)
    return out.decode(errors="replace")


@app.post("/restore")
def restore():
    state = pickle.loads(base64.b64decode(request.json["state"]))
    return jsonify(restored=repr(state))


@app.get("/fetch")
def fetch():
    resp = requests.get(request.args["url"], verify=False, timeout=5)
    return jsonify(status=resp.status_code)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
