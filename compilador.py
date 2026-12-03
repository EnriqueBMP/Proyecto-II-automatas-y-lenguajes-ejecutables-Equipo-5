"""Mini-compilador TC: traduce un programa .tc a un programa Python.
Uso:  python compilador.py ejemplos/demo.tc -o salida.py [--tokens] [--ast] [--simbolos] [--traza]
Etapas: léxico -> sintáctico (AST) -> semántico -> generación de código."""

import argparse
import os
import shutil
import sys
from dataclasses import dataclass

from soporte_tc import paso


class ErrorCompilacion(Exception):
    def __init__(self, etapa, linea, col, motivo):
        super().__init__(f"Error {etapa} (línea {linea}, columna {col}): {motivo}")
        self.linea, self.col = linea, col


# =====================================================================  1. LÉXICO
# IDENT y NUM se reconocen recorriendo tablas de transición (AFD) sobre clases de caracteres.
CLASES = ["letra", "digito", "_", "otro"]
AFD_IDENT = {"inicial": "i0", "aceptacion": {"i1"}, "delta": {
    **{("i0", c): "X" for c in CLASES}, ("i0", "letra"): "i1",
    **{("i1", c): "i1" for c in CLASES}, ("i1", "otro"): "X",
    **{("X", c): "X" for c in CLASES}}}
AFD_NUM = {"inicial": "n0", "aceptacion": {"n1"}, "delta": {
    **{("n0", c): "X" for c in CLASES}, ("n0", "digito"): "n1",
    **{("n1", c): "X" for c in CLASES}, ("n1", "digito"): "n1",
    **{("X", c): "X" for c in CLASES}}}

RESERVADAS = {"let": "LET", "mostrar": "MOSTRAR", "validar": "VALIDAR", "afd": "AFD", "afn": "AFN"}
SIMBOLOS = {"=": "IGUAL", "+": "MAS", "-": "MENOS", "*": "POR", "(": "PAR_IZQ", ")": "PAR_DER", ";": "PUNTO_COMA"}
ESCAPES = {'"': '"', "\\": "\\", "n": "\n", "t": "\t", "r": "\r"}


@dataclass
class Token:
    tipo: str
    lexema: str
    linea: int
    col: int
    valor: object = None


def clase(c):
    if "a" <= c <= "z" or "A" <= c <= "Z":
        return "letra"
    if "0" <= c <= "9":
        return "digito"
    return "_" if c == "_" else "otro"


def recorrer(afd, fuente, i):
    """Lexema más largo: avanza por la tabla hasta caer en la trampa X."""
    estado, fin = afd["inicial"], i
    while i < len(fuente):
        estado = paso(afd, estado, clase(fuente[i]))
        if estado == "X":
            break
        i += 1
        if estado in afd["aceptacion"]:
            fin = i
    return fin


def analizar_lexico(fuente):
    tokens, i, linea, inicio_linea = [], 0, 1, 0
    while True:
        while i < len(fuente) and fuente[i] in " \t\r\n":
            if fuente[i] == "\n":
                linea, inicio_linea = linea + 1, i + 1
            i += 1
        col = i - inicio_linea + 1
        if i == len(fuente):
            tokens.append(Token("EOF", "", linea, col))
            return tokens
        c = fuente[i]
        if clase(c) == "letra":
            fin = recorrer(AFD_IDENT, fuente, i)
            palabra = fuente[i:fin]                      # la palabra completa decide si es reservada
            tokens.append(Token(RESERVADAS.get(palabra, "IDENT"), palabra, linea, col))
        elif clase(c) == "digito":
            fin = recorrer(AFD_NUM, fuente, i)
            tokens.append(Token("NUM", fuente[i:fin], linea, col, int(fuente[i:fin], 10)))
        elif c in SIMBOLOS:
            fin = i + 1
            tokens.append(Token(SIMBOLOS[c], c, linea, col))
        elif c == '"':
            fin, texto = leer_cadena(fuente, i, linea, inicio_linea)
            tokens.append(Token("CADENA", fuente[i:fin], linea, col, texto))
        else:
            raise ErrorCompilacion("léxico", linea, col, f"carácter no permitido {c!r}")
        i = fin


