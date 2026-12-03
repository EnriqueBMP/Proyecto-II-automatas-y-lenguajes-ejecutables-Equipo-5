"""Todas las pruebas del proyecto, sin intervención manual.
    python pruebas.py           regresión del Proyecto I + 42 programas -> resultados/resultados.md
    python pruebas.py --medir   tiempos de compilación y ejecución      -> resultados/mediciones.md"""

import itertools
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

import compilador
import proyecto1_original as P1
import soporte_tc as S

AQUI = os.path.dirname(os.path.abspath(__file__))
A, R, F = "ACEPTA", "RECHAZA", "FUERA_DEL_ALFABETO"

# Los 12 casos del Proyecto I por modelo: (entrada, esperado, justificación).
CASOS_AFD = [("TPS", A, "a=1, b=1"), ("TPPS", A, "b=2"), ("TPPPS", A, "b=3, tope de P"),
             ("TTPS", A, "a=2, tope de T"), ("TTPPPS", A, "ambos topes"),
             ("TS", R, "falta el pago"), ("TTTPS", R, "tercera T"), ("TPPPPS", R, "cuarta P"),
             ("TPSS", R, "S extra"), ("TSP", R, "orden incorrecto"), ("", R, "ε: q0 no es final"),
             ("TPXS", F, "X no está en Σ")]
CASOS_AFN = [("PS", A, "es el patrón"), ("TPS", A, "PS tras un prefijo"), ("TPST", A, "q2 absorbente"),
             ("TPPS", A, "la segunda P forma PS"), ("PSP", A, "PS al inicio"),
             ("TTT", R, "no hay P ni S"), ("PPP", R, "P sin S"), ("TSP", R, "S antes de P"),
             ("STP", R, "no hay P seguida de S"), ("PTS", R, "patrón interrumpido"),
             ("", R, "ε no contiene PS"), ("TPXS", F, "X no está en Σ")]

