# Resultados de las pruebas

## Regresión del Proyecto I

| Entrada | Esperado | Justificación | Simulador P1 | Integrado (validar afd) | ¿Coincide? |
|---|---|---|---|---|---|
| TPS | ACEPTA | a=1, b=1 | ACEPTA | ACEPTA | Sí |
| TPPS | ACEPTA | b=2 | ACEPTA | ACEPTA | Sí |
| TPPPS | ACEPTA | b=3, tope de P | ACEPTA | ACEPTA | Sí |
| TTPS | ACEPTA | a=2, tope de T | ACEPTA | ACEPTA | Sí |
| TTPPPS | ACEPTA | ambos topes | ACEPTA | ACEPTA | Sí |
| TS | RECHAZA | falta el pago | RECHAZA | RECHAZA | Sí |
| TTTPS | RECHAZA | tercera T | RECHAZA | RECHAZA | Sí |
| TPPPPS | RECHAZA | cuarta P | RECHAZA | RECHAZA | Sí |
| TPSS | RECHAZA | S extra | RECHAZA | RECHAZA | Sí |
| TSP | RECHAZA | orden incorrecto | RECHAZA | RECHAZA | Sí |
| ε | RECHAZA | ε: q0 no es final | RECHAZA | RECHAZA | Sí |
| TPXS | FUERA_DEL_ALFABETO | X no está en Σ | FUERA_DEL_ALFABETO | FUERA_DEL_ALFABETO | Sí |

| Entrada | Esperado | Justificación | AFN original | AFD convertido (validar afn) | ¿Coincide? |
|---|---|---|---|---|---|
| PS | ACEPTA | es el patrón | ACEPTA | ACEPTA | Sí |
| TPS | ACEPTA | PS tras un prefijo | ACEPTA | ACEPTA | Sí |
| TPST | ACEPTA | q2 absorbente | ACEPTA | ACEPTA | Sí |
| TPPS | ACEPTA | la segunda P forma PS | ACEPTA | ACEPTA | Sí |
| PSP | ACEPTA | PS al inicio | ACEPTA | ACEPTA | Sí |
| TTT | RECHAZA | no hay P ni S | RECHAZA | RECHAZA | Sí |
| PPP | RECHAZA | P sin S | RECHAZA | RECHAZA | Sí |
| TSP | RECHAZA | S antes de P | RECHAZA | RECHAZA | Sí |
| STP | RECHAZA | no hay P seguida de S | RECHAZA | RECHAZA | Sí |
| PTS | RECHAZA | patrón interrumpido | RECHAZA | RECHAZA | Sí |
| ε | RECHAZA | ε no contiene PS | RECHAZA | RECHAZA | Sí |
| TPXS | FUERA_DEL_ALFABETO | X no está en Σ | FUERA_DEL_ALFABETO | FUERA_DEL_ALFABETO | Sí |

Comparación exhaustiva de 88573 cadenas (longitud 0 a 10) entre AFN original, AFN del notebook, AFD convertido y las definiciones de L1 y L2: **0 diferencias**.
Conversión de un AFN de prueba que produce el conjunto vacío: **correcta**.

## Programas de prueba