def leer_cadena(fuente, i, linea, inicio_linea):
    """Recorre la cadena carácter por carácter interpretando los escapes."""
    texto, j = [], i + 1
    while True:
        if j == len(fuente) or fuente[j] == "\n":
            raise ErrorCompilacion("léxico", linea, i - inicio_linea + 1, "cadena sin comilla de cierre")
        c = fuente[j]
        if c == '"':
            return j + 1, "".join(texto)
        if c == "\\":
            sig = fuente[j + 1] if j + 1 < len(fuente) else ""
            if sig not in ESCAPES:
                raise ErrorCompilacion("léxico", linea, j - inicio_linea + 1, f"escape no válido '\\{sig}'")
            texto.append(ESCAPES[sig])
            j += 2
            continue
        if not c.isprintable():
            raise ErrorCompilacion("léxico", linea, j - inicio_linea + 1, f"carácter no imprimible {c!r} en la cadena")
        texto.append(c)
        j += 1


# =====================================================================  2. SINTÁCTICO + AST
@dataclass
class Programa:
    sentencias: list


@dataclass
class Num:
    valor: int
    linea: int
    col: int


@dataclass
class Var:
    nombre: str
    linea: int
    col: int


@dataclass
class BinOp:
    op: str
    izq: object
    der: object
    linea: int
    col: int


@dataclass
class Let:
    nombre: str
    expr: object
    linea: int
    col: int


@dataclass
class Mostrar:
    expr: object
    linea: int
    col: int


@dataclass
class Validar:
    modelo: str
    cadena: str
    lexema: str
    linea: int
    col: int


MAX_ANIDAMIENTO = 150   # límite de la implementación (pila de Python y paréntesis del código generado)


def profundidad(n):
    return 1 + max(profundidad(n.izq), profundidad(n.der)) if isinstance(n, BinOp) else 0