# Programas de prueba: (archivo, esperado, justificación escrita antes de ejecutar).
# esperado = lista de líneas de salida, o (etapa, línea, columna, texto del motivo) si debe fallar.
CASOS = [
    ('v01_variables.tc', ['45'],
     'Tres declaraciones encadenadas; total = 15*3 = 45. Cubre variables y su uso posterior.'),
    ('v02_prioridad.tc', ['14', '10', '4', '19'],
     'El producto tiene prioridad: 2+(3*4)=14, (2*3)+4=10, 10-(2*3)=4, ((2*3)*4)-5=19.'),
    ('v03_resta_izquierda.tc', ['4', '5', '-9', '91'],
     'Resta asociativa por la izquierda: (8-3)-1=4 (no 8-(3-1)=6); ((20-5)-5)-5=5; (1-5)-5=-9 produce un negativo; los paréntesis cambian la agrupación: 100-9=91.'),
    ('v04_parentesis_anidados.tc', ['14', '8', '7'],
     '2*(3+4)=14; (3*(3+3))-10=8; paréntesis redundantes no crean nodos y dan 7.'),
    ('v05_varias_sentencias.tc', ['14', '20', 'ACEPTA', 'ACEPTA', '-8'],
     'Mezcla de los tres tipos de sentencia. base=14, ajuste=(14-4)*2=20. TPS ∈ L1 (a=1,b=1). TPPS contiene PS, ∈ L2. x=20-28=-8.'),
    ('v06_cadena_vacia.tc', ['RECHAZA', 'RECHAZA'],
     '"" es la cadena vacía ε: L1 exige al menos T P S (q0 ∉ F) y ε no contiene PS ({q0} ∩ F = ∅). Ambos RECHAZA, no FUERA_DEL_ALFABETO.'),
    ('v07_afd_acepta_rechaza.tc', ['ACEPTA', 'RECHAZA', 'RECHAZA', 'RECHAZA', 'ACEPTA'],
     'AFD L1: TTPPPS usa ambos topes (a=2,b=3) → ACEPTA; cuarta P (q5,P)→qt; tercera T (q2,T)→qt; S extra (q6,S)→qt; TPS caso mínimo.'),
    ('v08_afn_acepta_rechaza.tc', ['ACEPTA', 'ACEPTA', 'RECHAZA', 'RECHAZA', 'ACEPTA'],
     'AFN L2 (vía AFD convertido): PS es el patrón; TPST acepta porque q2 es absorbente; PTS interrumpe el patrón; TSP tiene S antes de P; TTPPSPS contiene PS.'),
    ('v09_programa_vacio.tc', [],
     'Programa vacío (solo espacios y saltos de línea): es válido, se genera código y no produce salida.'),
    ('v10_identificadores.tc', ['16', '7', '49'],
     'letx y afd1 son IDENT (la palabra se lee completa antes de buscar reservadas); Let ≠ let (mayúsculas); 007 vale 7 en base diez; print no choca con Python gracias a v_print. 3*16+1=49.'),
    ('v11_negativos_grandes.tc', ['-15', '9999999999999999999800000000000000000001'],
     'Los literales no tienen signo, pero 0-(5*3) da -15. Los enteros no tienen límite de tamaño: (10^20-1)^2.'),
    ('v12_espacios.tc', ['15', 'RECHAZA', 'RECHAZA'],
     'Tabuladores, saltos de línea y ausencia de espacios solo separan tokens. TP no tiene S: RECHAZA en ambos modelos.'),
    ('v13_estacionamiento.tc', ['35', 'ACEPTA', 'ACEPTA', 'RECHAZA', '40'],
     'Contexto del estacionamiento: total = 45-10 = 35; TTPPS = ticket reinsertado y dos pagos ∈ L1; TPTPS contiene PS ∈ L2 pero T tras P lleva a qt en el AFD; 70 - 2*15 = 40.'),
    ('l01_caracter_no_permitido.tc', ("léxico", 1, 11, "carácter no permitido '@'"),
     "'@' no pertenece a ninguna clase de token (ejemplo del enunciado)."),
    ('l02_cadena_sin_cierre.tc', ("léxico", 1, 13, 'sin comilla de cierre'),
     'La comilla abierta en 1:13 no se cierra antes del fin de la línea; se reporta en la posición de la comilla de apertura.'),
    ('l03_escape_invalido.tc', ("léxico", 1, 16, 'escape no válido'),
     '\\q no es uno de los escapes admitidos (\\" \\\\ \\n \\t \\r).'),
    ('l04_tabulador_literal.tc', ("léxico", 1, 15, 'no imprimible'),
     'Un tabulador literal no es un carácter imprimible: dentro de una cadena debe escribirse \\t. Nota: el esperado original decía columna 14 por un conteo manual erróneo.'),
    ('l08_salto_en_cadena.tc', ("léxico", 2, 13, 'sin comilla de cierre'),
     'La cadena continúa en la línea siguiente: un salto de línea literal deja la cadena sin cierre; se reporta la comilla de apertura (2:13).'),
    ('l05_guion_bajo_inicial.tc', ("léxico", 1, 5, "'_'"),
     "IDENT debe comenzar con letra ASCII; '_' solo es válido después de la primera letra."),
    ('l06_letra_no_ascii.tc', ("léxico", 1, 6, "'ñ'"),
     "ñ no es letra ASCII: el AFD de IDENT termina en 'a' y ñ no inicia ningún token."),
    ('l07_division.tc', ("léxico", 2, 11, "'/'"),
     "El lenguaje no tiene división; '/' es un carácter no permitido en la línea 2."),
    ('s01_falta_punto_coma.tc', ("sintáctico", 2, 1, "se esperaba ';'"),
     "Falta ';' al final de la declaración; el error aparece al leer 'mostrar' en 2:1."),
    ('s02_operando_ausente.tc', ("sintáctico", 1, 13, "un número, un identificador o '('"),
     "Después de '+' factor() necesita un operando y encuentra ';' (ejemplo del enunciado)."),
    ('s03_parentesis_sin_cierre.tc', ("sintáctico", 1, 21, "'(' de la línea 1, columna 9"),
     "El ')' en 20 cierra el '(' de la columna 14; el de la columna 9 queda abierto al llegar a ';'."),
    ('s04_parentesis_sobrante.tc', ("sintáctico", 1, 15, "se esperaba ';'"),
     "El segundo ')' no tiene pareja: tras mostrar(...) se espera ';'."),
    ('s05_tokens_sobrantes.tc', ("sintáctico", 1, 11, "se esperaba ';'"),
     "Sobra el número 2: la expresión terminó en 1 y debía seguir ';'."),
    ('s06_modelo_invalido.tc', ("sintáctico", 1, 9, "'afd' o 'afn'"),
     'afx es IDENT, no uno de los modelos reservados.'),
    ('s07_menos_unario.tc', ("sintáctico", 1, 9, "un número, un identificador o '('"),
     "No hay menos unario: factor no puede empezar con '-'."),
    ('s08_reservada_como_identificador.tc', ("sintáctico", 1, 5, 'un identificador'),
     'mostrar es palabra reservada (token MOSTRAR), no puede declararse.'),
    ('s09_fin_inesperado.tc', ("sintáctico", 1, 11, 'el fin de la entrada'),
     "El archivo termina sin ';'; se reporta el token EOF en 1:11."),
    ('s10_sentencia_sobrante.tc', ("sintáctico", 1, 13, "'let', 'mostrar' o 'validar'"),
     "Tokens sobrantes a nivel de programa: '5 ;' no es una sentencia."),
    ('m01_no_declarada.tc', ("semántico", 1, 9, "'x' no ha sido declarada"),
     'Uso sin declaración previa (ejemplo del enunciado).'),
    ('m02_propia_declaracion.tc', ("semántico", 1, 9, "'x' no ha sido declarada"),
     'En su propia declaración x aún no está disponible: se reporta como no declarada.'),
    ('m03_redeclaracion.tc', ("semántico", 2, 5, 'redeclaración'),
     'x ya existe en la tabla de símbolos (1:5).'),
    ('m04_no_declarada_anidada.tc', ("semántico", 2, 25, "'b' no ha sido declarada"),
     'La referencia no declarada está a tres niveles de paréntesis dentro de mostrar.'),
    ('m05_uso_antes_de_declaracion.tc', ("semántico", 1, 13, "'tarifa' no ha sido declarada"),
     'tarifa se declara después: las sentencias se revisan en orden.'),
    ('m06_redeclaracion_tras_uso.tc', ("semántico", 4, 5, 'línea 2'),
     'b se redeclara en otra sentencia aunque su expresión sea válida.'),
    ('m07_mayusculas.tc', ("semántico", 3, 9, "'tarifa' no ha sido declarada"),
     'Los identificadores distinguen mayúsculas: tarifa ≠ Tarifa.'),
    ('f01_afd_fuera.tc', ['FUERA_DEL_ALFABETO', 'FUERA_DEL_ALFABETO', 'ACEPTA'],
     'X y las minúsculas no están en Σ={T,P,S}; el programa compila y lo reporta al ejecutarse. TPS sí se acepta.'),
    ('f02_afn_fuera.tc', ['FUERA_DEL_ALFABETO', 'FUERA_DEL_ALFABETO', 'ACEPTA'],
     'El espacio y la x están fuera de Σ aunque PS aparezca antes de la x: la categoría no se confunde con ACEPTA/RECHAZA.'),
    ('f03_escapes.tc', ['FUERA_DEL_ALFABETO', 'FUERA_DEL_ALFABETO', 'FUERA_DEL_ALFABETO', 'FUERA_DEL_ALFABETO', 'FUERA_DEL_ALFABETO', '1'],
     'Los escapes se interpretan antes de validar: \\" da una comilla, \\\\ una barra, \\t un tabulador, \\n un salto; ñ es Unicode imprimible válido en la cadena. Ninguno está en Σ.'),
    ('f04_demo_enunciado.tc', ['14', '20', 'FUERA_DEL_ALFABETO', 'FUERA_DEL_ALFABETO'],
     'Ejemplo de la sección 9: i, c y s (minúsculas) no están en Σ={T,P,S} de ninguno de los dos modelos.'),
]