| # | Archivo | Esperado | Justificación | Obtenido | ¿Coincide? |
|---|---|---|---|---|---|
| 1 | v01_variables.tc | 45 | Tres declaraciones encadenadas; total = 15*3 = 45. Cubre variables y su uso posterior. | 45 | Sí |
| 2 | v02_prioridad.tc | 14 / 10 / 4 / 19 | El producto tiene prioridad: 2+(3*4)=14, (2*3)+4=10, 10-(2*3)=4, ((2*3)*4)-5=19. | 14 / 10 / 4 / 19 | Sí |
| 3 | v03_resta_izquierda.tc | 4 / 5 / -9 / 91 | Resta asociativa por la izquierda: (8-3)-1=4 (no 8-(3-1)=6); ((20-5)-5)-5=5; (1-5)-5=-9 produce un negativo; los paréntesis cambian la agrupación: 100-9=91. | 4 / 5 / -9 / 91 | Sí |
| 4 | v04_parentesis_anidados.tc | 14 / 8 / 7 | 2*(3+4)=14; (3*(3+3))-10=8; paréntesis redundantes no crean nodos y dan 7. | 14 / 8 / 7 | Sí |
| 5 | v05_varias_sentencias.tc | 14 / 20 / ACEPTA / ACEPTA / -8 | Mezcla de los tres tipos de sentencia. base=14, ajuste=(14-4)*2=20. TPS ∈ L1 (a=1,b=1). TPPS contiene PS, ∈ L2. x=20-28=-8. | 14 / 20 / ACEPTA / ACEPTA / -8 | Sí |
| 6 | v06_cadena_vacia.tc | RECHAZA / RECHAZA | "" es la cadena vacía ε: L1 exige al menos T P S (q0 ∉ F) y ε no contiene PS ({q0} ∩ F = ∅). Ambos RECHAZA, no FUERA_DEL_ALFABETO. | RECHAZA / RECHAZA | Sí |
| 7 | v07_afd_acepta_rechaza.tc | ACEPTA / RECHAZA / RECHAZA / RECHAZA / ACEPTA | AFD L1: TTPPPS usa ambos topes (a=2,b=3) → ACEPTA; cuarta P (q5,P)→qt; tercera T (q2,T)→qt; S extra (q6,S)→qt; TPS caso mínimo. | ACEPTA / RECHAZA / RECHAZA / RECHAZA / ACEPTA | Sí |
| 8 | v08_afn_acepta_rechaza.tc | ACEPTA / ACEPTA / RECHAZA / RECHAZA / ACEPTA | AFN L2 (vía AFD convertido): PS es el patrón; TPST acepta porque q2 es absorbente; PTS interrumpe el patrón; TSP tiene S antes de P; TTPPSPS contiene PS. | ACEPTA / ACEPTA / RECHAZA / RECHAZA / ACEPTA | Sí |
| 9 | v09_programa_vacio.tc | (sin salida) | Programa vacío (solo espacios y saltos de línea): es válido, se genera código y no produce salida. | (sin salida) | Sí |
| 10 | v10_identificadores.tc | 16 / 7 / 49 | letx y afd1 son IDENT (la palabra se lee completa antes de buscar reservadas); Let ≠ let (mayúsculas); 007 vale 7 en base diez; print no choca con Python gracias a v_print. 3*16+1=49. | 16 / 7 / 49 | Sí |
| 11 | v11_negativos_grandes.tc | -15 / 9999999999999999999800000000000000000001 | Los literales no tienen signo, pero 0-(5*3) da -15. Los enteros no tienen límite de tamaño: (10^20-1)^2. | -15 / 9999999999999999999800000000000000000001 | Sí |
| 12 | v12_espacios.tc | 15 / RECHAZA / RECHAZA | Tabuladores, saltos de línea y ausencia de espacios solo separan tokens. TP no tiene S: RECHAZA en ambos modelos. | 15 / RECHAZA / RECHAZA | Sí |
| 13 | v13_estacionamiento.tc | 35 / ACEPTA / ACEPTA / RECHAZA / 40 | Contexto del estacionamiento: total = 45-10 = 35; TTPPS = ticket reinsertado y dos pagos ∈ L1; TPTPS contiene PS ∈ L2 pero T tras P lleva a qt en el AFD; 70 - 2*15 = 40. | 35 / ACEPTA / ACEPTA / RECHAZA / 40 | Sí |
| 14 | l01_caracter_no_permitido.tc | léxico 1:11 | '@' no pertenece a ninguna clase de token (ejemplo del enunciado). | Error léxico (línea 1, columna 11): carácter no permitido '@' | Sí |
| 15 | l02_cadena_sin_cierre.tc | léxico 1:13 | La comilla abierta en 1:13 no se cierra antes del fin de la línea; se reporta en la posición de la comilla de apertura. | Error léxico (línea 1, columna 13): cadena sin comilla de cierre | Sí |
| 16 | l03_escape_invalido.tc | léxico 1:16 | \q no es uno de los escapes admitidos (\" \\ \n \t \r). | Error léxico (línea 1, columna 16): escape no válido '\q' | Sí |
| 17 | l04_tabulador_literal.tc | léxico 1:15 | Un tabulador literal no es un carácter imprimible: dentro de una cadena debe escribirse \t. Nota: el esperado original decía columna 14 por un conteo manual erróneo. | Error léxico (línea 1, columna 15): carácter no imprimible '\t' en la cadena | Sí |
| 18 | l08_salto_en_cadena.tc | léxico 2:13 | La cadena continúa en la línea siguiente: un salto de línea literal deja la cadena sin cierre; se reporta la comilla de apertura (2:13). | Error léxico (línea 2, columna 13): cadena sin comilla de cierre | Sí |
| 19 | l05_guion_bajo_inicial.tc | léxico 1:5 | IDENT debe comenzar con letra ASCII; '_' solo es válido después de la primera letra. | Error léxico (línea 1, columna 5): carácter no permitido '_' | Sí |
| 20 | l06_letra_no_ascii.tc | léxico 1:6 | ñ no es letra ASCII: el AFD de IDENT termina en 'a' y ñ no inicia ningún token. | Error léxico (línea 1, columna 6): carácter no permitido 'ñ' | Sí |
| 21 | l07_division.tc | léxico 2:11 | El lenguaje no tiene división; '/' es un carácter no permitido en la línea 2. | Error léxico (línea 2, columna 11): carácter no permitido '/' | Sí |
| 22 | s01_falta_punto_coma.tc | sintáctico 2:1 | Falta ';' al final de la declaración; el error aparece al leer 'mostrar' en 2:1. | Error sintáctico (línea 2, columna 1): se esperaba ';' y se encontró 'mostrar' | Sí |
| 23 | s02_operando_ausente.tc | sintáctico 1:13 | Después de '+' factor() necesita un operando y encuentra ';' (ejemplo del enunciado). | Error sintáctico (línea 1, columna 13): se esperaba un número, un identificador o '(' y se encontró ';' | Sí |
| 24 | s03_parentesis_sin_cierre.tc | sintáctico 1:21 | El ')' en 20 cierra el '(' de la columna 14; el de la columna 9 queda abierto al llegar a ';'. | Error sintáctico (línea 1, columna 21): se esperaba ')' para cerrar el '(' de la línea 1, columna 9 y se encontró ';' | Sí |
| 25 | s04_parentesis_sobrante.tc | sintáctico 1:15 | El segundo ')' no tiene pareja: tras mostrar(...) se espera ';'. | Error sintáctico (línea 1, columna 15): se esperaba ';' y se encontró ')' | Sí |
| 26 | s05_tokens_sobrantes.tc | sintáctico 1:11 | Sobra el número 2: la expresión terminó en 1 y debía seguir ';'. | Error sintáctico (línea 1, columna 11): se esperaba ';' y se encontró '2' | Sí |
| 27 | s06_modelo_invalido.tc | sintáctico 1:9 | afx es IDENT, no uno de los modelos reservados. | Error sintáctico (línea 1, columna 9): se esperaba 'afd' o 'afn' y se encontró 'afx' | Sí |
| 28 | s07_menos_unario.tc | sintáctico 1:9 | No hay menos unario: factor no puede empezar con '-'. | Error sintáctico (línea 1, columna 9): se esperaba un número, un identificador o '(' y se encontró '-' | Sí |
| 29 | s08_reservada_como_identificador.tc | sintáctico 1:5 | mostrar es palabra reservada (token MOSTRAR), no puede declararse. | Error sintáctico (línea 1, columna 5): se esperaba un identificador y se encontró 'mostrar' | Sí |
| 30 | s09_fin_inesperado.tc | sintáctico 1:11 | El archivo termina sin ';'; se reporta el token EOF en 1:11. | Error sintáctico (línea 1, columna 11): se esperaba ';' y se encontró el fin de la entrada | Sí |
| 31 | s10_sentencia_sobrante.tc | sintáctico 1:13 | Tokens sobrantes a nivel de programa: '5 ;' no es una sentencia. | Error sintáctico (línea 1, columna 13): se esperaba 'let', 'mostrar' o 'validar' y se encontró '5' | Sí |
| 32 | m01_no_declarada.tc | semántico 1:9 | Uso sin declaración previa (ejemplo del enunciado). | Error semántico (línea 1, columna 9): la variable 'x' no ha sido declarada | Sí |
| 33 | m02_propia_declaracion.tc | semántico 1:9 | En su propia declaración x aún no está disponible: se reporta como no declarada. | Error semántico (línea 1, columna 9): la variable 'x' no ha sido declarada | Sí |
| 34 | m03_redeclaracion.tc | semántico 2:5 | x ya existe en la tabla de símbolos (1:5). | Error semántico (línea 2, columna 5): redeclaración de 'x' (declarada en línea 1, columna 5) | Sí |
| 35 | m04_no_declarada_anidada.tc | semántico 2:25 | La referencia no declarada está a tres niveles de paréntesis dentro de mostrar. | Error semántico (línea 2, columna 25): la variable 'b' no ha sido declarada | Sí |
| 36 | m05_uso_antes_de_declaracion.tc | semántico 1:13 | tarifa se declara después: las sentencias se revisan en orden. | Error semántico (línea 1, columna 13): la variable 'tarifa' no ha sido declarada | Sí |
| 37 | m06_redeclaracion_tras_uso.tc | semántico 4:5 | b se redeclara en otra sentencia aunque su expresión sea válida. | Error semántico (línea 4, columna 5): redeclaración de 'b' (declarada en línea 2, columna 5) | Sí |
| 38 | m07_mayusculas.tc | semántico 3:9 | Los identificadores distinguen mayúsculas: tarifa ≠ Tarifa. | Error semántico (línea 3, columna 9): la variable 'tarifa' no ha sido declarada | Sí |
| 39 | f01_afd_fuera.tc | FUERA_DEL_ALFABETO / FUERA_DEL_ALFABETO / ACEPTA | X y las minúsculas no están en Σ={T,P,S}; el programa compila y lo reporta al ejecutarse. TPS sí se acepta. | FUERA_DEL_ALFABETO / FUERA_DEL_ALFABETO / ACEPTA | Sí |
| 40 | f02_afn_fuera.tc | FUERA_DEL_ALFABETO / FUERA_DEL_ALFABETO / ACEPTA | El espacio y la x están fuera de Σ aunque PS aparezca antes de la x: la categoría no se confunde con ACEPTA/RECHAZA. | FUERA_DEL_ALFABETO / FUERA_DEL_ALFABETO / ACEPTA | Sí |
| 41 | f03_escapes.tc | FUERA_DEL_ALFABETO / FUERA_DEL_ALFABETO / FUERA_DEL_ALFABETO / FUERA_DEL_ALFABETO / FUERA_DEL_ALFABETO / 1 | Los escapes se interpretan antes de validar: \" da una comilla, \\ una barra, \t un tabulador, \n un salto; ñ es Unicode imprimible válido en la cadena. Ninguno está en Σ. | FUERA_DEL_ALFABETO / FUERA_DEL_ALFABETO / FUERA_DEL_ALFABETO / FUERA_DEL_ALFABETO / FUERA_DEL_ALFABETO / 1 | Sí |
| 42 | f04_demo_enunciado.tc | 14 / 20 / FUERA_DEL_ALFABETO / FUERA_DEL_ALFABETO | Ejemplo de la sección 9: i, c y s (minúsculas) no están en Σ={T,P,S} de ninguno de los dos modelos. | 14 / 20 / FUERA_DEL_ALFABETO / FUERA_DEL_ALFABETO | Sí |
