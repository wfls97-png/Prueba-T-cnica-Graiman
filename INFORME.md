# Informe técnico — Panel de Riesgo de Proveedores Internacionales (Graiman)

**Candidato:** prueba técnica TI Jr. — Grupo Industrial Graiman  
**Stack:** FastAPI (Python) · React + TypeScript · SQLite · Docker · Kubernetes · Bruno  

---

## 1. Objetivo del proyecto

Construir un panel full stack que permita a Compras evaluar el **riesgo de origen** de proveedores internacionales. El sistema consulta datos de país, calcula un score (logístico + geopolítico + financiero), persiste el resultado en base local y expone pantallas para consultar, comparar, editar e historializar.

---

## 2. Decisiones de diseño

### 2.1 Arquitectura hexagonal en el backend

Se separó el dominio (entidades, fórmula de score, puertos) de la infraestructura (FastAPI, SQLAlchemy, clientes HTTP). Así el cálculo de riesgo no depende de un framework concreto y las APIs externas se pueden sustituir sin tocar la regla de negocio.

### 2.2 APIs externas elegidas

La prueba mencionaba `countries.dev`. En la práctica se usó **RestCountries v5** (con Bearer token) porque es la fuente vigente y documentada para datos de país (landlocked, fronteras, región, monedas, capital).

| API | Uso en el score | Autenticación |
|-----|-----------------|---------------|
| **RestCountries v5** | País, landlocked, borders, monedas, región | Bearer (`RESTCOUNTRIES_API_KEY`) |
| **Frankfurter** | Volatilidad FX ~30 días | Ninguna |
| **World Bank WGI** (`GOV_WGI_PV.EST`) | Estabilidad política | Ninguna |

### 2.3 Estabilidad política: API real, no listado hardcodeado

**Decisión:** para el factor geopolítico se prioriza el indicador **Worldwide Governance Indicators – Political Stability and Absence of Violence/Terrorism** del Banco Mundial (`GOV_WGI_PV.EST`).

**Por qué:** un listado estático de regiones “en tensión” es fácil de implementar, pero queda desactualizado y no refleja la situación real de cada país año a año. Usar World Bank da un **contexto más real al aplicativo**: el mismo score puede cambiar cuando se actualiza el WGI, y el desglose muestra el valor numérico y el año (p. ej. `-0.72` en 2024).

**Fallback:** solo si World Bank falla o no responde a tiempo se usa una lista estática de regiones/subregiones como degradación controlada, documentada en el `breakdown`. El camino feliz siempre intenta la API externa.

### 2.4 Persistencia local

Cada consulta exitosa se guarda en SQLite (`country_risk_consultations`). Reconsultas por el mismo ISO leen cache local; `PUT` fuerza refresh desde APIs. El historial (`GET /supplier-risk/history`) **no** llama a externas: solo lee la base.

### 2.5 Frontend

React + TypeScript (Vite/Bun), con catálogo de países (`GET /countries`), comparación de 2–10 orígenes, gráficos (Recharts), historial y edición local (`PATCH`).

---

## 3. Fórmula del score de riesgo

| Factor | Puntos | Regla |
|--------|--------|-------|
| Landlocked | +2 | Sin salida al mar |
| Pocas fronteras | +1 | `borders ≤ 2` |
| Tensión geopolítica | +1 | WGI &lt; -0.5 (o fallback regional) |
| Volatilidad FX | 0 / 1 / 2 | Variación abs. ~30 días: &lt;5% → 0; 5–15% → 1; &gt;15% → 2. USD/EUR → 0 |

**Niveles:** `0–1` low · `2–3` medium · `≥4` high  

La respuesta siempre incluye `breakdown` con puntos, explicación e inputs usados.

---

## 4. Detalle técnico de las APIs del backend

Base URL local: `http://localhost:8000`  
Documentación interactiva: `http://localhost:8000/docs`

### 4.1 `GET /health`

Comprueba que el servicio está vivo.

**Respuesta 200**
```json
{ "status": "ok" }
```

---

### 4.2 `GET /countries?q=&limit=`

Catálogo ISO local (JSON) para dropdowns del frontend. No llama a RestCountries.

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `q` | string (opcional) | Filtro por nombre o código ISO |
| `limit` | int (default 30, máx 100) | Cantidad máxima |

**Respuesta 200**
```json
{
  "countries": [{ "name": "Ecuador", "iso2": "EC", "iso3": "ECU" }],
  "total": 1
}
```

---

### 4.3 `GET /supplier-risk/{country}`

