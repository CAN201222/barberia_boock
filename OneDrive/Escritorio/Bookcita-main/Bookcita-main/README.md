# Backend Barberia con Django

Backend REST para gestión de usuarios, servicios, citas y reportes básicos.

Base URL local: `http://127.0.0.1:8000/`

## Requisitos cubiertos

- RF01: registro e inicio de sesión de usuarios por token.
- RF02: visualización de servicios y precios.
- RF03: agendamiento de citas por barbero, servicio, fecha y hora.
- RF04: validación de disponibilidad de horarios.
- RF05: visualización de agenda del barbero.
- RF06: cancelación y modificación de citas.
- RF07: historial de citas del cliente.
- RF08: gestión de servicios por CRUD.
- RF09: generación de reportes básicos.

## Stack

- Python 3.13
- Django 6
- Django REST Framework
- SQLite

## Instalación

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Roles

- `customer`: cliente registrado desde la API.
- `barber`: barbero, normalmente creado desde admin.
- `admin`: administrador, normalmente creado desde admin o shell.

## Endpoints principales

### Infraestructura para frontend

- `GET /` resumen del backend y accesos principales.
- `GET /health/` verificación rápida del servicio.
- `GET /api/schema/` esquema OpenAPI.
- `GET /api/docs/` documentación Swagger UI.

### Autenticación

- `POST /api/auth/register/`
- `POST /api/auth/login/`
- `GET /api/auth/profile/`
- `GET /api/auth/barbers/`

### Servicios

- `GET /api/services/`
- `GET /api/services/{id}/`
- `POST /api/services/` admin
- `PUT/PATCH /api/services/{id}/` admin
- `DELETE /api/services/{id}/` admin

### Citas

- `GET /api/appointments/`
- `POST /api/appointments/`
- `GET /api/appointments/{id}/`
- `PUT/PATCH /api/appointments/{id}/`
- `POST /api/appointments/{id}/cancel/`
- `PATCH /api/appointments/{id}/reschedule/`
- `GET /api/appointments/history/`
- `GET /api/appointments/barber-agenda/?barber_id=1&date=2026-04-27`
- `GET /api/appointments/availability/?barber_id=1&service_id=1&date=2026-04-27&start_time=10:00`

### Reportes

- `GET /api/reports/basic/`
- Filtros opcionales: `start_date`, `end_date`

## Notas de uso

- Los clientes solo pueden crear o modificar sus propias citas.
- La disponibilidad valida cruces de horarios por barbero y duración del servicio.
- Los servicios inactivos no pueden agendarse.
- Los reportes están restringidos a administradores.
- CORS está abierto para desarrollo local y facilitar integración con frontend.

## Entrega al frontend

- Consumir la documentación interactiva desde `/api/docs/`.
- Usar autenticación por token enviando `Authorization: Token <token>`.
- Si luego cierran CORS para producción, reemplazar `CORS_ALLOW_ALL_ORIGINS = True` por una lista explícita de dominios del frontend.