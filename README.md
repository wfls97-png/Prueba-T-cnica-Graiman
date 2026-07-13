# Panel de Riesgo de Proveedores Internacionales — Graiman

Aplicación full stack para evaluar el riesgo logístico, geopolítico y financiero de países de origen de proveedores.

**Stack:** FastAPI (arquitectura hexagonal) · React/TypeScript (Vite/Bun) · SQLite · Docker · Kubernetes · Bruno

## Arquitectura (resumen)

El backend sigue arquitectura hexagonal: el dominio define entidades, puertos y la fórmula del score; la aplicación orquesta casos de uso; la infraestructura adapta FastAPI, SQLAlchemy (SQLite) y tres APIs externas (RestCountries, Frankfurter, World Bank WGI). El frontend consume únicamente el backend propio. La persistencia local evita reconsultar externas en cada búsqueda.

Informe completo de la prueba: [`INFORME.md`](INFORME.md).

## APIs externas

| API | Rol | Auth |
|-----|-----|------|
| RestCountries v5 | País: landlocked, fronteras, región, monedas | Bearer token |
| Frankfurter | Volatilidad FX (~30 días) | Ninguna |
| World Bank `GOV_WGI_PV.EST` | Estabilidad política (contexto real; no listado hardcodeado) | Ninguna |

Si World Bank no responde, hay fallback regional documentado en el `breakdown`.

## Requisitos

