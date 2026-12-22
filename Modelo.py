import sys
from copy import copy
from PySide6.QtCore import QFile, QAbstractTableModel, Qt
from PySide6.QtGui import QColor, QPixmap
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QApplication, QTableView, QPushButton, QHeaderView,QAbstractItemView, QComboBox, QCheckBox

class Modelo(QAbstractTableModel):
    __amarillo = QColor(255, 231, 185)
    __naranja = QColor(83, 109, 143)
    __azul = QColor(195, 222, 229)
    __rojo = QColor(250, 128, 114)
    __verde = QColor(206, 232, 219)
    __negro = QColor(0, 0, 0)

    def __init__(self, parent=None):
        super(Modelo, self).__init__(parent)

        self.__datos = {}
        self.__id = []
        self.__cabeceras = ["ID", "Tipo", "Valor Nominal", "Unidad", "Real (Ω)", "Imaginaria (Ω)", "Módulo (Ω)", "Ángulo (rad)"]

    def obtener_objeto_por_id(self, identificador):
        return self.__datos[identificador]

    def obtener_objeto_por_fila(self, fila):
        return self.__datos[self.__id[fila]]

    def obtener_id_por_fila(self, fila):
        return self.__id[fila]

    def existe_objeto(self, identificador):
        return identificador in self.__id

    def eliminar_objeto(self, id):
        self.__datos.pop(id)
        self.__id.pop(self.__id.index(id))

    def retornar_componentes(self, tipo):
        componentes = {}
        for componente in self.__id:
            if self.__datos[componente].tipo == tipo:
                componentes.update({componente: {"tipo": self.__datos[componente].tipo, "valor": self.__datos[componente].valor_nominal}})
        return componentes

    def add_datos(self, dato, nombre = None):
        if nombre is not None:
            self.__datos[nombre] = dato
            self.__id.append(nombre)
        else:
            self.__datos[dato.identificador] = dato
            self.__id.append(dato.identificador)
        self.layoutChanged.emit()

    def get_cabeceras(self):
        return copy(self.__cabeceras)

    def rowCount(self, posicion):
        return len(self.__datos)

    def columnCount(self, posicion):
        return len(self.__cabeceras)

    def headerData(self, n_columna, orientacion, peticion):
        if peticion == Qt.ItemDataRole.DisplayRole:
            if orientacion == Qt.Orientation.Horizontal:
                return self.__cabeceras[n_columna]
        return None

    def data(self, posicion, peticion):
        n_fila = posicion.row()
        n_columna = posicion.column()

        if peticion == Qt.ItemDataRole.DisplayRole or peticion == Qt.ItemDataRole.EditRole:
            dato = self.get_valor(n_fila, n_columna)
            if dato == None: dato = "-"
            if isinstance(dato, float):
                return "{:.2f}".format(dato)
            else:
                return str(dato)

        elif peticion == Qt.ItemDataRole.BackgroundRole:
            if self.obtener_objeto_por_fila(n_fila).tipo == "resistencia" :
                return Modelo.__amarillo
            if self.obtener_objeto_por_fila(n_fila).tipo == "condensador":
                return Modelo.__azul
            if self.obtener_objeto_por_fila(n_fila).tipo == "inductancia":
                return Modelo.__verde
            if self.obtener_objeto_por_fila(n_fila).tipo == "impedancia equivalente":
                return Modelo.__rojo

        elif peticion == Qt.ItemDataRole.TextAlignmentRole:
            if n_columna == 1:
                return Qt.AlignmentFlag.AlignLeft
            else:
                return Qt.AlignmentFlag.AlignRight

        return None

    def flags(self, posicion):
        return Qt.ItemIsSelectable | Qt.ItemIsEnabled

    def setData(self, posicion, valor, role):
        n_fila = posicion.row()
        n_columna = posicion.column()

        if n_fila != 0:
            return False

        if role == Qt.EditRole:
            try:
                dato = int(valor)
            except ValueError:
                return False
            self.__datos[n_fila][n_columna] = dato
            self.layoutChanged.emit()
        else:
            return False


    def ordena(self, columna, inverso):
        n_columna = self.__cabeceras.index(columna)

        def criterio(fila):
            n_fila = self.__id.index(fila)
            return self.get_valor(n_fila, n_columna)

        self.__id = sorted(self.__id, reverse=inverso, key=criterio)
        self.layoutChanged.emit()

    def get_valor(self,fila, columna):
        dato = self.obtener_objeto_por_fila(fila)
        match columna:
            case 0: dato = self.__id[fila]
            case 1:
                dato = dato.tipo
                if dato == "impedancia equivalente":
                    dato = "impedancia"
            case 2: dato = dato.valor_nominal
            case 3:dato = dato.unidad
            case 4:dato = dato.real
            case 5:dato = dato.imaginaria
            case 6:dato = dato.modulo
            case 7:dato = dato.angulo
        if dato == None:
            dato = "-"
        return dato

    def modificarValor(self, identificador, valor):
        self.__datos[identificador] = valor
        self.layoutChanged.emit()