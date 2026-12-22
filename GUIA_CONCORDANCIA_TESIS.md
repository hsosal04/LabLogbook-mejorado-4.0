# Guía de concordancia entre el proyecto y la tesis

**Proyecto:** LabLogbook  
**Documento:** Guía de concordancia técnica y funcional  
**Propósito:** Establecer la correspondencia entre la implementación del sistema LabLogbook y los contenidos descritos en la tesis.

---

## 1. Resumen del proyecto

LabLogbook es una aplicación web desarrollada para apoyar la gestión y supervisión de los laboratorios de cómputo de la Facultad de Ciencias de la Computación.

El sistema permite centralizar y digitalizar procesos relacionados con:

- Registro y consulta de asistencias.
- Administración de usuarios y roles.
- Gestión de laboratorios.
- Administración de actividades académicas.
- Gestión de horarios de clase.
- Solicitudes de uso de salones.
- Solicitudes de equipos de cómputo.
- Registro y seguimiento de incidencias.
- Consulta y generación de reportes.

La aplicación utiliza una arquitectura cliente-servidor, con un frontend desarrollado en Angular y un backend implementado con Django REST Framework.

La comunicación entre ambos componentes se realiza mediante una API REST y utiliza autenticación basada en JSON Web Token (JWT).

## 2. Arquitectura tecnológica

La arquitectura tecnológica del proyecto está organizada de la siguiente manera:

| Componente | Tecnología | Función |
|---|---|---|
| Frontend | Angular 19 | Interfaz de usuario y navegación. |
| Backend | Python y Django | Lógica de negocio y procesamiento de solicitudes. |
| API | Django REST Framework | Comunicación entre frontend y backend. |
| Autenticación | JWT | Identificación y control de sesiones. |
| Base de datos local | SQLite | Persistencia de información durante el desarrollo local. |
| Base de datos de producción | PostgreSQL | Persistencia prevista para el entorno desplegado en Render. |
| Despliegue frontend | Vercel | Publicación de la aplicación web. |

**Tecnologías complementarias o futuras:**

- MySQL puede considerarse como una alternativa tecnológica de persistencia.
- Firebase/Firestore puede contemplarse como una posible integración complementaria.

Estas últimas tecnologías no deben describirse como componentes activos de la versión actual si no están implementadas.

## 3. Correspondencia con los capítulos de la tesis

### Capítulo 1. Marco teórico y contextual

El proyecto se relaciona con los fundamentos teóricos sobre sistemas de información, aplicaciones web, bases de datos, arquitectura cliente-servidor y control de acceso.

LabLogbook representa una aplicación práctica de estos conceptos mediante una plataforma centralizada para la gestión de procesos académicos y operativos.

### Capítulo 2. Planteamiento del problema

El sistema responde a las necesidades descritas en el planteamiento del problema, relacionadas con:

- Registros manuales y dispersos.
- Dificultad para consultar información histórica.
- Necesidad de mejorar la trazabilidad de las operaciones.
- Control de acceso según las responsabilidades de cada usuario.
- Administración de laboratorios, salones y recursos.
- Consulta de asistencias y actividades académicas.

La aplicación busca facilitar estos procesos mediante la digitalización y centralización de la información.

### Capítulo 3. Objetivos, metodología y planeación

Los módulos implementados permiten relacionar los objetivos del proyecto con funcionalidades concretas.

La arquitectura modular facilita la organización del desarrollo y permite identificar los componentes responsables de cada proceso.

La correspondencia entre los objetivos, los requerimientos funcionales y las funcionalidades implementadas debe comprobarse mediante pruebas del sistema.

### Capítulo 4. Implementación y desarrollo del sistema

Este capítulo tiene la relación más directa con el código fuente de LabLogbook.

La correspondencia de los principales módulos es la siguiente:

| Funcionalidad | Frontend Angular | Backend Django |
|---|---|---|
| Autenticación | `frontend/src/app/features/auth/` | `backend/apps/accounts/` |
| Usuarios y roles | `frontend/src/app/features/users/` | `backend/apps/accounts/` |
| Asistencias | `frontend/src/app/features/attendance/` | `backend/apps/attendance/` |
| Actividades | `frontend/src/app/features/activities/` | `backend/apps/activities/` |
| Laboratorios | `frontend/src/app/features/labs/` | `backend/apps/labs/` |
| Uso de salones | `frontend/src/app/features/classrooms/` | `backend/apps/labs/` |
| Solicitudes de equipos | `frontend/src/app/features/computer-requests/` | Aplicación y rutas correspondientes del backend |
| Reportes | `frontend/src/app/features/reports/` | `backend/apps/reports/` |
| Horarios | `frontend/src/app/features/schedules/` | `backend/apps/labs/` |

Las rutas indicadas deben conservarse de acuerdo con la estructura real del repositorio. La ubicación específica de cada funcionalidad debe comprobarse cuando existan modificaciones en la organización del código.

## 4. Roles y control de acceso

LabLogbook contempla cuatro roles principales:

### 4.1 Administrador

Es responsable de la administración general del sistema.

Entre sus funciones se encuentran:

- Gestionar usuarios.
- Administrar roles y permisos.
- Gestionar laboratorios y recursos.
- Consultar todas las asistencias.
- Administrar información general.
- Consultar reportes.
- Gestionar incidencias según los permisos establecidos.

### 4.2 Supervisor de laboratorio

Su alcance está limitado a los laboratorios que tiene asignados.

Sus funciones contemplan:

- Consultar sus laboratorios asignados.
- Supervisar actividades.
- Consultar las asistencias correspondientes a sus laboratorios.
- Dar seguimiento a incidencias.
- Supervisar solicitudes y recursos de su área, de acuerdo con los permisos implementados.

### 4.3 Profesor

Sus funciones contemplan:

- Registrar su propia entrada al laboratorio.
- Registrar su propia salida.
- Consultar sus registros de asistencia.
- Consultar horarios y actividades.
- Solicitar el uso de salones, según las funcionalidades disponibles.

### 4.4 Estudiante

Sus funciones contemplan:

- Registrar su propia entrada al laboratorio.
- Registrar su propia salida.
- Consultar sus registros de asistencia.
- Solicitar equipos de cómputo.
- Consultar el estado de sus solicitudes.
- Consultar horarios y actividades disponibles.

### 4.5 Reglas generales de seguridad

El sistema debe aplicar las siguientes restricciones:

1. Cada usuario accede únicamente a las funciones permitidas por su rol.
2. La asignación de privilegios no está disponible mediante el registro público.
3. Profesor y Estudiante solamente pueden registrar y cerrar sus propias asistencias.
4. Ningún usuario puede modificar o cerrar asistencias pertenecientes a otras personas.
5. No se permite mantener dos asistencias abiertas simultáneamente para el mismo usuario.
6. El Administrador puede consultar todas las asistencias.
7. El Supervisor solamente puede consultar las asistencias de los laboratorios que tiene asignados.
8. La eliminación de asistencias está restringida al Administrador.

Estas reglas deben coincidir tanto con las validaciones del backend como con las opciones disponibles en el frontend.

## 5. Correspondencia con el diseño de la base de datos

El diseño lógico de la base de datos debe representar las entidades, atributos y relaciones utilizadas por la implementación.

Entre las entidades contempladas en el diseño de LabLogbook se encuentran:

- Usuario.
- Laboratorio.
- Laboratorio_Supervisor.
- Asistencia.
- Actividad.
- Salón.
- Horario_Clase.
- Equipo_Computo.
- Solicitud_Equipo.
- Solicitud_Salon.
- Percance.
- Reporte.

La presencia definitiva de cada entidad debe verificarse mediante los modelos y relaciones definidos en Django.

### 5.1 Reglas para validar el modelo de datos

- Las claves primarias deben identificar de manera única cada registro.
- Las claves foráneas deben representar relaciones existentes.
- Las cardinalidades deben coincidir con las reglas de negocio.
- Las relaciones muchos a muchos deben contar con su correspondiente representación.
- Los atributos deben corresponder con los campos reales de los modelos.
- Las entidades que no se almacenan como tablas no deben presentarse como tablas persistentes.

### 5.2 Persistencia de información

La configuración de la base de datos debe describirse según el entorno:

- SQLite se utiliza en el entorno local de desarrollo.
- PostgreSQL se contempla para el entorno de producción desplegado en Render.
- MySQL y Firebase/Firestore se consideran alternativas o integraciones futuras, no componentes activos de la persistencia principal.

## 6. Correspondencia de los módulos funcionales

### 6.1 Autenticación y usuarios

El módulo permite identificar a los usuarios y controlar el acceso a la aplicación.

Incluye registro, inicio de sesión, renovación de tokens, consulta del perfil y funciones de administración de usuarios.

### 6.2 Asistencias

Permite registrar y consultar las entradas y salidas de los usuarios.

Las horas se generan desde el backend y se aplican restricciones para impedir la modificación de registros ajenos y la existencia de múltiples asistencias abiertas para una misma persona.

### 6.3 Laboratorios

Permite consultar y administrar los espacios destinados a las actividades académicas.

La información incluye las características de los laboratorios y las asignaciones de supervisores correspondientes.

### 6.4 Actividades

Permite gestionar y consultar las actividades relacionadas con el funcionamiento académico de los laboratorios.

### 6.5 Solicitudes de uso de salones

Permite gestionar las solicitudes de utilización de espacios, considerando la disponibilidad, las fechas y los horarios correspondientes.

### 6.6 Solicitudes de equipos de cómputo

Permite registrar y consultar solicitudes de utilización de equipos, de acuerdo con la disponibilidad y los permisos asignados.

### 6.7 Horarios de clase

Permite organizar y consultar la información de horarios semanales, actividades, salones y profesores.

### 6.8 Incidencias y percances

Permite registrar situaciones relacionadas con los laboratorios y dar seguimiento a la información correspondiente.

### 6.9 Reportes

El módulo contempla consultas de información para apoyar la supervisión y el análisis de las operaciones.

Entre los reportes considerados se encuentran:

- Reporte de asistencias.
- Reporte de utilización de laboratorios.