- Python 3.12+
- Bun 1.3+ (o Node 20+)
- Docker / Docker Compose (opcional)
- kubectl + cluster local (opcional, Kubernetes)
- [Bruno](https://www.usebruno.com/) 3+ (opcional, pruebas de API)

## Variables de entorno

> **Token RestCountries incluido a propósito (prueba técnica)**  
> Para que evaluadores y revisores puedan levantar y probar el proyecto **sin pedir claves ni bloquearse**, el token de RestCountries queda documentado aquí de forma explícita. Es solo para los fines prácticos de esta entrega académica/técnica.
>
> ```text
> RESTCOUNTRIES_API_KEY=rc_live_f32db375dbf048b8a767343012516401
> ```
>
> Úsalo tal cual en `backend/.env`, Docker Compose o el Secret de Kubernetes.

```bash
cp backend/.env.example backend/.env
```

Contenido mínimo de `backend/.env`:

```env
APP_NAME=Supplier Risk API
DEBUG=true
DATABASE_URL=sqlite+aiosqlite:///./data/supplier_risk.db
RESTCOUNTRIES_BASE_URL=https://api.restcountries.com
RESTCOUNTRIES_API_KEY=rc_live_f32db375dbf048b8a767343012516401
FRANKFURTER_BASE_URL=https://api.frankfurter.dev
WORLDBANK_BASE_URL=https://api.worldbank.org
HTTP_TIMEOUT_SECONDS=10.0
WORLDBANK_TIMEOUT_SECONDS=25.0
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

| Variable | Descripción |
|----------|-------------|
| `RESTCOUNTRIES_API_KEY` | Token RestCountries (**incluido arriba** para esta prueba) |
| `RESTCOUNTRIES_BASE_URL` | Default `https://api.restcountries.com` |
| `FRANKFURTER_BASE_URL` | Default `https://api.frankfurter.dev` |
| `WORLDBANK_BASE_URL` | Default `https://api.worldbank.org` |
| `DATABASE_URL` | SQLite async (default local) |
| `HTTP_TIMEOUT_SECONDS` | Timeout HTTP genérico |
| `WORLDBANK_TIMEOUT_SECONDS` | Timeout específico WB (default 25) |
| `CORS_ORIGINS` | Orígenes permitidos (coma-separados) |
| `VITE_API_BASE_URL` | URL del API para el frontend (build/dev) |

---

## 1. Levantar en local (sin Docker)

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# En .env deja:
# RESTCOUNTRIES_API_KEY=rc_live_f32db375dbf048b8a767343012516401
uvicorn app.main:app --reload --port 8000
```

- Health: http://localhost:8000/health  
- OpenAPI: http://localhost:8000/docs  

### Frontend

```bash
cd frontend
cp .env.example .env               # VITE_API_BASE_URL=http://localhost:8000
bun install
bun run dev
```

UI: http://localhost:5173  

Vistas: **Consulta** · **Comparar** (2–10 países) · **Historial** · **Editar**.

---

## 2. Docker (paso a paso)

### Opción A — Todo junto (recomendado)

Desde la **raíz** del repositorio, con `backend/.env` ya creado (incluye el token de la sección anterior):

```bash
docker compose up --build
```

| Servicio | URL |
|----------|-----|
| Backend | http://localhost:8000 |
| Frontend | http://localhost:3000 |
| Health | http://localhost:8000/health |
| Docs | http://localhost:8000/docs |

Detener:

```bash
docker compose down
```

Volumen `backend-data` conserva la SQLite entre reinicios.

### Opción B — Contenedores por separado

**Backend**

```bash
cd backend
docker build -t supplier-risk-backend .
docker run --rm -p 8000:8000 --env-file .env supplier-risk-backend
```

**Frontend**

```bash
cd frontend
docker build -t supplier-risk-frontend \
  --build-arg VITE_API_BASE_URL=http://localhost:8000 .
docker run --rm -p 3000:80 supplier-risk-frontend
```

---

## 3. Kubernetes (deseable)

Manifiestos en [`k8s/`](k8s/):

| Archivo | Contenido |
|---------|-----------|
| `backend.yaml` | Deployment + Service backend (`ClusterIP` :8000) |
| `frontend.yaml` | Deployment + Service frontend (`NodePort` 30080) |
| `secret.example.yaml` | Ejemplo de Secret para el API key |
| `README.md` | Guía detallada del cluster |

### Pasos rápidos

```bash
# 1) Secret (token RestCountries)
kubectl create secret generic supplier-risk-secrets \
  --from-literal=RESTCOUNTRIES_API_KEY='rc_live_f32db375dbf048b8a767343012516401'

# 2) Imágenes (minikube: eval $(minikube docker-env) antes)
docker build -t supplier-risk-backend:latest ./backend
docker build -t supplier-risk-frontend:latest \
  --build-arg VITE_API_BASE_URL=http://localhost:8000 \
  ./frontend

# 3) Aplicar
kubectl apply -f k8s/backend.yaml
kubectl apply -f k8s/frontend.yaml
kubectl get pods,svc

# 4) Acceso local
kubectl port-forward svc/supplier-risk-backend 8000:8000
# Frontend: NodePort http://localhost:30080  o
kubectl port-forward svc/supplier-risk-frontend 3000:80
```

Guía completa: [`k8s/README.md`](k8s/README.md).

---

## 4. Endpoints del backend

| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/health` | Estado del servicio |
| `GET` | `/countries?q=&limit=` | Catálogo ISO para dropdowns |
| `GET` | `/supplier-risk/history` | Historial local (sin APIs externas) |
| `GET` | `/supplier-risk/compare?countries=A,B,...` | Compara 2–10 países |
| `GET` | `/supplier-risk/{country}` | Calcula/consulta riesgo; persiste |
| `PUT` | `/supplier-risk/{country}` | Fuerza refresh desde APIs |
| `PATCH` | `/supplier-risk/{iso}` | Edita campos locales |
| `DELETE` | `/supplier-risk/{iso}` | Elimina registro local |

Detalle de contratos, errores y ejemplos: [`INFORME.md`](INFORME.md) §4.

### Ejemplos curl

```bash
curl http://localhost:8000/health
curl http://localhost:8000/supplier-risk/Ecuador
curl "http://localhost:8000/supplier-risk/compare?countries=Ecuador,Vietnam,China,Peru"
curl http://localhost:8000/supplier-risk/history
curl -X PUT http://localhost:8000/supplier-risk/Ecuador
curl -X PATCH http://localhost:8000/supplier-risk/EC \
  -H "Content-Type: application/json" \
  -d '{"notes":"Revisado por Compras"}'
curl -X DELETE http://localhost:8000/supplier-risk/EC
```

---

## 5. Score de riesgo

| Factor | Puntos | Regla |
|--------|--------|-------|
| Landlocked | +2 | Sin salida al mar |
| Pocas fronteras | +1 | `borders ≤ 2` |
| Tensión geopolítica | +1 | WGI &lt; -0.5 (o fallback regional) |
| Volatilidad FX | 0–2 | &lt;5% → 0 · 5–15% → 1 · &gt;15% → 2 · USD/EUR → 0 |

**Niveles:** `0–1` low · `2–3` medium · `≥4` high  

---

## 6. Colección Bruno

Cliente HTTP **open source** (alternativa a Postman). Colección versionada en `bruno/` (OpenCollection YAML).

1. Instala [Bruno](https://www.usebruno.com/) 3+  
2. **Open Collection** → carpeta `bruno/`  
3. Environment **local**  
4. Backend en `:8000` → ejecuta Health, Get, Compare, History, etc.

Más detalle: [`bruno/README.md`](bruno/README.md) e [`INFORME.md`](INFORME.md) §5.

---

## Estructura del repositorio

```
├── backend/                 # FastAPI hexagonal
│   ├── app/domain|application|infrastructure
│   ├── Dockerfile
│   └── .env.example
├── frontend/                # React + TS
│   └── Dockerfile
├── bruno/                   # Colección Bruno (OpenCollection)
├── k8s/                     # Deployments + Services + Secret ejemplo
├── docker-compose.yml
├── INFORME.md               # Informe de explicación de la prueba
└── README.md
```

## Entregables cubiertos

| Entregable | Ubicación |
|------------|-----------|
| Código fuente backend + frontend | `backend/`, `frontend/` |
| Persistencia + historial | SQLite + `GET /supplier-risk/history` |
| Dockerfile backend / frontend | `backend/Dockerfile`, `frontend/Dockerfile` |
| docker-compose | `docker-compose.yml` |
| Manifiestos Kubernetes | `k8s/` |
| README técnico | este archivo |
| Informe + diagramas | `INFORME.md` |
| Colección API | `bruno/` |
# Prueba-T-cnica-Graiman
