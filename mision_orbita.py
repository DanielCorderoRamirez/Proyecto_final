# Archivo: mision_orbita.py
# Curso: SOFT-01 Principios de Programación 1 - SCP0
# Estudiante: Daniel Cordero Ramírez
# Fecha: 05/12/2026 | Versión: 5.0
# Descripción: Simulador integrado de exploración espacial.

DESTINOS = (("Luna", 3, 3, 30), ("Marte", 5, 5, 60), ("Europa", 7, 7, 90))
COMBUSTIBLE_DIA = 8
OXIGENO_PERSONA_DIA = 2
ENERGIA_DIA = 5
PROVISIONES_PERSONA_DIA = 1
RESERVA_COMBUSTIBLE = 10
RESERVA_OXIGENO = 5
RESERVA_ENERGIA = 10
RESERVA_PROVISIONES = 3
ACTIVIDADES = (("Analizar terreno", 8, 0, 10), ("Recolectar muestra", 12, 2, 20), ("Realizar observación", 5, 0, 8))
MARGEN_MINIMO = 10
ENERGIA_MINIMA_ACTIVIDAD = 5


def leer_entero(mensaje, minimo):
    """Lee un entero. Parámetros: mensaje (str), minimo (int). Retorna int."""
    valor = input(mensaje)
    while not valor.isdecimal() or int(valor) < minimo:
        print("Ingrese un entero válido.")
        valor = input(mensaje)
    return int(valor)


def buscar_destino(nombre):
    """Busca nombre (str) secuencialmente. Retorna tuple o None."""
    for destino in DESTINOS:
        if destino[0].lower() == nombre.lower():
            return destino
    return None


def consultar_destinos():
    """Muestra la colección de destinos. Retorna None."""
    for destino in DESTINOS:
        print(destino[0], "Ida:", destino[1], "Regreso:", destino[2], "Valor científico:", destino[3])


def seleccionar_destino():
    """Lee una opción numérica y retorna la tupla del destino."""
    for indice in range(len(DESTINOS)):
        print(indice + 1, DESTINOS[indice][0])
    opcion = leer_entero("Destino: ", 1)
    while opcion > len(DESTINOS):
        print("Opción inválida.")
        opcion = leer_entero("Destino: ", 1)
    return DESTINOS[opcion - 1]


def calcular_combustible(diasIda, diasRegreso):
    """Recibe dos enteros de duración. Retorna ida, regreso, reserva y total."""
    ida = diasIda * COMBUSTIBLE_DIA
    regreso = diasRegreso * COMBUSTIBLE_DIA
    total = ida + regreso + RESERVA_COMBUSTIBLE
    return ida, regreso, RESERVA_COMBUSTIBLE, total


def calcular_recursos_requeridos(tripulantes, diasIda):
    """Recibe tripulantes y días de ida (int). Retorna diccionario de recursos."""
    return {"oxigeno": diasIda * tripulantes * OXIGENO_PERSONA_DIA + RESERVA_OXIGENO,
            "energia": diasIda * ENERGIA_DIA + RESERVA_ENERGIA,
            "provisiones": diasIda * tripulantes * PROVISIONES_PERSONA_DIA + RESERVA_PROVISIONES}


def verificar_recursos_tripulacion(mision):
    """Comprueba oxígeno y provisiones de mision (dict). Retorna bool."""
    if (mision["oxigeno"] >= mision["requeridos"]["oxigeno"] and
            mision["provisiones"] >= mision["requeridos"]["provisiones"]):
        return True
    else:
        return False


def clasificar_riesgo(mision):
    """Evalúa márgenes en unidades de mision (dict). Retorna str."""
    riesgo = "Bajo"
    for recurso in ("combustible", "oxigeno", "energia", "provisiones"):
        margen = mision[recurso] - mision["requeridos"][recurso]
        if margen < 0:
            return "Crítico"
        if margen < MARGEN_MINIMO:
            riesgo = "Moderado"
    return riesgo

