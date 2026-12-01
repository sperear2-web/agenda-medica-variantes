# Changelog

Todos los cambios relevantes de este proyecto se documentan en este archivo.

El formato se basa en [Keep a Changelog 1.1.0](https://keepachangelog.com/es-ES/1.1.0/)
y el proyecto se adhiere a [Semantic Versioning 2.0.0](https://semver.org/lang/es/).

## [Unreleased]

## [1.0.0] - 2026-12-01

### Added
- Proyecto Django 5.2 con configuración por variables de entorno (`SECRET_KEY`, `APP_VARIANT`, `DATABASE_URL`).
- Modelo de características en `config/features.json` y helper `is_feature_enabled()`.
- Inicio de sesión con `django.contrib.auth` y administración de Django.
- Gestión de pacientes: registro, listado y detalle.
- Gestión de citas: agendar, listar, ver detalle y cancelar; especialistas.
- Validaciones de negocio: no agendar en fecha pasada y detección de choque de horarios.
- Comando `seed_demo` con datos de demostración.
- Exportación estática de ambas variantes con django-distill y verificación de enlaces.
- Pipeline de integración continua: lint, pruebas por variante (JUnit y cobertura), build del
  sitio estático, artefactos descargables y resumen de ejecución.
- Workflow de release que publica el sitio estático y el paquete del código.

### Fixed
- Detección de choque de horarios para citas que se solapan parcialmente.

[Unreleased]: https://github.com/sperear2-web/agenda-medica-variantes/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/sperear2-web/agenda-medica-variantes/releases/tag/v1.0.0