def categoria_p1(simulador, modelo, cadena):
    """Como en el Proyecto I: primero se buscan símbolos fuera de Σ y luego se simula."""
    if any(c not in P1.Sigma for c in cadena):
        return F
    return A if simulador(modelo, cadena) else R


def regresion(md):
    fallas = 0
    md += ["## Regresión del Proyecto I", "",
           "| Entrada | Esperado | Justificación | Simulador P1 | Integrado (validar afd) | ¿Coincide? |",
           "|---|---|---|---|---|---|"]
    for w, esp, just in CASOS_AFD:
        orig, integ = categoria_p1(P1.ejecutar, S.AFD_L1, w), S.validar("afd", w)
        fallas += not (esp == orig == integ)
        md.append(f"| {w or 'ε'} | {esp} | {just} | {orig} | {integ} | {'Sí' if esp == orig == integ else 'NO'} |")
    md += ["", "| Entrada | Esperado | Justificación | AFN original | AFD convertido (validar afn) | ¿Coincide? |",
           "|---|---|---|---|---|---|"]
    for w, esp, just in CASOS_AFN:
        orig, conv = categoria_p1(P1.ejecutar_afn, S.AFN_L2, w), S.validar("afn", w)
        fallas += not (esp == orig == conv)
        md.append(f"| {w or 'ε'} | {esp} | {just} | {orig} | {conv} | {'Sí' if esp == orig == conv else 'NO'} |")

    # Todas las cadenas sobre Σ de longitud 0 a 10: el AFD convertido debe decir lo mismo que el AFN.
    L1 = {"T" * a + "P" * b + "S" for a in (1, 2) for b in (1, 2, 3)}
    total = dif = 0
    for n in range(11):
        for w in map("".join, itertools.product("TPS", repeat=n)):
            total += 1
            dif += S.ejecutar_afn(S.AFN_L2, w) != S.ejecutar(S.AFD_L2, w)
            dif += S.ejecutar_afn(P1.AFN, w) != S.ejecutar(S.AFD_L2, w)
            dif += ("PS" in w) != S.ejecutar(S.AFD_L2, w)
            dif += (w in L1) != S.ejecutar(S.AFD_L1, w)

    # La conversión también funciona con un AFN donde aparece el conjunto vacío.
    afn = {"inicial": "p", "aceptacion": {"q"}, "delta": {("p", "a"): {"q"}, ("q", "a"): {"q"}, ("q", "b"): {"q"}}}
    afd = S.subconjuntos(afn, ["a", "b"])
    vacio_ok = frozenset() in afd["conjuntos"].values() and all(
        S.ejecutar(afd, w) == S.ejecutar_afn(afn, w) for n in range(8) for w in itertools.product("ab", repeat=n))

    fallas += dif + (not vacio_ok)
    md += ["", f"Comparación exhaustiva de {total} cadenas (longitud 0 a 10) entre AFN original, AFN del notebook, "
           f"AFD convertido y las definiciones de L1 y L2: **{dif} diferencias**.",
           f"Conversión de un AFN de prueba que produce el conjunto vacío: **{'correcta' if vacio_ok else 'FALLA'}**.", ""]
    print(f"Regresión P1: 24 casos y {total} cadenas exhaustivas -> {'OK' if fallas == 0 else 'FALLAS'}")
    return fallas


