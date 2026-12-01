## Descripción

<!-- ¿Qué cambia y por qué? Enlace a la tarea de docs/RESPONSABILIDADES.md si aplica. -->

## Tipo de cambio

- [ ] `feat` — nueva funcionalidad
- [ ] `fix` — corrección de error
- [ ] `test` — pruebas
- [ ] `ci` — integración / despliegue continuo
- [ ] `docs` — documentación
- [ ] `chore` — mantenimiento / configuración

## Variante afectada

- [ ] Ambas (núcleo común)
- [ ] Solo Básica
- [ ] Solo Premium (Clínica)
- [ ] Modelo de características (`config/features.json`)

## Verificación

- [ ] La rama parte de `develop` actualizado y el PR apunta a `develop` (o `develop → main` en un release)
- [ ] Los commits siguen Conventional Commits (`tipo(alcance): descripción`)
- [ ] `ruff check .` sin errores
- [ ] `python manage.py check` y `python manage.py makemigrations --check` sin cambios pendientes
- [ ] `pytest` pasa en `APP_VARIANT=basica` y `APP_VARIANT=premium`
- [ ] No se incluyen secretos, `.env` ni bases de datos
- [ ] El pipeline de CI está en verde

## Evidencia

<!-- Capturas o enlaces a la ejecución de GitHub Actions. -->

## Revisor asignado

<!-- Según la rotación de docs/RESPONSABILIDADES.md -->
