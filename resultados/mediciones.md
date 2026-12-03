# Mediciones

Python 3.13.18, linux, 2 CPU. Mediana de 5 repeticiones en ms. Compilar = léxico + sintáctico + semántico + generación dentro del proceso (sin archivos). Ejecutar = `python salida.py` completo (incluye arrancar Python).

| m bloques | sentencias | caracteres | tokens | léxico | compilar | ejecutar |
|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 1 | 0.0 | 0.0 | 17.1 |
| 100 | 400 | 10536 | 3701 | 4.5 | 7.7 | 19.9 |
| 1000 | 4000 | 113144 | 37001 | 62.0 | 95.0 | 71.7 |
| 10000 | 40000 | 1211152 | 370001 | 608.1 | 1178.0 | 606.9 |
