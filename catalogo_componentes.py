import copy

tiposValidos = {"resistencia","condensador","inductancia"}
componentes = {}

def add_nuevo_componente(identificador, tipo, valor):
    if identificador.strip() == "":
        raise ValueError("El identificador no puede estar vacío")
    elif identificador in componentes.keys():
        raise ValueError("El identificador del componente no puede repetirse")
    elif tipo not in tiposValidos:
        raise ValueError("El componente debe ser de tipo 'resistencia', 'condensador' o 'inductor'")

    try:
        valor = float(valor)
    except:
        raise TypeError("El valor debe ser un número")
    if valor <=0:
        raise ValueError("El valor debe ser mayor que cero")

    componentes[identificador] = {"tipo": tipo, "valor": valor}

def obtener_componente(identificador):
    if identificador not in componentes.keys():
        raise ValueError("El identificador no existe en la lista de componentes")
    return identificador, componentes[identificador]["tipo"], componentes[identificador]["valor"]

def acceder_componentes():
    return copy.deepcopy(componentes)

def componentes_tipo(tipo):
    if tipo not in tiposValidos:
        raise ValueError("El componente debe ser de tipo 'resistencia', 'condensador' o 'inductor'")

    lista = []
    for (clave, valor) in componentes.items():
        if valor["tipo"] == tipo:
            lista.append(clave)

    return lista

def resumen_componentes():
    contador = {}
    for (clave, valor) in componentes.items():
        contador[valor["tipo"]] = contador.get(valor["tipo"], 0) + 1

    return contador

def modificar_componente(identificador, valor):
    componentes[identificador]["valor"] = float(valor)

def eliminar_componentes(identificador):
    if identificador in componentes.keys():
        componentes.pop(identificador)

def retornar_componentes(tipo):
    identificadores = componentes_tipo(tipo)
    d = {}
    for identificador in identificadores:
        identificador, tipo, valor = obtener_componente(identificador)
        d.update({identificador: {"tipo": tipo, "valor": valor}})
    return d

def sustituir_componentes(tipo, datos):
    l = []
    for key in componentes.keys():
        if componentes[key]["tipo"] == tipo:
            l.append(key)
    for key in l:
        eliminar_componentes(key)
    componentes.update(datos)

def get_id():
    return componentes.keys()

if __name__ == "__main__":
    add_nuevo_componente("R1", "resistencia", 1)
    add_nuevo_componente("R2", "resistencia", 2)
    print(componentes)
    print(obtener_componente("R1"))
    print(acceder_componentes())
    print(componentes_tipo("resistencia"))
    print(resumen_componentes())