El reporte de utilización puede obtener información de las asistencias cerradas para calcular el uso registrado de los laboratorios.

Los filtros, mecanismos de generación y opciones de exportación deben documentarse únicamente cuando se encuentren implementados y probados.

## 7. Correspondencia con los diagramas de la tesis

Los diagramas deben representar el funcionamiento real del sistema.

Se recomienda verificar los siguientes elementos:

| Diagrama | Elementos que debe representar |
|---|---|
| Diagrama de casos de uso | Actores, roles, permisos y operaciones disponibles. |
| Mapa del sitio | Navegación, módulos y funciones de cada rol. |
| Modelo lógico de base de datos | Entidades, atributos, claves y relaciones. |
| Diagrama de arquitectura | Angular, Django REST Framework, API y base de datos. |
| Diagramas de actividades o procesos | Secuencia de las operaciones principales del sistema. |

Los diagramas deben mantener correspondencia entre sí y con la implementación.

Por ejemplo, si el diagrama de casos de uso indica que el Profesor registra su propia asistencia, el mapa del sitio y el módulo de asistencias deben reflejar esa misma operación.

## 8. Resultados, evidencias y validación

Para demostrar el funcionamiento del sistema se recomienda incorporar evidencias obtenidas directamente de la aplicación.

Las evidencias sugeridas son:

1. Pantalla de inicio de sesión.
2. Registro de usuarios.
3. Panel principal del Administrador.
4. Panel principal del Supervisor.
5. Panel principal del Profesor.
6. Panel principal del Estudiante.
7. Registro y cierre de asistencias.
8. Catálogo de laboratorios.
9. Gestión de actividades.
10. Solicitudes de uso de salones.
11. Solicitudes de equipos de cómputo.
12. Horario semanal de clases.
13. Registro y seguimiento de incidencias.
14. Reportes de asistencias.
15. Reportes de utilización.

### 8.1 Pruebas funcionales recomendadas

Además de las capturas de pantalla, se deben realizar pruebas que permitan comprobar las reglas de negocio.

| Prueba | Resultado esperado |
|---|---|
| Inicio de sesión con credenciales válidas | Acceso permitido. |
| Inicio de sesión con credenciales incorrectas | Acceso rechazado. |
| Registro público de usuario | Se crea con el rol permitido. |
| Registro de asistencia propia | Se crea correctamente. |
| Segundo registro con asistencia abierta | Operación rechazada. |
| Cierre de asistencia propia | Se registra la hora de salida. |
| Cierre de asistencia ajena | Operación rechazada. |
| Consulta de asistencias como Administrador | Se muestran todas las asistencias. |
| Consulta de asistencias como Supervisor | Se muestran únicamente las de sus laboratorios asignados. |
| Acceso a una función sin permisos | Operación rechazada. |

Los resultados deben documentarse después de ejecutar cada prueba. No se deben presentar resultados esperados como si fueran pruebas ya realizadas.

## 9. Consideraciones para el entorno de ejecución

La versión local del proyecto utiliza SQLite y permite ejecutar el backend y frontend de manera independiente.

### Backend

```bash
cd backend
python -m venv venv
```

En Windows:

```bat
venv\Scripts\activate
```

Instalación de dependencias:

```bash
python -m pip install -r requirements.txt
```

Migraciones:

```bash
python manage.py migrate
```

Ejecución:

```bash
python manage.py runserver 127.0.0.1:8000
```

### Frontend

En otra terminal:

```bash
cd frontend
npm install
npm start
```

La dirección local del frontend es:

`http://localhost:4200/`

La dirección local del backend es:

`http://127.0.0.1:8000/`

Los comandos adicionales de sincronización y carga de datos deben ejecutarse de acuerdo con las necesidades del entorno y la configuración del proyecto.

## 10. Alcances y proyecciones futuras

La documentación debe distinguir entre las funciones implementadas y las propuestas de crecimiento.

Las proyecciones futuras pueden contemplar:

- Integración con servicios externos.
- Ampliación de los mecanismos de generación de reportes.
- Incorporación de nuevas herramientas de análisis.
- Integración de tecnologías adicionales de persistencia.
- Mejoras en la experiencia de usuario.
- Ampliación de las funcionalidades administrativas.

Estas propuestas no deben presentarse como características terminadas si todavía no están disponibles en la aplicación.

## 11. Conclusión

LabLogbook representa la implementación de una solución web orientada a centralizar y facilitar la gestión de laboratorios, asistencias, actividades académicas, recursos y procesos relacionados.

La arquitectura cliente-servidor, el uso de Angular y Django REST Framework, la autenticación JWT y la organización de funcionalidades por roles proporcionan la estructura técnica para desarrollar los procesos descritos en la tesis.

La concordancia entre el documento académico y el software debe comprobarse mediante la revisión del código fuente, los modelos de datos, los diagramas, las interfaces y las pruebas funcionales.

De esta manera, la documentación de la tesis reflejará de forma precisa el alcance real de la versión implementada y distinguirá las funcionalidades disponibles de las mejoras propuestas para futuras versiones.

---

**Proyecto:** LabLogbook  
**Documento:** Guía de concordancia entre el proyecto y la tesis.