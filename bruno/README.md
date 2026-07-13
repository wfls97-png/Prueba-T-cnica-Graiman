# Bruno — Supplier Risk API

Colección en formato **OpenCollection YAML** (default de Bruno 3.1+).

## Abrir la colección

1. Instala [Bruno](https://www.usebruno.com/) (v3.0+ recomendado).
2. En Bruno: **Open Collection** (no “Create”).
3. Selecciona la carpeta `bruno` (debe existir `opencollection.yml`).
4. Environment: **local**
5. Arranca el backend en `http://localhost:8000`

## Requests

| # | Request | Método | Ruta |
|---|---------|--------|------|
| 1 | Health | GET | `/health` |
| 2 | Get Supplier Risk | GET | `/supplier-risk/Ecuador` |
| 3 | Compare Countries | GET | `/supplier-risk/compare?countries=...` |
| 4 | History | GET | `/supplier-risk/history` |
| 5 | Refresh Supplier Risk | PUT | `/supplier-risk/Ecuador` |
| 6 | Update Notes | PATCH | `/supplier-risk/EC` |
| 7 | Delete Record | DELETE | `/supplier-risk/EC` |
| 8 | Get Not Found | GET | `/supplier-risk/NotARealCountryXYZ` |
| 9 | List Countries | GET | `/countries?q=&limit=` |
| 10 | Update Fields | PATCH | `/supplier-risk/EC` (notes/score/capital…) |
