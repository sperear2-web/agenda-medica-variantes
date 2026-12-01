# Escenario de prueba fallida y corrección

Evidencia de que el pipeline de CI **detecta un defecto, impide su integración y vuelve a verde
tras la corrección**. El defecto se introdujo **de forma intencional** para demostrar el ciclo
*construir → probar → (falla) corregir → repetir → (pasa) artefacto*, que exige el componente práctico.

## 1. El defecto

Rama `feature/prueba-fallida`. El commit
`refactor(citas): consulta los choques de horario directamente en la base de datos`
cambia `hay_choque()` en `citas/services.py` para «optimizar» la consulta:

```diff
-    inicio = datetime.combine(fecha, hora)
     ...
-    return any(se_solapan(inicio, datetime.combine(o.fecha, o.hora)) for o in otras)
+    # Consulta directa en la base: evita cargar y comparar cada cita en Python.
+    return otras.filter(hora=hora).exists()
```

Parece equivalente, pero **solo detecta citas que empiezan a la misma hora exacta**. Las citas
duran 30 minutos, así que una cita a las 10:15 se cruza con otra de las 10:00 y ya no se detecta:
el sistema permitiría reservar dos veces al mismo especialista.

## 2. Cómo se detecta en GitHub Actions

Al hacer *push* de la rama y abrir el PR hacia `develop`:

1. **Pull Request → pestaña *Checks*** (o el recuadro de checks al final del PR):
   ❌ `Pruebas (basica)` y ❌ `Pruebas (premium)`. `Build sitio estático` queda **omitido**
   (*skipped*) porque depende de las pruebas: **no se genera artefacto**. El botón de merge
   queda bloqueado por la protección de ramas.
2. **Actions → workflow *CI* → la ejecución en rojo → *Summary***: la tabla del job muestra
   `Fallaron: 1` y el nombre de la prueba:
   `tests.test_citas::test_detecta_choque_de_horario_del_mismo_especialista — Failed: DID NOT RAISE ValidationError`.
3. **Job `Pruebas (basica)` → paso `Ejecutar pruebas`**: en el log, buscar (lupa o `Ctrl+F`) `FAILED`.
   - Bloque `FAILURES`: el traceback señala
     `tests/test_citas.py:57` → `with pytest.raises(ValidationError, match="se cruza"):`
     con la línea `E   Failed: DID NOT RAISE <class 'django.core.exceptions.ValidationError'>`.
   - Bloque `short test summary info`:
     `FAILED tests/test_citas.py::test_detecta_choque_de_horario_del_mismo_especialista`.
4. **Interpretación**: la prueba esperaba que una cita a las 10:15 fuera rechazada por choque con
   la de las 10:00, y no lo fue. La función responsable es `hay_choque()`
   (`citas/services.py`), llamada desde `Cita.clean()` (`citas/models.py`).
5. El artefacto `reportes-pruebas-basica` (JUnit XML + cobertura) también registra el fallo.

## 3. Corrección

Commit `fix(citas): restaura la detección de solapamiento parcial de citas`: vuelve a comparar
intervalos con `se_solapan()`. Se agrega además
`test(citas): agrega prueba de regresión para citas que empiezan antes`
(cita de 09:45, que termina 10:15, contra otra de 10:00), para que el defecto no regrese.

Resultado: ✅ todos los checks en verde, el job de build genera el artefacto `sitio-estatico`
y el PR se puede aprobar e integrar.

## 4. Capturas para el informe

| # | Captura | Dónde |
|---|---------|-------|
| 1 | Ejecución en **rojo** | Actions → CI → run del commit `refactor(citas)…` |
| 2 | **Log con el error** (`FAILED` y `DID NOT RAISE`) | Job *Pruebas (basica)* → paso *Ejecutar pruebas* |
| 3 | Summary con la tabla de pruebas fallidas | Run en rojo → *Summary* |
| 4 | PR bloqueado (checks fallidos, merge deshabilitado) | Pull Request → final de la página |
| 5 | **Commit de corrección** `fix(citas)…` | Pull Request → *Commits* o vista del commit |
| 6 | Ejecución en **verde** con el artefacto | Actions → CI → run del commit `fix(citas)…` → *Artifacts* |
