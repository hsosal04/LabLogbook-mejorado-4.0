# Cambios realizados en esta actualización

## 1. Ajustes para mejorar la concordancia con la tesis

- Se revisó la terminología utilizada en el sistema para unificar los nombres de módulos, funciones y acciones con la redacción de la tesis.
- Se unificaron en español los textos visibles de las principales interfaces del frontend.
- Se ajustó la etiqueta del botón correspondiente al reporte de utilización para describir con mayor claridad la acción que realiza.
- Se incorporó la guía `GUIA_CONCORDANCIA_TESIS.md` para facilitar la relación entre la implementación del sistema y los contenidos de los capítulos de desarrollo y resultados de la tesis.
- Se precisó la documentación técnica para distinguir entre la configuración local, el entorno de producción y las tecnologías consideradas para futuras integraciones.

## 2. Cambios funcionales y de presentación

### 2.1 Backend

- Se mantiene la autenticación basada en JSON Web Token (JWT).
- Se conservan los cuatro roles del sistema: Administrador, Supervisor, Profesor y Estudiante.
- Se mantienen las validaciones para impedir que un usuario tenga más de una asistencia abierta simultáneamente.
- Se conserva la validación que exige que la hora de salida sea posterior a la hora de entrada.
- Se mantiene la organización de los módulos de actividades, laboratorios, uso de salones, reportes y horarios semanales.
- Se revisó la redacción de los mensajes de validación y permisos para mantener consistencia con la interfaz en español.
- Se establece que Profesor y Estudiante registran y cierran únicamente sus propias asistencias, sin modificar registros de otras personas.
- Se mantienen las restricciones de consulta de asistencias: el Administrador puede consultar todas y el Supervisor únicamente las correspondientes a sus laboratorios asignados.

### 2.2 Frontend

- Se ajustó la terminología del módulo de laboratorios para identificar con mayor claridad el catálogo y la gestión de supervisores.
- Se modificaron los textos visibles del módulo de horarios para describirlo como horario semanal de clases.
- Se ajustó la presentación del panel principal para mostrar las funciones disponibles según el rol del usuario.
- Se revisaron mensajes de error y validación en los módulos de asistencias, reportes y uso de salones.
- En el módulo de reportes, la etiqueta del botón **«Actualizar utilización»** se sustituyó por **«Generar reporte de utilización»**, con el propósito de comunicar mejor la operación disponible.

## 3. Documentación y distribución del proyecto

- Se actualizó el archivo `README.md` con instrucciones de instalación, ejecución y actualización del repositorio.
- Se incorporó `GUIA_CONCORDANCIA_TESIS.md` como documento de apoyo para relacionar los módulos implementados con los apartados de la tesis.
- Se organizaron las referencias documentales para facilitar la revisión técnica y académica del proyecto.
- Se recomienda excluir del paquete de distribución las carpetas generadas por los entornos de desarrollo, como `node_modules`, `.venv`, `venv`, `.angular` y `__pycache__`.
- Se recomienda no incluir archivos de configuración con contraseñas, claves secretas, tokens o información personal.

## 4. Consideraciones técnicas

La aplicación mantiene una arquitectura cliente-servidor compuesta por:

- **Frontend:** Angular 19.
- **Backend:** Python y Django REST Framework.
- **Autenticación:** JSON Web Token (JWT).
- **Base de datos local:** SQLite.
- **Base de datos contemplada para producción:** PostgreSQL.

Las tecnologías adicionales, como MySQL y Firebase/Firestore, se consideran alternativas o posibles integraciones futuras y no deben presentarse como componentes activos de esta versión.

## 5. Consideraciones para la validación

Los cambios descritos deben verificarse mediante pruebas funcionales de los módulos correspondientes.

Se recomienda comprobar:

- Inicio de sesión y permisos de cada rol.
- Registro y cierre de asistencias propias.
- Restricción de modificación de asistencias ajenas.
- Consulta de asistencias según el rol.
- Funcionamiento de los módulos de laboratorios, actividades y solicitudes.
- Consulta de horarios semanales.
- Generación de reportes de asistencias y utilización.
- Correspondencia entre las interfaces, los permisos y los requerimientos de la tesis.

Los resultados de estas pruebas deberán documentarse por separado para evitar confundir los cambios realizados con las funcionalidades que ya fueron verificadas.

---

**Proyecto:** LabLogbook  
**Documento:** Cambios realizados en esta actualización.