Calcula o recupera el riesgo de un país (nombre o ISO-2/ISO-3). Si existe en SQLite y el cache es completo, no reconsulta externas.

**Ejemplo:** `GET /supplier-risk/Ecuador` o `GET /supplier-risk/EC`

**Respuesta 200 (campos principales)**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `country_iso` | string | ISO alpha-2 |
| `country_iso3` | string | ISO alpha-3 |
| `country_name` | string | Nombre común |
| `score_total` | number | Puntaje total |
| `score_level` | string | `low` \| `medium` \| `high` |
| `consulted_at` / `updated_at` | datetime | Timestamps |
| `region`, `subregion`, `capital` | string\|null | Datos geográficos |
| `landlocked` | bool | Sin costa |
| `borders` | string[] | Códigos ISO-3 vecinos |
| `currencies` | string[] | Códigos de moneda |
| `political_stability` | number\|null | WGI |
| `political_stability_year` | string\|null | Año del indicador |
| `fx_volatility_pct` | number\|null | Volatilidad % |
| `notes` | string\|null | Notas locales |
| `breakdown` | object | Desglose de factores |

**Errores:** `404` país no encontrado · `502` fallo RestCountries · `504` timeout.

---

### 4.4 `PUT /supplier-risk/{country}`

Fuerza reconsulta a APIs externas y reescribe el registro local. Misma forma de respuesta que el GET.

---

### 4.5 `GET /supplier-risk/compare?countries=A,B,C`

Compara entre **2 y 10** países (nombres o ISO, separados por coma).

**Ejemplo:**  
`/supplier-risk/compare?countries=Ecuador,Vietnam,China,Peru`

**Respuesta 200**
```json
{ "countries": [ /* SupplierRiskResponse[] */ ] }
```

**Errores:** `422` si faltan países, hay menos de 2 o más de 10.

---

### 4.6 `GET /supplier-risk/history`

Lista registros persistidos (solo SQLite). Ideal para la pestaña Historial / Editar.

---

### 4.7 `PATCH /supplier-risk/{iso}`

Actualiza campos locales sin volver a llamar a externas.

**Body (todos opcionales)**
```json
{
  "notes": "Revisado por Compras",
  "score_total": 3,
  "score_level": "medium",
  "capital": "Quito",
  "region": "Americas",
  "subregion": "South America",
  "landlocked": false,
  "currencies": ["USD"]
}
```

---

### 4.8 `DELETE /supplier-risk/{iso}`

Elimina el registro local. Respuesta: `{ "message": "..." }`.

---

## 5. Colección Bruno (pruebas de API)

Se incluyó una colección en la carpeta [`bruno/`](bruno/) para probar el backend sin Postman.

**Bruno** es un cliente HTTP **open source** (alternativa a Postman): las colecciones viven como archivos en el repo (aquí en formato **OpenCollection YAML**, Bruno 3+), fáciles de versionar en Git.

### Cómo usarla

1. Instalar Bruno: https://www.usebruno.com/ (v3.0+).
2. Abrir Bruno → **Open Collection** (no “Create”).
3. Seleccionar la carpeta `bruno/` (debe existir `opencollection.yml`).
4. Environment: **local** (`baseUrl = http://localhost:8000`).
5. Tener el backend corriendo.
6. Ejecutar los requests en orden:

| # | Request | Método | Ruta |
|---|---------|--------|------|
| 1 | Health | GET | `/health` |
| 2 | Get Supplier Risk | GET | `/supplier-risk/Ecuador` |
| 3 | Compare Countries | GET | `/supplier-risk/compare?countries=...` |
| 4 | History | GET | `/supplier-risk/history` |
| 5 | Refresh | PUT | `/supplier-risk/Ecuador` |
| 6 | Update Notes | PATCH | `/supplier-risk/EC` |
| 7 | Delete | DELETE | `/supplier-risk/EC` |
| 8 | Not Found | GET | `/supplier-risk/NotARealCountryXYZ` |
| 9 | List Countries | GET | `/countries` |
| 10 | Update Fields | PATCH | campos editables |

Detalle adicional: [`bruno/README.md`](bruno/README.md).

---

## 6. Diagrama de secuencia — consulta de riesgo (GET)

