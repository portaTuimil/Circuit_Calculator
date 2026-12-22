from calculos import *

tipos = ["resistencia", "condensador", "inductancia", "impedancia equivalente"]
unidades =["ohmios", "faradios", "henrios", ""]

class Impedancia:
    __contador = 0
    def __init__(self, identificador, impedancia, tipo="impedancia equivalente", valor_nominal=None, unidad="", frecuencia=0):
        if isinstance(identificador, str):
            self.__identificador = identificador
        else:
            raise TypeError("El identificador debe ser una cadena de texto.")
        if isinstance(impedancia, (int, float, complex)):
            self.__impedancia = impedancia
        else:
            raise TypeError("La impedancia debe ser un valor numérico.")
        if not tipo in tipos:
            raise ValueError("El tipo de impedancia debe ser resistencia, condensador, inductancia o impedancia equivalente")
        else:
            self.__tipo = tipo

        if not unidad in unidades:
            raise ValueError("La unidad debe ser ohmios, faradios o henrios.")
        else:
            self.__unidad = unidad

        if isinstance(valor_nominal, (int, float)) or valor_nominal is None:
            self.__valor_nominal = valor_nominal
        else:
            raise TypeError("El valor nominal debe ser un valor numérico.")
        if isinstance(frecuencia, (int, float)) and frecuencia >= 0:
            self.__frecuencia = frecuencia

    @property
    def identificador(self):
        return self.__identificador
    @property
    def tipo(self):
        return self.__tipo
    @property
    def valor_nominal(self):
        return self.__valor_nominal
    @property
    def unidad(self):
        index = unidades.index(self.__unidad)
        match index:
            case 0:
                return "Ω"
            case 1:
                return "F"
            case 2:
                return "H"
            case _:
                return None
    @property
    def frecuencia(self):
        return self.__frecuencia
    @property
    def real(self):
        return self.__impedancia.real
    @property
    def imaginaria(self):
        return self.__impedancia.imag
    @property
    def modulo(self):
        return abs(self.__impedancia)
    @property
    def angulo(self):
        return cmath.phase(self.__impedancia)
    @property
    def valor(self):
        return self.__impedancia

    def __sub__(self, other):
        if isinstance(other, Impedancia):
            Impedancia.__contador +=1
            return Impedancia(f"Resistencia_Equivalente{Impedancia.__contador}",asociar_serie(self.__impedancia, other.__impedancia), tipo="impedancia equivalente")
        raise TypeError("Ambos elementos deben ser una impedancia.")
    def __or__(self, other):
        if isinstance(other, Impedancia):
            Impedancia.__contador +=1
            return Impedancia(f"Resistencia_Equivalente{Impedancia.__contador}",asociar_paralelo(self.__impedancia, other.__impedancia), tipo="impedancia equivalente")
        raise TypeError("Ambos elementos deben ser una impedancia.")

    def calcular_intensidad(self, tension):
        return calcular_intensidad(tension,self.__impedancia)

    def calcular_tension(self, intensidad):
        return calcular_tension(intensidad,self.__impedancia)

    @property
    def impedancia(self):
        return f"{round(self.real, 3)} + {round(self.imaginaria,3)}j Ω"


class Resistencia(Impedancia):
    def __init__(self, identificador, impedancia):
        super().__init__(identificador, complex(impedancia), tipo= "resistencia", unidad="ohmios", valor_nominal=impedancia)

class Condensador(Impedancia):
    def __init__(self, identificador, capacidad, frecuencia):
        super().__init__(identificador, impedancia_condensador(capacidad, frecuencia), valor_nominal= capacidad, frecuencia=frecuencia, tipo= "condensador", unidad="faradios")

class Inductancia(Impedancia):
    def __init__(self, identificador, inductancia, frecuencia):
        super().__init__(identificador, impedancia_inductancia(inductancia, frecuencia), valor_nominal= inductancia, frecuencia=frecuencia, tipo= "inductancia", unidad="henrios")



if __name__ == "__main__":
    impedancia1 = Impedancia("R2", 2+3j,"condensador", unidad="henrios")
    impedancia2 = Impedancia("R1", 7 + 1j, "condensador", unidad="henrios")
    print(impedancia1.unidad)
    print(impedancia1.modulo)
    print((impedancia1| impedancia2).valor)
    print(impedancia1.calcular_intensidad(220+0j))
    print(impedancia1.calcular_tension(1 + 2j))
    print(impedancia2.impedancia)