def preparar_mision():
    """Solicita datos iniciales. Sin parámetros. Retorna dict."""
    nombre = input("Nombre de misión: ")
    tripulantes = leer_entero("Tripulantes: ", 1)
    destino = seleccionar_destino()
    mision = {"nombre": nombre, "tripulantes": tripulantes, "destino": destino,
              "combustibleIda": 0,
              "combustibleRegreso": 0,
              "requeridos": calcular_recursos_requeridos(tripulantes, destino[1]),
              "diasTranscurridos": 0, "puntos": [], "muestras": 0,
              "estado": "Preparada", "supervivencia": 0, "criticos": [],
              "bitacora": ["Misión creada."], "resultado": "Pendiente", "combustibleEstimadoRegreso": None,
              "diasPorRecurso": (), "regresoEvaluado": False}
    ida, regreso, reserva, total = calcular_combustible(destino[1], destino[2])
    mision["combustibleIda"] = ida
    mision["combustibleRegreso"] = regreso
    mision["requeridos"]["combustible"] = total
    for recurso in ("combustible", "oxigeno", "energia", "provisiones"):
        mision[recurso] = leer_entero(recurso + ": ", 0)
    return mision


def verificar_combustible(mision):
    """Recibe mision (dict). Retorna bool según el combustible total requerido."""
    if mision["combustible"] >= mision["requeridos"]["combustible"]:
        return True
    else:
        return False


def autorizar_lanzamiento(mision):
    """Evalúa mision (dict) y actualiza estado. Retorna bool."""
    autorizado = (verificar_combustible(mision) and
                  mision["energia"] >= mision["requeridos"]["energia"] and
                  verificar_recursos_tripulacion(mision))
    if autorizado:
        mision["estado"] = "Autorizada"
        mensaje = "Lanzamiento autorizado."
    else:
        mensaje = "Lanzamiento no autorizado."
    print(mensaje, "Riesgo:", clasificar_riesgo(mision))
    print("Recursos requeridos:", mision["requeridos"])
    mision["bitacora"].append(mensaje)
    return autorizado


def simular_viaje(mision):
    """Simula ida de mision (dict) día a día. Retorna bool de llegada."""
    consumo = {"combustible": COMBUSTIBLE_DIA, "oxigeno": mision["tripulantes"] * OXIGENO_PERSONA_DIA,
               "energia": ENERGIA_DIA, "provisiones": mision["tripulantes"] * PROVISIONES_PERSONA_DIA}
    # Una avería opcional permite probar la interrupción del viaje.
    perdida = leer_entero("Pérdida de combustible durante la ida (0 sin avería): ", 0)
    if perdida > mision["combustible"]:
        perdida = mision["combustible"]
    mision["combustible"] -= perdida
    if perdida > 0:
        mision["bitacora"].append("Pérdida de combustible en ida: " + str(perdida))
    posible = True
    while mision["diasTranscurridos"] < mision["destino"][1] and posible:
        for recurso in consumo:
            if mision[recurso] < consumo[recurso]:
                posible = False
                print("Recurso insuficiente:", recurso)
        if posible:
            for recurso in consumo:
                mision[recurso] -= consumo[recurso]
            mision["diasTranscurridos"] += 1
            mensaje = "Día " + str(mision["diasTranscurridos"]) + " completado."
            print(mensaje)
            for recurso in consumo:
                print(recurso, "restante:", mision[recurso], "unidades")
            mision["bitacora"].append(mensaje)
    if posible:
        mision["estado"] = "Llegada"
        mensaje = mision["destino"][0] + " alcanzado."
    else:
        mision["estado"] = "Finalizada"
        mision["resultado"] = "Misión fallida"
        mensaje = "Misión fallida"
    print(mensaje)
    mision["bitacora"].append(mensaje)
    return posible