```mermaid
sequenceDiagram
    actor Usuario
    participant FE as Frontend React
    participant API as FastAPI
    participant DB as SQLite
    participant RC as RestCountries
    participant WB as World Bank WGI
    participant FX as Frankfurter

    Usuario->>FE: Selecciona país y Consultar
    FE->>API: GET /supplier-risk/{country}
    API->>DB: Buscar por ISO/nombre

    alt Cache local completo
        DB-->>API: Registro existente
        API-->>FE: SupplierRiskResponse
        FE-->>Usuario: Score + desglose + gráficos
    else Sin cache o incompleto
        API->>RC: Buscar país (q / ISO resuelto)
        RC-->>API: Datos país
        par Señales externas
            API->>WB: GOV_WGI_PV.EST
            WB-->>API: Estabilidad política
            API->>FX: Series ~30 días
            FX-->>API: Tasas FX
        end
        API->>API: RiskScoreCalculator
        API->>DB: UPSERT country_risk_consultations
        API-->>FE: SupplierRiskResponse
        FE-->>Usuario: Score + desglose + gráficos
    end
```

### Comparación (resumen)

El frontend llama `GET /supplier-risk/compare?countries=...`. El caso de uso itera cada país y reutiliza el mismo servicio de evaluación (cache o fetch). Responde un arreglo de scores para gráficos y tarjetas.

---

## 7. Diagramas de normalización / modelo de datos

Para esta prueba se usó **una tabla principal** de consultas (`country_risk_consultations`), en **1FN–3FN práctica** para un dominio de lectura/escritura simple:

- **1FN:** atributos atómicos; listas (`borders`, `currencies`) y objetos (`breakdown`) se serializan en JSON/TEXT porque son payload de respuesta, no se consultan relacionalmente.
- **2FN / 3FN:** la clave de negocio es `iso_alpha2` (única). El resto de columnas depende de esa clave (nombre, score, WGI, notas, etc.), sin dependencias transitivas hacia otras tablas de dominio.

### Modelo conceptual

```mermaid
erDiagram
    COUNTRY_RISK_CONSULTATIONS {
        int id PK
        string iso_alpha2 UK
        string iso_alpha3
        string name
        string region
        string subregion
        string capital
        bool landlocked
        text borders_json
        text currencies_json
        float score_total
        string score_level
        text breakdown_json
        float political_stability
        string political_stability_year
        float fx_volatility_pct
        text notes
        text raw_country_json
        datetime consulted_at
        datetime updated_at
    }
```

### Evolución normalizada (opcional a futuro)

Si el volumen creciera, se podría separar:

```mermaid
erDiagram
    COUNTRY ||--o{ RISK_SNAPSHOT : tiene
    COUNTRY ||--o{ NOTE : anota
    COUNTRY {
        string iso_alpha2 PK
        string iso_alpha3
        string name
        string region
        string capital
        bool landlocked
    }
    RISK_SNAPSHOT {
        int id PK
        string iso_alpha2 FK
        float score_total
        string score_level
        float political_stability
        float fx_volatility_pct
        text breakdown_json
        datetime consulted_at
    }
    NOTE {
        int id PK
        string iso_alpha2 FK
        text body
        datetime updated_at
    }
```

En el alcance de la prueba se mantuvo el modelo **desnormalizado controlado** (una fila por país) por simplicidad operativa y porque el historial pedido es “países consultados”, no un ledger temporal completo.

---

## 8. Arquitectura general

```mermaid
flowchart LR
    FE[Frontend React]
    API[Backend FastAPI]
    DB[(SQLite)]
    RC[RestCountries]
    WB[World Bank]
    FX[Frankfurter]

    FE -->|HTTP JSON| API
    API --> DB
    API --> RC
    API --> WB
    API --> FX
```

- **Dominio:** `RiskScoreCalculator`, entidades `Country` / `SupplierRisk`.
- **Aplicación:** casos de uso (get, compare, history, update, delete, list countries).
- **Infraestructura:** router FastAPI, repositorio SQLAlchemy, adapters HTTP.

---

## 9. Despliegue

| Artefacto | Rol |
|-----------|-----|
| `backend/Dockerfile` | Imagen del API |
| `frontend/Dockerfile` | Build Vite + nginx |
| `docker-compose.yml` | Levanta ambos con un comando |
| `k8s/backend.yaml` | Deployment + Service backend |
| `k8s/frontend.yaml` | Deployment + Service frontend |
| `k8s/secret.example.yaml` | Ejemplo de Secret para el token |

Instrucciones paso a paso: ver [`README.md`](README.md).

---

## 10. Conclusión

El panel cumple los entregables: backend hexagonal, frontend usable, persistencia local, Docker Compose, manifiestos Kubernetes, colección Bruno y documentación. La decisión de usar **World Bank WGI** para el factor político (con fallback regional solo ante fallos) busca un score **más realista y trazable** que un listado hardcodeado permanente.

---

*Documento incluido en el repositorio como parte de la entrega de la prueba técnica.*
