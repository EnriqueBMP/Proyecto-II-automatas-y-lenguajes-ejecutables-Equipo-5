# Proyecto II — Mini-compilador TC (Equipo XX)

Compilador de un lenguaje pequeño (variables enteras, `mostrar` y `validar`) que genera un
programa Python. Conserva los autómatas del Proyecto I (estacionamiento, Σ = {T, P, S}).

Probado con **Python 3.13.18**. Solo usa la biblioteca estándar.

## Archivos

| Archivo | Qué hace |
|---|---|
| `compilador.py` | El compilador completo, en cuatro secciones: **léxico** (tablas AFD de IDENT y NUM), **sintáctico** (parser descendente recursivo que construye el AST), **semántico** (tabla de símbolos) y **generación** de código Python. |
| `soporte_tc.py` | Módulo que importa el programa generado. Tiene los simuladores del Proyecto I, el AFD L1, el AFN L2, la conversión AFN→AFD por subconjuntos y `validar()`. Con `python soporte_tc.py` muestra la tabla de subconjuntos. |
| `pruebas.py` | Todas las pruebas: la regresión del Proyecto I y los 42 programas, con su resultado esperado y su justificación. Con `--medir` mide los tiempos. |
| `proyecto1_original.py` | Código del notebook del Proyecto I sin cambios, para comparar. |
| `ejemplos/` | `demo.tc` (ejemplo del enunciado) y `estacionamiento.tc`. |
| `pruebas/` | Los 42 programas `.tc` de prueba (v = válidos, l = léxicos, s = sintácticos, m = semánticos, f = fuera del alfabeto). |
| `generado/` | Código generado de ejemplo, con su copia de `soporte_tc.py`. |
| `resultados/` | `resultados.md` (pruebas) y `mediciones.md` (tiempos). |

## Uso

```
python compilador.py ejemplos/demo.tc -o salida.py
python salida.py
```

Salida: `14`, `20`, `FUERA_DEL_ALFABETO`, `FUERA_DEL_ALFABETO`. Las minúsculas de "ics" no están en Σ.

Para ver las etapas intermedias, agregue `--tokens`, `--ast`, `--simbolos` o `--traza` (llamadas del parser).

**Módulo de apoyo:** el programa generado importa `soporte_tc.py`, que debe estar en la **misma
carpeta** que el programa. Si la salida va a otra carpeta, el compilador lo copia ahí automáticamente.

**Errores:** se reporta el primero, con etapa, línea, columna y motivo, y no se genera archivo:

```
Error léxico (línea 1, columna 11): carácter no permitido '@'
```

## Pruebas

```
python pruebas.py            # regresión del Proyecto I + 42 programas
python pruebas.py --medir    # tiempos de compilación y ejecución
```