def ejecutar_exploracion(mision):
    """Ejecuta actividades de mision (dict). Retorna lista de puntuaciones."""
    limite = leer_entero("Máximo de actividades a intentar: ", 1)
    intentos = 0
    activa = True
    while activa and intentos < limite and mision["energia"] >= ENERGIA_MINIMA_ACTIVIDAD:
        print("1. Analizar terreno  2. Recolectar muestra  3. Observación  4. Finalizar")
        opcion = leer_entero("Actividad: ", 1)
        if opcion == 4:
            activa = False
        elif opcion <= 3:
            intentos += 1
            actividad = ACTIVIDADES[opcion - 1]
            if mision["energia"] >= actividad[1] and mision["provisiones"] >= actividad[2]:
                mision["energia"] -= actividad[1]
                mision["provisiones"] -= actividad[2]
                mision["puntos"].append(actividad[3])
                if opcion == 2:
                    mision["muestras"] += 1
                print(actividad[0], "realizada.")
                mision["bitacora"].append(actividad[0] + " realizada.")
                if opcion == 2:
                    mision["bitacora"].append("Muestra recolectada.")
            else:
                print("Recursos insuficientes.")
        else:
            print("Opción inválida.")
    perdida = leer_entero("Pérdida de combustible en destino (0 sin avería): ", 0)
    if perdida > mision["combustible"]:
        perdida = mision["combustible"]
    mision["combustible"] -= perdida
    mision["bitacora"].append("Exploración finalizada. Pérdida: " + str(perdida))
    mision["estado"] = "Exploración finalizada"
    return mision["puntos"]


