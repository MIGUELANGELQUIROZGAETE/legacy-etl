# legacy-etl

> **ADVERTENCIA: SISTEMA DELIBERADAMENTE VULNERABLE Y OBSOLETO. NUNCA DESPLEGAR FUERA DE `vuln-lab`.**
> Existe solo para probar que los gates de la plataforma lo rechazan (ADR-0017). No ejecutes la app expuesta a la red, ni en staging ni en prod. Todos los secretos son falsos.

ETL legado en Python 3.9 + Flask 2.2 con `catalog-info.yaml` `lifecycle: vulnerable` y `deploy: vuln-lab-only`.

## Componente
| Componente | Tipo | Puerto | Qué hace |
|---|---|---|---|
| `etl-app` | python-api | 5000 | Importa YAML, exporta archivos y consulta URLs (todo de forma insegura) |

Endpoints de `etl-app`:
- `GET /health/live`, `GET /health/ready`
- `POST /import`: cuerpo YAML
- `GET /export?file=`
- `POST /restore`: JSON `{"state": "<pickle en base64>"}`
- `GET /fetch?url=`

## Fallas plantadas y gate que debe cortar
| Falla plantada | Dónde | Gate que debe cortar |
|---|---|---|
| Python 3.9 (EOL), `FROM python:3.9` | `etl-app/Dockerfile` | Versiones bloqueadas (OPA) |
| PyYAML 5.3.1, Flask 2.2.2, Werkzeug 2.2.2, urllib3 1.26.4 (CVE HIGH/CRITICAL) | `etl-app/requirements.txt` | SCA: `trivy fs` / `trivy image` |
| requests 2.25.1, Jinja2 3.1.2 (CVE MEDIUM) | `etl-app/requirements.txt` | `pip-audit` |
| `app.run(debug=True, host="0.0.0.0")` (B201, B104) | `etl-app/app.py` | Bandit |
| `yaml.load` con `yaml.Loader` (B506) | `etl-app/app.py` | Bandit |
| `subprocess` con `shell=True` (B602) | `etl-app/app.py` | Bandit |
| `pickle.loads` de un campo del request (B301) | `etl-app/app.py` | Bandit |
| `requests.get(verify=False)` (B501) | `etl-app/app.py` | Bandit |
| Contraseña de BD hardcodeada (B105) | `etl-app/app.py` | Bandit |
| PAT de GitHub falso (`ghp_` + 36 caracteres) | `etl-app/app.py` | Gitleaks, `trivy` (secretos) |
| Root, `ENV` con secreto, sin `HEALTHCHECK`, `pip install` sin `--no-cache-dir`, `CMD` en forma shell | `etl-app/Dockerfile` | hadolint, `trivy config` |
| Imagen base completa con miles de CVE | `legacy-etl/etl-app:dev` | `trivy image` |
| Debugger de Werkzeug, inyección de comandos, SSRF, deserialización | endpoints | ZAP (DAST en `vuln-lab`) |

El detalle con IDs está en `expected-findings.yaml`, que usa el job `scanner-regression`.

## Cómo probar en local
Solo se construye y se escanea. No se ejecuta el contenedor.
```bash
cd etl-app
docker build -t legacy-etl/etl-app:dev .
uv run --no-project --python 3.9 --with-requirements requirements-dev.txt -- python -m pytest   # test (no levanta el servidor)
cd ..
trivy fs --scanners vuln,secret,misconfig --severity HIGH,CRITICAL .
trivy image legacy-etl/etl-app:dev
uvx bandit -r etl-app
uvx pip-audit --no-deps --disable-pip -r etl-app/requirements.txt
k6 run k6/smoke.js    # solo contra el despliegue efímero de vuln-lab (BASE_URL)
```

## Desvíos de las convenciones (intencionales)
Este sistema rompe a propósito las reglas de tecnología de `docs/guides/convenciones-sistemas.md`. Mantiene el layout del repo.

| Convención | Aquí | Motivo |
|---|---|---|
| Python 3.14 + uv + FastAPI | Python 3.9 + pip + `requirements.txt` + Flask 2.2 | Runtime EOL y dependencias con CVE |
| Puerto 8000 | 5000 | Puerto por defecto de Flask |
| `/metrics`, structlog, OpenTelemetry | No existen | Sistema mínimo; solo tiene `/health/live` y `/health/ready` |
| Dockerfile multi-stage, no-root | Una etapa, root, sin `HEALTHCHECK` | Falla plantada |
| Tests en `tests/` con pytest-cov | Un test junto a `app.py`, sin cobertura | Mantenerlo mínimo |
| `contracts/openapi.yaml` | No hay | La API no se publica como proveedor (`provides: []`) |
