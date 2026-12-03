"""Código del notebook del Proyecto I, sin cambios en modelos ni simuladores.
Se conserva para comparar contra la versión integrada (ver pruebas.py)."""

# ----------------------------------------------------------------- AFD (notebook)
# L1 = { T P^n S | n >= 1 }
AFD = {
    "inicial": "q0",
    "aceptacion": {"q3"},
    "delta": {
        ("q0", "T"): "q1", ("q0", "P"): "qt", ("q0", "S"): "qt",
        ("q1", "T"): "qt", ("q1", "P"): "q2", ("q1", "S"): "qt",
        ("q2", "T"): "qt", ("q2", "P"): "q2", ("q2", "S"): "q3",
        ("q3", "T"): "qt", ("q3", "P"): "qt", ("q3", "S"): "qt",
        ("qt", "T"): "qt", ("qt", "P"): "qt", ("qt", "S"): "qt",
    }
}


# ejecutar cadena en el AFD
def ejecutar(AFD, cadena):
    estado = AFD["inicial"]
    for simbolo in cadena:
        estado = AFD["delta"][(estado, simbolo)]
    return estado in AFD["aceptacion"]


# traza del AFD
def traza_afd(AFD, cadena):
    estado = AFD["inicial"]
    print(f"inicio: {estado}")
    for simbolo in cadena:
        estado = AFD["delta"][(estado, simbolo)]
        print(f"- '{simbolo}': {estado}")
    print(f"final: {estado} | aceptada: {estado in AFD['aceptacion']}")


# ----------------------------------------------------------------- AFN (notebook)
# L2 = { w | w contiene "PS" }
AFN = {
    "inicial": "q0",
    "aceptacion": {"q2"},
    "delta": {
        ("q0", "T"): {"q0"},
        ("q0", "P"): {"q0", "q1"},
        ("q0", "S"): {"q0"},
        ("q1", "T"): {"q0"},
        ("q1", "P"): {"q0", "q1"},
        ("q1", "S"): {"q2"},
        ("q2", "T"): {"q2"},
        ("q2", "P"): {"q2"},
        ("q2", "S"): {"q2"},
    }
}


# ejecutar cadena en el AFN
def ejecutar_afn(AFN, cadena):
    activos = {AFN["inicial"]}
    for simbolo in cadena:
        nuevos = set()
        for estado in activos:
            nuevos |= AFN["delta"].get((estado, simbolo), set())
        activos = nuevos
    return bool(activos & AFN["aceptacion"])  # True o False


# traza del AFN
def traza_afn(AFN, cadena):
    activos = {AFN["inicial"]}
    print(f"inicio: {activos}")
    for simbolo in cadena:
        nuevos = set()
        for estado in activos:
            nuevos |= AFN["delta"].get((estado, simbolo), set())
        activos = nuevos
        print(f"tras '{simbolo}': {activos}")
    print(f"final: {activos} | aceptada: {bool(activos & AFN['aceptacion'])}")


# ------------------------------------------------ validación de símbolos fuera de Σ
Sigma = {"T", "P", "S"}


def hay_error(cadena):
    for i, simbolo in enumerate(cadena):
        if simbolo not in Sigma:
            print(f"Error: símbolo '{simbolo}' en posición {i} fuera de Σ")
            return True
    return False


# ------------------------------------------------ casos del notebook (sin cambios)
casos_afd = [
    ("TPS", "Aceptar"), ("TPPS", "Aceptar"), ("TPPPS", "Aceptar"),
    ("TPPPPPS", "Aceptar"), ("TPPPS", "Aceptar"),
    ("TP", "Rechazar"), ("TS", "Rechazar"), ("PS", "Rechazar"),
    ("TTPS", "Rechazar"), ("TPSS", "Rechazar"), ("", "Rechazar"),
    ("TPX", "Error"),
]

casos_afn = [
    ("PS", "Aceptar"), ("TPS", "Aceptar"), ("TPST", "Aceptar"),
    ("TPPS", "Aceptar"), ("PPTPS", "Aceptar"),
    ("TTT", "Rechazar"), ("PPP", "Rechazar"), ("TSP", "Rechazar"),
    ("STP", "Rechazar"), ("TSTS", "Rechazar"), ("", "Rechazar"),
    ("TPx", "Error"),
]


def demo_casos():
    for nombre, casos, sim, modelo in (("AFD", casos_afd, ejecutar, AFD),
                                       ("AFN", casos_afn, ejecutar_afn, AFN)):
        print(f"=== PRUEBAS DEL {nombre} ===")
        for cadena, esperado in casos:
            if hay_error(cadena):
                obtenido = "Error"
            else:
                obtenido = "Aceptar" if sim(modelo, cadena) else "Rechazar"
            marca = "OK" if obtenido == esperado else "FALLO"
            print(f"{repr(cadena):<10} esperado: {esperado:<9} obtenido: {obtenido:<9} {marca}")


if __name__ == "__main__":
    demo_casos()