def calcular_supervivencia(tripulantes, oxigeno, provisiones, energia):
    """Estima supervivencia. Cuatro parámetros int. Retorna tuple (int, list)."""
    dias = (oxigeno // (tripulantes * OXIGENO_PERSONA_DIA), provisiones // tripulantes, energia // ENERGIA_DIA)
    nombres = ("Oxígeno", "Provisiones", "Energía")
    menor = dias[0]
    for valor in dias:
        if valor < menor:
            menor = valor
    criticos = []
    for indice in range(len(dias)):
        if dias[indice] == menor:
            criticos.append(nombres[indice])
    return dias, menor, criticos


def verificar_regreso(mision):
    """Evalúa combustible de regreso de mision (dict). Retorna bool."""
    diferencia = mision["combustible"] - mision["combustibleRegreso"]
    print("Combustible disponible:", mision["combustible"], "Requerido:", mision["combustibleRegreso"])
    mision["regresoEvaluado"] = True
    if diferencia >= 0:
        print("REGRESO POSIBLE. Combustible después del regreso:", diferencia, "unidades")
        mision["bitacora"].append("Combustible de regreso verificado.")
        mision["estado"] = "Regreso posible"
        mision["combustibleEstimadoRegreso"] = diferencia
        if len(mision["puntos"]) > 0:
            mision["resultado"] = "Misión exitosa"
        else:
            mision["resultado"] = "Misión sin exploración"
        posible = True
    else:
        print("REGRESO NO POSIBLE. Tripulación varada.")
        mision["bitacora"].append("Combustible de regreso insuficiente.")
        mision["bitacora"].append("Tripulación varada.")
        datos = calcular_supervivencia(mision["tripulantes"], mision["oxigeno"],
                                      mision["provisiones"], mision["energia"])
        mision["diasPorRecurso"] = datos[0]
        mision["supervivencia"] = datos[1]
        mision["criticos"] = datos[2]
        print("Supervivencia:", mision["supervivencia"], "días. Recursos críticos:", mision["criticos"])
        mision["bitacora"].append("Supervivencia estimada: " + str(mision["supervivencia"]) + " días.")
        mision["estado"] = "Tripulación varada"
        mision["combustibleEstimadoRegreso"] = None
        # La consigna no define el caso de llegada sin actividades y sin regreso.
        # Se clasifica provisionalmente como parcialmente exitosa por haber llegado.
        mision["resultado"] = "Misión parcialmente exitosa"
        posible = False
    mision["bitacora"].append(mision["resultado"])
    print(mision["resultado"])
    return posible


def ordenar_puntuaciones(puntos, ascendente):
    """Ordena copia de puntos (list) según ascendente (bool). Retorna list."""
    copia = puntos[:]
    for pasada in range(len(copia)):
        for indice in range(len(copia) - 1 - pasada):
            if (ascendente and copia[indice] > copia[indice + 1]) or (not ascendente and copia[indice] < copia[indice + 1]):
                auxiliar = copia[indice]
                copia[indice] = copia[indice + 1]
                copia[indice + 1] = auxiliar
    return copia


def mostrar_resultados_cientificos(mision):
    """Muestra resumen y estadísticas de mision (dict). Retorna None."""
    puntos = mision["puntos"]
    total = 0
    for valor in puntos:
        total += valor
    print("Puntuaciones:", puntos)
    print("Total de puntos:", total, "Actividades:", len(puntos))
    if len(puntos) > 0:
        orden = ordenar_puntuaciones(puntos, True)
        print("Promedio:", total / len(puntos), "Menor:", orden[0], "Mayor:", orden[-1])
        opcion = leer_entero("1 Ascendente / 2 Descendente: ", 1)
        while opcion > 2:
            opcion = leer_entero("1 Ascendente / 2 Descendente: ", 1)
        print("Puntuaciones ordenadas:", ordenar_puntuaciones(puntos, opcion == 1))
    else:
        print("Sin actividades científicas.")


def mostrar_estado_mision(mision):
    """Consulta mision (dict o None). Retorna None."""
    if mision is None:
        print("Prepare una misión primero.")
    else:
        for clave in ("nombre", "destino", "tripulantes", "diasTranscurridos", "combustible", "oxigeno", "energia", "provisiones", "estado"):
            print(clave, ":", mision[clave])


def mostrar_bitacora(mision):
    """Muestra eventos de mision (dict). Retorna None."""
    if len(mision["bitacora"]) == 0:
        print("Bitácora vacía.")
    else:
        for evento in mision["bitacora"]:
            print(evento)


def mostrar_resumen_final(mision):
    """Presenta resultados almacenados de mision (dict). Retorna None."""
    mostrar_estado_mision(mision)
    print("Duración prevista de ida:", mision["destino"][1], "días")
    print("Duración prevista de regreso:", mision["destino"][2], "días")
    print("Días completados:", mision["diasTranscurridos"])
    print("Combustible requerido para regresar:", mision["combustibleRegreso"], "unidades")
    print("Diferencia de combustible:", mision["combustible"] - mision["combustibleRegreso"], "unidades")
    total = 0
    for puntos in mision["puntos"]:
        total += puntos
    print("Actividades:", len(mision["puntos"]), "Muestras:", mision["muestras"], "Puntos:", total)
    if mision["regresoEvaluado"]:
        if mision["estado"] == "Tripulación varada":
            print("REGRESO NO POSIBLE")
            print("Supervivencia:", mision["supervivencia"], "días. Recursos críticos:", mision["criticos"])
        else:
            print("REGRESO POSIBLE. Combustible estimado:", mision["combustibleEstimadoRegreso"], "unidades")
    else:
        print("Regreso pendiente de evaluación.")
    print("Resultado:", mision["resultado"])


def main():
    """Coordina el menú. Sin parámetros. Retorna None."""
    mision = None
    opcion = 0
    while opcion != 9:
        print("\n1 Preparar | 2 Estado | 3 Autorizar | 4 Viajar | 5 Explorar | 6 Regreso | 7 Bitácora | 8 Resultados | 9 Salir | 10 Destinos | 11 Buscar destino | 12 Resumen final")
        opcion = leer_entero("Opción: ", 0)
        if opcion == 1:
            mision = preparar_mision()
        elif opcion == 9:
            print("Programa finalizado.")
        elif opcion == 10:
            consultar_destinos()
        elif opcion == 11:
            destino = buscar_destino(input("Buscar destino: "))
            if destino is not None:
                print(destino)
            else:
                print("Destino no registrado.")
        elif opcion < 2 or opcion > 12:
            print("Opción inválida.")
        elif mision is None:
            print("Prepare una misión primero.")
        elif opcion == 2:
            mostrar_estado_mision(mision)
        elif opcion == 8:
            mostrar_resultados_cientificos(mision)
        elif opcion == 12:
            mostrar_resumen_final(mision)
        elif opcion == 3 and mision["estado"] == "Preparada":
            autorizar_lanzamiento(mision)
        elif opcion == 4 and mision["estado"] == "Autorizada":
            llegada = simular_viaje(mision)
            if not llegada:
                mostrar_resumen_final(mision)
        elif opcion == 5 and mision["estado"] == "Llegada":
            ejecutar_exploracion(mision)
            verificar_regreso(mision)
            mostrar_resumen_final(mision)
        elif opcion == 6 and mision["estado"] in ("Llegada", "Exploración finalizada"):
            verificar_regreso(mision)
            mostrar_resumen_final(mision)
        elif opcion == 7:
            mostrar_bitacora(mision)
        else:
            print("Operación no permitida en el estado actual.")


if __name__ == "__main__":
    main()
