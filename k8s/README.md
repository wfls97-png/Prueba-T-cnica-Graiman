# Kubernetes — Panel de Riesgo Graiman

Manifiestos para desplegar backend y frontend.

## Archivos

| Archivo | Contenido |
|---------|-----------|
| `backend.yaml` | Deployment + Service (`ClusterIP` :8000) |
| `frontend.yaml` | Deployment + Service (`NodePort` 30080) |
| `secret.example.yaml` | Ejemplo de Secret para `RESTCOUNTRIES_API_KEY` |

## Prerrequisitos

- Docker
- Cluster local (minikube, kind, k3d o Docker Desktop Kubernetes)
- `kubectl` configurado

## 1. Crear el Secret

```bash
kubectl create secret generic supplier-risk-secrets \
  --from-literal=RESTCOUNTRIES_API_KEY='rc_live_f32db375dbf048b8a767343012516401'
```

O edita `secret.example.yaml` y aplica:

```bash
kubectl apply -f k8s/secret.example.yaml
```

## 2. Construir imágenes

Desde la raíz del repo:

```bash
docker build -t supplier-risk-backend:latest ./backend
docker build -t supplier-risk-frontend:latest \
  --build-arg VITE_API_BASE_URL=http://localhost:30080 \
  ./frontend
```

> En minikube: `eval $(minikube docker-env)` antes del build para que el cluster vea las imágenes locales.  
> En kind: `kind load docker-image supplier-risk-backend:latest` (y lo mismo para frontend).

Ajusta `VITE_API_BASE_URL` al URL público real del backend en tu entorno (Ingress, port-forward, etc.).

## 3. Aplicar manifiestos

```bash
kubectl apply -f k8s/backend.yaml
kubectl apply -f k8s/frontend.yaml
kubectl get pods,svc
```

## 4. Acceso local

```bash
# Backend
kubectl port-forward svc/supplier-risk-backend 8000:8000

# Frontend (alternativa al NodePort)
kubectl port-forward svc/supplier-risk-frontend 3000:80
```

- Frontend NodePort: `http://localhost:30080` (o IP del nodo)
- Backend vía port-forward: `http://localhost:8000`

## 5. Variables relevantes del backend (Deployment)

| Variable | Origen |
|----------|--------|
| `RESTCOUNTRIES_API_KEY` | Secret `supplier-risk-secrets` |
| `DATABASE_URL` | SQLite en el contenedor |
| `CORS_ORIGINS` | `*` en cluster (ajustar en producción) |
| `WORLDBANK_BASE_URL` / `FRANKFURTER_BASE_URL` | Valores por defecto en el YAML |

## 6. Limpieza

```bash
kubectl delete -f k8s/frontend.yaml
kubectl delete -f k8s/backend.yaml
kubectl delete secret supplier-risk-secrets
```
