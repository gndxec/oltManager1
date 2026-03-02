# OLT Manager API

Sistema de gestión de OLTs con **Arquitectura Hexagonal**, Django REST Framework, JWT y PostgreSQL.

---

## 🏗️ Arquitectura

```
olt_manager/
├── apps/
│   ├── authentication/
│   │   ├── domain/              # Entidades y puertos (interfaces)
│   │   │   ├── entities/user.py
│   │   │   └── repositories/user_repository.py  (Puerto)
│   │   ├── application/         # Casos de uso y DTOs
│   │   │   ├── use_cases/register_user.py
│   │   │   └── dtos/register_dto.py
│   │   └── infrastructure/      # Adaptadores (Django, DRF)
│   │       ├── repositories/django_user_repository.py
│   │       ├── serializers/auth_serializers.py
│   │       ├── views.py
│   │       └── urls.py
│   └── olts/
│       ├── domain/
│       │   ├── entities/olt.py
│       │   └── repositories/olt_repository.py   (Puerto)
│       ├── application/
│       │   ├── use_cases/olt_use_cases.py
│       │   └── dtos/olt_dto.py
│       └── infrastructure/
│           ├── models/olt_model.py
│           ├── repositories/django_olt_repository.py
│           ├── serializers/olt_serializers.py
│           ├── views.py
│           └── urls.py
├── config/          # Settings, URLs globales
├── shared/          # Excepciones y paginación compartida
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

---

## 🚀 Levantar el proyecto

```bash
docker-compose up --build
```

El sistema estará disponible en: **http://localhost:8000**

---

## 📖 Documentación (Swagger)

- **Swagger UI**: http://localhost:8000/swagger/
- **ReDoc**: http://localhost:8000/redoc/

---

## 🔑 Endpoints

### Autenticación
| Método | Endpoint | Descripción | Auth |
|--------|----------|-------------|------|
| POST | `/api/v1/auth/register/` | Registrar usuario | No |
| POST | `/api/v1/auth/login/` | Login (obtener JWT) | No |
| POST | `/api/v1/auth/refresh/` | Refrescar token | No |

### OLTs
| Método | Endpoint | Descripción | Auth |
|--------|----------|-------------|------|
| GET | `/api/v1/olts/` | Listar OLTs | ✅ JWT |
| POST | `/api/v1/olts/` | Crear OLT | ✅ JWT |
| GET | `/api/v1/olts/{id}/` | Obtener OLT | ✅ JWT |
| PATCH | `/api/v1/olts/{id}/` | Actualizar OLT | ✅ JWT |
| DELETE | `/api/v1/olts/{id}/` | Eliminar OLT | ✅ JWT |

---

## 📝 Ejemplo de uso

### 1. Registrar usuario
```bash
curl -X POST http://localhost:8000/api/v1/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","email":"admin@test.com","first_name":"Admin","last_name":"User","password":"admin1234","password_confirm":"admin1234"}'
```

### 2. Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin1234"}'
```

### 3. Crear OLT
```bash
curl -X POST http://localhost:8000/api/v1/olts/ \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"name":"OLT-01","ip_address":"192.168.1.1","password":"secret","snmp_port":161,"ssh_port":22}'
```

---

## 🔧 Escalar el sistema

Para agregar un nuevo módulo (ej: `ONUs`):
1. Crear carpeta `apps/onus/` con la misma estructura hexagonal
2. Definir entidad en `domain/entities/`
3. Definir puerto en `domain/repositories/`
4. Implementar casos de uso en `application/use_cases/`
5. Crear adaptador Django en `infrastructure/repositories/`
6. Añadir vistas y URLs en `infrastructure/`
7. Registrar en `INSTALLED_APPS` y `config/urls.py`