class Parser:
    """Descendente recursivo: una función por cada regla de la gramática.
    La pila de llamadas guarda los paréntesis abiertos, como la pila de un autómata de pila."""

    def __init__(self, tokens):
        self.tokens, self.k, self.traza, self.nivel = tokens, 0, [], 0

    def actual(self):
        return self.tokens[self.k]

    def error(self, esperado):
        t = self.actual()
        encontrado = "el fin de la entrada" if t.tipo == "EOF" else f"'{t.lexema}'"
        raise ErrorCompilacion("sintáctico", t.linea, t.col, f"se esperaba {esperado} y se encontró {encontrado}")

    def consumir(self, tipo, esperado):
        if self.actual().tipo != tipo:
            self.error(esperado)
        self.k += 1
        return self.tokens[self.k - 1]

    def programa(self):
        sentencias = []
        while self.actual().tipo != "EOF":                   # consume la entrada completa
            sentencias.append(self.sentencia())
        return Programa(sentencias)

    def sentencia(self):
        t = self.actual()
        if t.tipo == "LET":
            self.k += 1
            nombre = self.consumir("IDENT", "un identificador")
            self.consumir("IGUAL", "'='")
            expr = self.expresion()
            self.consumir("PUNTO_COMA", "';'")
            return Let(nombre.lexema, expr, nombre.linea, nombre.col)
        if t.tipo == "MOSTRAR":
            self.k += 1
            self.consumir("PAR_IZQ", "'('")
            expr = self.expresion()
            self.consumir("PAR_DER", "')'")
            self.consumir("PUNTO_COMA", "';'")
            return Mostrar(expr, t.linea, t.col)
        if t.tipo == "VALIDAR":
            self.k += 1
            if self.actual().tipo not in ("AFD", "AFN"):
                self.error("'afd' o 'afn'")
            modelo = self.tokens[self.k].lexema
            self.k += 1
            cad = self.consumir("CADENA", "una cadena")
            self.consumir("PUNTO_COMA", "';'")
            return Validar(modelo, cad.valor, cad.lexema, t.linea, t.col)
        self.error("'let', 'mostrar' o 'validar'")

    def entrar(self, regla):
        self.traza.append("  " * self.nivel + f"-> {regla}  [{self.actual().lexema or 'EOF'}]")
        self.nivel += 1

    def salir(self, regla, nodo):
        self.nivel -= 1
        self.traza.append("  " * self.nivel + f"<- {regla}  = {infija(nodo)}")
        return nodo

    def expresion(self):
        self.entrar("expresion")
        nodo = self.termino()
        while self.actual().tipo in ("MAS", "MENOS"):    # el ciclo agrupa a la izquierda: (8-3)-1
            op = self.actual()
            self.k += 1
            nodo = self.binop(op, nodo, self.termino())
        return self.salir("expresion", nodo)

    def termino(self):
        self.entrar("termino")
        nodo = self.factor()
        while self.actual().tipo == "POR":
            op = self.actual()
            self.k += 1
            nodo = self.binop(op, nodo, self.factor())
        return self.salir("termino", nodo)

    def factor(self):
        self.entrar("factor")
        t = self.actual()
        if t.tipo == "NUM":
            self.k += 1
            nodo = Num(t.valor, t.linea, t.col)
        elif t.tipo == "IDENT":
            self.k += 1
            nodo = Var(t.lexema, t.linea, t.col)
        elif t.tipo == "PAR_IZQ":
            if self.nivel > 3 * MAX_ANIDAMIENTO:
                raise ErrorCompilacion("sintáctico", t.linea, t.col, "demasiados paréntesis anidados (límite de la implementación)")
            self.k += 1
            nodo = self.expresion()                          # apilar: se abre un paréntesis
            self.consumir("PAR_DER", f"')' para cerrar el '(' de la línea {t.linea}, columna {t.col}")
        else:
            self.error("un número, un identificador o '('")
        return self.salir("factor", nodo)

    def binop(self, op, izq, der):
        nodo = BinOp(op.lexema, izq, der, op.linea, op.col)
        if profundidad(nodo) > MAX_ANIDAMIENTO:
            raise ErrorCompilacion("sintáctico", op.linea, op.col, "expresión demasiado anidada (límite de la implementación)")
        return nodo


def infija(n):
    if isinstance(n, BinOp):
        return f"({infija(n.izq)} {n.op} {infija(n.der)})"
    return str(n.valor) if isinstance(n, Num) else n.nombre


def ast_texto(n, sangria=""):
    """AST como árbol de texto con la posición de cada nodo."""
    pos = f"  @{n.linea}:{n.col}" if hasattr(n, "linea") else ""
    if isinstance(n, Programa):
        return "Programa\n" + "".join(ast_texto(s, "  ") for s in n.sentencias)
    if isinstance(n, Let):
        return f"{sangria}Let {n.nombre}{pos}\n" + ast_texto(n.expr, sangria + "  ")
    if isinstance(n, Mostrar):
        return f"{sangria}Mostrar{pos}\n" + ast_texto(n.expr, sangria + "  ")
    if isinstance(n, Validar):
        return f"{sangria}Validar {n.modelo} {n.lexema}{pos}\n"
    if isinstance(n, BinOp):
        return f"{sangria}BinOp {n.op}{pos}\n" + ast_texto(n.izq, sangria + "  ") + ast_texto(n.der, sangria + "  ")
    if isinstance(n, Num):
        return f"{sangria}Num {n.valor}{pos}\n"
    return f"{sangria}Var {n.nombre}{pos}\n"


# =====================================================================  3. SEMÁNTICO
def variables(expr):
    if isinstance(expr, BinOp):
        return variables(expr.izq) + variables(expr.der)
    return [expr] if isinstance(expr, Var) else []


