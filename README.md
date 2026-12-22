# LabLogBook

Aplicación web para la gestión digital de bitácoras, asistencias, actividades, percances, laboratorios, salones y solicitudes académicas de la Facultad de Ciencias de la Computación.

El sistema está alineado con el protocolo de tesis actualizado y utiliza control de acceso por roles: Administrador, Supervisor de laboratorio, Profesor y Estudiante.

## Propósito del proyecto

LabLogBook centraliza el registro de información operativa y académica mediante una plataforma web. Permite mejorar la trazabilidad, la consulta histórica y la supervisión de los espacios y recursos universitarios.

## Arquitectura implementada

- **Frontend:** Angular 19 (aplicación standalone).
- **Backend:** Django y Django REST Framework.
- **Autenticación:** JSON Web Token (JWT).
- **Base de datos local:** SQLite.
- **Base de datos en producción:** PostgreSQL en Render.
- **Integración futura:** adaptador base para Firestore/Firebase, no activo en esta versión.

## Roles del sistema

- Administrador.
- Supervisor de laboratorio.
- Profesor.
- Estudiante.

## Módulos funcionales

- Autenticación e inicio de sesión.
- Gestión de usuarios y roles.
- Catálogo de laboratorios.
- Registro y cierre de asistencias.
- Registro de actividades.
- Solicitudes y reservaciones de salones.
- Solicitudes de equipo de cómputo.
- Reportes de asistencia.
- Reportes de utilización.
- Horario semanal de clases por salón.
- Gestión del perfil del usuario.
- Registro y seguimiento de percances.

## Correspondencia con la tesis

El archivo `GUIA_CONCORDANCIA_TESIS.md` describe la relación entre los módulos implementados y las secciones correspondientes de la tesis.

---

## Requisitos previos

Antes de ejecutar el proyecto, instala:

- Python.
- Node.js y npm.
- Angular CLI.
- Git.

Comprueba las instalaciones:

```bash
python --version
node --version
npm --version
git --version
```

Instala Angular CLI si todavía no está disponible:

```bash
npm install -g @angular/cli
```

## Ejecución del backend

Abre una terminal y ejecuta los siguientes comandos desde la carpeta principal del proyecto:

### 1. Entrar al backend

```bash
cd backend
```

### 2. Crear el entorno virtual

```bash
python -m venv venv
```

### 3. Activar el entorno virtual en Windows

```bash
venv\Scripts\activate
```

### 4. Instalar dependencias

```bash
python -m pip install -r requirements.txt
```

### 5. Aplicar migraciones

```bash
python manage.py migrate
```

### 6. Ejecutar comandos de preparación

```bash
python manage.py sync_professor_classroom_requests
python manage.py ensure_admin
python manage.py seed_demo_data
```

### 7. Iniciar el servidor

```bash
python manage.py runserver 127.0.0.1:8000
```

**Direcciones del backend:**

- API: `http://127.0.0.1:8000/`
- Django Admin: `http://127.0.0.1:8000/admin/`

Mantén abierta esta terminal mientras utilizas el sistema.

## Ejecución del frontend

Abre una segunda terminal.

### 1. Entrar al frontend

```bash
cd frontend
```

### 2. Instalar dependencias

```bash
npm install
```

### 3. Iniciar Angular

```bash
npm start
npm.cmd start
```

También puedes utilizar:

```bash
ng serve
```

**Dirección del frontend:**

`http://localhost:4200/`

Mantén abierta esta segunda terminal mientras utilizas la aplicación.

## Ejecución rápida en Windows

El proyecto incluye un archivo para iniciar el sistema:

```bat
iniciar_sistema_windows.bat
```

Este archivo permite automatizar el arranque de los servicios según su configuración.

## Usuarios de demostración

Después de ejecutar `seed_demo_data`, se generan cuentas de ejemplo:

| Usuario | Rol |
|---|---|
| `202058364` | Administrador |
| `supervisor` | Supervisor |
| `professor` | Profesor |
| `student` | Estudiante |

Las cuentas utilizan la contraseña de demostración configurada por el proyecto.

## Reglas principales de asistencia

- El Profesor registra su propia entrada y salida.
- El Estudiante registra su propia entrada y salida.
- Ningún usuario puede modificar las asistencias de otras personas.
- No se permite mantener dos asistencias abiertas para el mismo usuario.
- El Administrador puede consultar todas las asistencias.
- El Supervisor consulta las asistencias de sus laboratorios asignados.
- Las horas de entrada y salida son generadas por el backend.

## Endpoints principales

### Autenticación

- `POST /api/auth/register/`
- `POST /api/auth/login/`
- `POST /api/auth/refresh/`
- `GET /api/auth/me/`

### Usuarios

- `GET /api/users/`
- `GET /api/users/professors/`

### Laboratorios

- `GET /api/labs/`
- `POST /api/labs/`

### Asistencias

- `GET /api/attendance/`
- `POST /api/attendance/`
- `POST /api/attendance/{id}/close/`

### Actividades

- `GET /api/activities/`
- `POST /api/activities/`

### Solicitudes de salones

- `GET /api/labs/classroom-usage/`
- `POST /api/labs/classroom-usage/`
- `POST /api/labs/classroom-usage/{id}/approve/`
- `POST /api/labs/classroom-usage/{id}/reject/`

### Reportes

- `GET /api/reports/attendance-by-lab/`
- `GET /api/reports/utilization/`

### Horarios

- `GET /api/labs/class-schedules/`
- `POST /api/labs/class-schedules/bulk_upsert/`

## Comandos de Git y GitHub

Los siguientes comandos permiten actualizar el repositorio después de realizar cambios en el proyecto.

Ejecuta los comandos desde la carpeta principal de LabLogBook.

### 1. Entrar a la carpeta del proyecto

```bash
cd C:\Users\usuario\Downloads\LabLogBook_mejorado_4.0
```

### 2. Revisar los cambios

```bash
git status
```

### 3. Agregar los archivos modificados

```bash
git add .
```

### 4. Crear un commit

```bash
git commit -m "Actualizacion de LabLogBook"
```

### 5. Subir los cambios a GitHub

```bash
git push origin main
```

### 6. Comprobar que el repositorio esté actualizado

```bash
git status
```

El resultado esperado es:

```text
On branch main
Your branch is up to date with 'origin/main'.
nothing to commit, working tree clean
```

### Otros comandos útiles

Consultar la rama actual:

```bash
git branch
```

Consultar los últimos commits:

```bash
git log --oneline -5
```

Descargar los últimos cambios del repositorio:

```bash
git pull origin main
```

## Recomendaciones de seguridad

Antes de subir cambios a GitHub:

- No incluir archivos `.env`.
- No publicar contraseñas ni claves secretas.
- No subir bases de datos locales con información personal.
- Mantener `node_modules`, `venv`, `.angular` y `__pycache__` fuera del repositorio.
- Utilizar variables de entorno para las credenciales de producción.

## Nota técnica

Esta versión está preparada para demostración local y documentación de tesis.

- SQLite se utiliza como base de datos local.
- PostgreSQL se utiliza en producción mediante Render.
- MySQL corresponde a una posible alternativa futura.
- Firestore/Firebase representa una integración prevista, pero no activa.

La ejecución y las funcionalidades descritas deben corresponder con la versión del código desplegada.
