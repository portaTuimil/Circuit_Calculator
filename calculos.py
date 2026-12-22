import math
import cmath

def impedancia_resistencia(resistencia):
    if isinstance(resistencia, (int, float)) and resistencia > 0:
        return cmath.rect(resistencia, 0)
    else:
        raise ValueError("Resistencia debe ser un número real mayor que cero.")

def impedancia_condensador(capacidad, frecuencia):
    if not isinstance(capacidad, (int, float))or capacidad <= 0:
        raise ValueError("La capacidad debe ser un número real mayor que cero.")
    if not isinstance(frecuencia, (int, float)) or frecuencia <= 0:
        raise ValueError("La frecuencia debe ser un número real mayor que cero.")
    return -1j/(2*math.pi*frecuencia*capacidad)

def impedancia_inductancia(inductancia, frecuencia):
    if not isinstance(inductancia, (int, float))or inductancia <= 0:
        raise ValueError("La inductancia debe ser un número real positivo.")
    if not isinstance(frecuencia, (int, float)) or frecuencia <= 0:
        raise ValueError("La frecuencia debe ser un número real positivo.")
    return 2j*math.pi*frecuencia*inductancia

def asociar_serie(z1, z2):
    if not isinstance(z1, complex):
        raise TypeError("La impedancia 1 debe ser un número complejo.")
    if not isinstance(z2, complex):
        raise TypeError("La impedancia 2 debe ser un número complejo.")
    return z1 + z2

def asociar_paralelo(z1, z2):
    if not isinstance(z1, complex):
        raise TypeError("La impedancia 1 debe ser un número complejo.")
    if not isinstance(z2, complex):
        raise TypeError("La impedancia 2 debe ser un número complejo.")
    if z1 + z2 == 0:
        raise ZeroDivisionError("La suma de las impedancias no puede dar 0.")
    return 1/(1/z1+1/z2)

def crear_valor_polar(modulo, angulo):
    if not isinstance(modulo, (int, float)) or modulo < 0:
        raise ValueError("El módulo debe ser un número real positivo.")
    if not isinstance(angulo, (int, float)):
        raise ValueError("El ángulo debe ser un número real.")
    return cmath.rect(modulo, angulo)

def calcular_intensidad(tension, impedancia):
    if not isinstance(tension, (complex, int, float)):
        raise TypeError("La tension debe ser un número complejo.")
    if not isinstance(impedancia, complex):
        raise TypeError("La impedancia debe ser un número complejo.")
    if impedancia == 0:
        raise ZeroDivisionError("La impedancia debe ser distinta de 0.")
    return formatear_complejo(tension / impedancia)

def calcular_tension(intensidad, impedancia):
    if not isinstance(impedancia, complex):
        raise TypeError("La impedancia debe ser un número complejo.")
    if not isinstance(intensidad, complex):
        raise TypeError("La intensidad debe ser un número complejo.")
    return formatear_complejo(intensidad * impedancia)

def formatear_complejo(valor):
    if not isinstance(valor, complex):
        raise TypeError("El valor debe ser un número complejo.")
    return f"{round(valor.real, 3)} + "+ f"{round(valor.imag, 3)}j" + "Ω"


if __name__ == "__main__":
    print(impedancia_condensador(1e-6, 50))
    print(impedancia_inductancia(100, 50))
    print(formatear_complejo(120.215889521+12.1245790j))