def correr_programa(archivo, esperado, carpeta):
    """Compila con compilador.py como proceso; si compila, ejecuta el .py generado aparte."""
    salida_py = os.path.join(carpeta, archivo.replace(".tc", ".py"))
    comp = subprocess.run([sys.executable, os.path.join(AQUI, "compilador.py"),
                           os.path.join(AQUI, "pruebas", archivo), "-o", salida_py],
                          capture_output=True, text=True, encoding="utf-8")
    if isinstance(esperado, tuple):
        etapa, linea, col, motivo = esperado
        primera = comp.stderr.split("\n")[0]
        ok = (comp.returncode == 1 and not os.path.exists(salida_py)
              and primera.startswith(f"Error {etapa} (línea {linea}, columna {col}):") and motivo in primera)
        return ok, primera
    if comp.returncode != 0:
        return False, comp.stderr.split("\n")[0]
    ej = subprocess.run([sys.executable, salida_py], capture_output=True, text=True, encoding="utf-8")
    obtenido = ej.stdout.split("\n")[:-1]
    return obtenido == esperado, " / ".join(obtenido) or "(sin salida)"


def programas(md):
    md += ["## Programas de prueba", "",
           "| # | Archivo | Esperado | Justificación | Obtenido | ¿Coincide? |", "|---|---|---|---|---|---|"]
    bien = 0
    with tempfile.TemporaryDirectory() as carpeta:
        for k, (archivo, esperado, just) in enumerate(CASOS, 1):
            ok, obtenido = correr_programa(archivo, esperado, carpeta)
            bien += ok
            esp = (f"{esperado[0]} {esperado[1]}:{esperado[2]}" if isinstance(esperado, tuple)
                   else " / ".join(esperado) or "(sin salida)")
            md.append(f"| {k} | {archivo} | {esp} | {just} | {obtenido.replace('|', '/')} | {'Sí' if ok else 'NO'} |")
            if not ok:
                print("  NO COINCIDE:", archivo, "->", obtenido)
    md.append("")
    print(f"Programas: {bien}/{len(CASOS)} coinciden")
    return len(CASOS) - bien