def analizar_semantica(programa):
    """Tabla de símbolos: una variable debe declararse antes de usarse y una sola vez."""
    tabla = {}
    for s in programa.sentencias:
        if isinstance(s, Validar):
            continue
        for v in variables(s.expr):                          # la expresión se revisa antes de declarar
            if v.nombre not in tabla:
                raise ErrorCompilacion("semántico", v.linea, v.col, f"la variable '{v.nombre}' no ha sido declarada")
        if isinstance(s, Let):
            if s.nombre in tabla:
                previa = tabla[s.nombre]
                raise ErrorCompilacion("semántico", s.linea, s.col,
                                       f"redeclaración de '{s.nombre}' (declarada en línea {previa[0]}, columna {previa[1]})")
            tabla[s.nombre] = (s.linea, s.col)
    return tabla


# =====================================================================  4. GENERACIÓN
def expr_python(n):
    """Un paréntesis por operación conserva la agrupación; prefijo v_ evita choques con Python."""
    if isinstance(n, BinOp):
        return f"({expr_python(n.izq)} {n.op} {expr_python(n.der)})"
    return str(n.valor) if isinstance(n, Num) else "v_" + n.nombre


def generar(programa):
    lineas = ["# Generado por compilador.py. Requiere soporte_tc.py en la misma carpeta.",
              "from soporte_tc import validar", ""]
    for s in programa.sentencias:
        if isinstance(s, Let):
            lineas.append(f"v_{s.nombre} = {expr_python(s.expr)}")
        elif isinstance(s, Mostrar):
            lineas.append(f"print({expr_python(s.expr)})")
        else:
            lineas.append(f"print(validar({s.modelo!r}, {s.cadena!r}))")
    return "\n".join(lineas) + "\n"


def compilar(fuente):
    tokens = analizar_lexico(fuente)
    parser = Parser(tokens)
    programa = parser.programa()
    tabla = analizar_semantica(programa)
    return tokens, programa, tabla, generar(programa), parser.traza


# =====================================================================  programa principal
def main():
    ap = argparse.ArgumentParser(description="Compila un programa .tc a Python.")
    ap.add_argument("fuente")
    ap.add_argument("-o", "--salida", default="salida.py")
    for opcion in ("tokens", "ast", "simbolos", "traza"):
        ap.add_argument("--" + opcion, action="store_true")
    args = ap.parse_args()

    with open(args.fuente, encoding="utf-8") as f:
        fuente = f.read()
    try:
        tokens, programa, tabla, codigo, traza = compilar(fuente)
    except ErrorCompilacion as e:
        renglon = fuente.split("\n")[e.linea - 1].replace("\t", " ")
        print(f"{e}\n  {renglon}\n  {' ' * (e.col - 1)}^", file=sys.stderr)
        if os.path.exists(args.salida):                      # no dejar un archivo final utilizable
            os.remove(args.salida)
        sys.exit(1)

    if args.tokens:
        for t in tokens:
            print(f"{t.tipo:<11} {t.lexema!r:<12} línea {t.linea}, col {t.col}")
    if args.ast:
        print(ast_texto(programa))
    if args.simbolos:
        for nombre, (linea, col) in tabla.items():
            print(f"{nombre:<12} entero   declarada en {linea}:{col}   en Python: v_{nombre}")
    if args.traza:
        print("\n".join(traza))

    with open(args.salida, "w", encoding="utf-8") as f:
        f.write(codigo)
    carpeta = os.path.dirname(os.path.abspath(args.salida))
    aqui = os.path.dirname(os.path.abspath(__file__))
    if carpeta != aqui:                                      # el programa generado necesita soporte_tc.py a su lado
        shutil.copy(os.path.join(aqui, "soporte_tc.py"), carpeta)
    print(f"Compilado: {args.fuente} -> {args.salida}", file=sys.stderr)


if __name__ == "__main__":
    main()
