"""Módulo de apoyo que importan los programas generados.
Contiene los autómatas del Proyecto I, la conversión AFN -> AFD y la función validar.
Ejecutarlo directamente (python soporte_tc.py) muestra la tabla de subconjuntos."""

# Alfabeto del estacionamiento: T = ticket, P = pago, S = salida.
SIGMA = ["T", "P", "S"]

# AFD L1 = { T^a P^b S | a en {1,2}, b en {1,2,3} }   (qt = trampa)
AFD_L1 = {
    "inicial": "q0",
    "aceptacion": {"q6"},
    "delta": {
        ("q0", "T"): "q1", ("q0", "P"): "qt", ("q0", "S"): "qt",
        ("q1", "T"): "q2", ("q1", "P"): "q3", ("q1", "S"): "qt",
        ("q2", "T"): "qt", ("q2", "P"): "q3", ("q2", "S"): "qt",
        ("q3", "T"): "qt", ("q3", "P"): "q4", ("q3", "S"): "q6",
        ("q4", "T"): "qt", ("q4", "P"): "q5", ("q4", "S"): "q6",
        ("q5", "T"): "qt", ("q5", "P"): "qt", ("q5", "S"): "q6",
        ("q6", "T"): "qt", ("q6", "P"): "qt", ("q6", "S"): "qt",
        ("qt", "T"): "qt", ("qt", "P"): "qt", ("qt", "S"): "qt",
    },
}

# AFN L2 = { w | w contiene PS }   (pareja ausente = conjunto vacío)
AFN_L2 = {
    "inicial": "q0",
    "aceptacion": {"q2"},
    "delta": {
        ("q0", "T"): {"q0"}, ("q0", "P"): {"q0", "q1"}, ("q0", "S"): {"q0"},
        ("q1", "S"): {"q2"},
        ("q2", "T"): {"q2"}, ("q2", "P"): {"q2"}, ("q2", "S"): {"q2"},
    },
}


def paso(afd, estado, simbolo):
    return afd["delta"][(estado, simbolo)]


def ejecutar(afd, cadena):
    """Simulador del AFD (Proyecto I): un solo estado actual."""
    estado = afd["inicial"]
    for simbolo in cadena:
        estado = paso(afd, estado, simbolo)
    return estado in afd["aceptacion"]


def ejecutar_afn(afn, cadena):
    """Simulador del AFN (Proyecto I): conjunto de estados activos."""
    activos = {afn["inicial"]}
    for simbolo in cadena:
        activos = set().union(*(afn["delta"].get((q, simbolo), set()) for q in activos))
    return bool(activos & afn["aceptacion"])


def subconjuntos(afn, sigma=SIGMA):
    """Construcción por subconjuntos: cada estado del AFD es un conjunto de estados del AFN.
    Solo se generan los conjuntos alcanzables desde {inicial}; si aparece el vacío, es la trampa."""
    inicio = frozenset([afn["inicial"]])
    nombres = {inicio: "D0"}
    pendientes = [inicio]
    delta = {}
    while pendientes:
        actual = pendientes.pop(0)
        for s in sigma:
            destino = frozenset().union(*(afn["delta"].get((q, s), set()) for q in actual))
            if destino not in nombres:
                nombres[destino] = f"D{len(nombres)}"
                pendientes.append(destino)
            delta[(nombres[actual], s)] = nombres[destino]
    return {
        "inicial": "D0",
        "aceptacion": {n for c, n in nombres.items() if c & afn["aceptacion"]},
        "delta": delta,
        "conjuntos": {n: c for c, n in nombres.items()},
    }


AFD_L2 = subconjuntos(AFN_L2)   # se calcula con el algoritmo, no se escribe a mano
MODELOS = {"afd": AFD_L1, "afn": AFD_L2}


def validar(modelo, cadena):
    """Primero revisa el alfabeto; después recorre el AFD del modelo."""
    if any(c not in SIGMA for c in cadena):
        return "FUERA_DEL_ALFABETO"
    return "ACEPTA" if ejecutar(MODELOS[modelo], cadena) else "RECHAZA"


if __name__ == "__main__":
    texto = lambda c: "{" + ",".join(sorted(c)) + "}" if c else "∅"
    print("Estado  Conjunto      T    P    S    Final")
    for estado, conjunto in AFD_L2["conjuntos"].items():
        fila = [paso(AFD_L2, estado, s) for s in SIGMA]
        print(f"{estado:<7} {texto(conjunto):<13} " + "   ".join(fila)
              + f"   {'sí' if estado in AFD_L2['aceptacion'] else 'no'}")