def medir():
    """Mediana de 5 repeticiones para tres tamaños de una misma familia de programas."""
    def programa(m):
        return "".join(f"let a_{i} = {i} * 2 + 3 - 1;\nlet b_{i} = (a_{i} - {i}) * (a_{i} + 1);\n"
                       f"mostrar(b_{i} - a_{i});\nvalidar afn \"TPPS\";\n" for i in range(1, m + 1))

    def mediana(f):
        tiempos = []
        for _ in range(5):
            t0 = time.perf_counter()
            f()
            tiempos.append((time.perf_counter() - t0) * 1000)
        return statistics.median(tiempos)

    md = ["# Mediciones", "", f"Python {sys.version.split()[0]}, {sys.platform}, {os.cpu_count()} CPU. Mediana de 5 "
          "repeticiones en ms. Compilar = léxico + sintáctico + semántico + generación dentro del proceso (sin archivos). "
          "Ejecutar = `python salida.py` completo (incluye arrancar Python).", "",
          "| m bloques | sentencias | caracteres | tokens | léxico | compilar | ejecutar |", "|---|---|---|---|---|---|---|"]
    with tempfile.TemporaryDirectory() as d:
        shutil.copy(os.path.join(AQUI, "soporte_tc.py"), d)
        for m in (0, 100, 1000, 10000):
            fuente = programa(m)
            ruta = os.path.join(d, "salida.py")
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(compilador.compilar(fuente)[3])
            lexico = mediana(lambda: compilador.analizar_lexico(fuente))
            comp = mediana(lambda: compilador.compilar(fuente))
            ejec = mediana(lambda: subprocess.run([sys.executable, ruta], capture_output=True, check=True))
            fila = f"| {m} | {4 * m} | {len(fuente)} | {len(compilador.analizar_lexico(fuente))} | {lexico:.1f} | {comp:.1f} | {ejec:.1f} |"
            md.append(fila)
            print(fila)
    with open(os.path.join(AQUI, "resultados", "mediciones.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")


if __name__ == "__main__":
    os.makedirs(os.path.join(AQUI, "resultados"), exist_ok=True)
    if "--medir" in sys.argv:
        medir()
        sys.exit(0)
    md = ["# Resultados de las pruebas", ""]
    fallas = regresion(md) + programas(md)
    with open(os.path.join(AQUI, "resultados", "resultados.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print("TODAS LAS PRUEBAS PASAN" if fallas == 0 else f"{fallas} FALLAS")
    sys.exit(1 if fallas else 0)
