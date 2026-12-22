from PySide6.QtCore import QTimer, Qt, QModelIndex
from PySide6.QtWidgets import QMainWindow, QApplication, QMessageBox

from Práctica_2.calculos import asociar_paralelo, asociar_serie, impedancia_condensador, impedancia_inductancia, impedancia_resistencia
from Práctica_2.impedancias import *
from Práctica_2.ui_interfaz import Ui_MainWindow
from catalogo_componentes import *
import json
import sys
from Modelo import *

class VentanaPrincipal(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.pb_addComponent.clicked.connect(self.addItem)
        self.cb_tipo.addItems(["resistencia", "condensador", "inductancia"])
        self.le_frecuencia.setEnabled(False)
        self.cb_tipo.currentIndexChanged.connect(self.cbValueFormat, self.cb_tipo)
        self.l_resistencias.itemSelectionChanged.connect(lambda: self.currentItem(self.l_resistencias))
        self.l_condensadores.itemSelectionChanged.connect(lambda: self.currentItem(self.l_condensadores))
        self.l_inductancias.itemSelectionChanged.connect(lambda: self.currentItem(self.l_inductancias))
        self.current = None
        self.pb_modificarValor.clicked.connect(self.modificarValor)
        self.pb_eliminar.clicked.connect(self.eliminar)
        self.pb_resistencias_guardar.clicked.connect(lambda: self.guardar("resistencia", self.le_resistencias_json))
        self.pb_condensadores_guardar.clicked.connect(lambda: self.guardar("condensador", self.le_condensadores_json))
        self.pb_inductancias_guardar.clicked.connect(lambda: self.guardar("inductancia", self.le_inductancias_json))
        self.pb_resistencias_importar.clicked.connect(lambda: self.importar("resistencia", self.le_resistencias_json))
        self.pb_condensadores_importar.clicked.connect(lambda: self.importar("condensador", self.le_condensadores_json))
        self.pb_inductancias_importar.clicked.connect(lambda: self.importar("inductancia", self.le_inductancias_json))

        self.catalogo_objetos_componentes = {}
        self.pb_crear_asociacion.clicked.connect(self.crear_asociacion)
        self.pb_vaciar_asociaciones.clicked.connect(self.vaciar)
        self.timer = QTimer()
        self.timer.timeout.connect(self.finalizar)
        self.lbl_bloqueo.setVisible(False)
        self.widget.setVisible(False)
        self.bloqueado = False

        self.actionCat_logo.triggered.connect(self.catalogo)
        self.actionResultados.triggered.connect(self.resultado)
        self.actionCerrar.triggered.connect(exit)
        self.widget.setVisible(False)

        self.modelo = Modelo()
        self.tableView.setModel(self.modelo)
        self.pb_ordenar.clicked.connect(lambda: self.ordenar(self.cb_ordenar.currentText(), self.check_inverso.isChecked()))
        self.cb_mostrar.currentIndexChanged.connect(lambda: self.filtrar(self.cb_mostrar.currentText()))
        self.tableView.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tableView.selectionModel().selectionChanged.connect(lambda: self.selection_changed(self.tableView.currentIndex().row()))
        self.pb_calcular.clicked.connect(self.calcular)
        self.currentImpedancia = None
        self.header = self.tableView.horizontalHeader()
        self.header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.mostrar = "Todos"


    def ordenar(self, currentText, check_inverso):
        self.modelo.ordena(currentText, check_inverso)
        self.filtrar(self.mostrar)

    def addItem(self):
        self.lbl_error.clear()
        identificador = self.le_identificador.text().strip()
        tipo = self.cb_tipo.currentText()
        valor = self.le_valor.text()
        try:
            add_nuevo_componente(identificador, tipo, valor)
            self.actualizar(identificador)
        except Exception as e:
            self.lbl_error.setText(str(e))

    def actualizar(self, id):
        tipo = obtener_componente(id)[1]

        if tipo == "resistencia":
            comp = obtener_componente(id)
            resistencia = Resistencia(id, comp[2])
            self.l_resistencias.addItem(f"{id}\t{comp[2]} Ω")
            self.modelo.add_datos(resistencia)

        if tipo == "condensador":
            comp = obtener_componente(id)
            condensador = Condensador(id, comp[2], 50)
            self.l_condensadores.addItem(f"{id}\t{comp[2]} F")
            self.modelo.add_datos(condensador)

        if tipo == "inductancia":
            comp = obtener_componente(id)
            inductor = Inductancia(id, comp[2], 50)
            self.l_inductancias.addItem(f"{id}\t{comp[2]} H")
            self.modelo.add_datos(inductor)

        self.combo_e1.addItem(id)
        self.combo_e2.addItem(id)

    def cbValueFormat(self, cb):
        if self.cb_tipo.currentText() == "resistencia":
            self.lbl_simboloValor.setText("Ω")
        elif self.cb_tipo.currentText() == "condensador":
            self.lbl_simboloValor.setText("F")
        elif self.cb_tipo.currentText() == "inductancia":
            self.lbl_simboloValor.setText("H")

    def currentItem(self, current):
        try:
            self.current = (current.currentItem().text().split("\t")[0].strip(), current.currentItem().text())
            self.lbl_currentID.setText(self.current[0])
            self.le_nuevoValor.setText(f"{obtener_componente(self.current[0])[2]}")
            if obtener_componente(self.current[0])[1] == "resistencia":
                self.lbl_simboloNuevoValor.setText("Ω")
            elif obtener_componente(self.current[0])[1] == "condensador":
                self.lbl_simboloNuevoValor.setText("F")
            elif obtener_componente(self.current[0])[1] == "inductancia":
                self.lbl_simboloNuevoValor.setText("H")
        except Exception as e:
            self.lbl_error.setText(str(e))


    def modificarValor(self):
        nombre = self.current
        modificar_componente(nombre[0], self.le_nuevoValor.text())
        if obtener_componente(nombre[0])[1] == "resistencia":
            index = self.l_resistencias.row(self.l_resistencias.findItems(nombre[1], Qt.MatchFlag.MatchExactly)[0])
            self.l_resistencias.takeItem(index)
            self.l_resistencias.insertItem(index, f"{nombre[0]}\t{obtener_componente(nombre[0])[2]} Ω")
            self.modelo.modificarValor(nombre[0], Resistencia(nombre[0], obtener_componente(nombre[0])[2]))
        if obtener_componente(nombre[0])[1] == "condensador":
            index = self.l_condensadores.row(self.l_condensadores.findItems(nombre[1], Qt.MatchFlag.MatchExactly)[0])
            self.l_condensadores.takeItem(index)
            self.l_condensadores.insertItem(index, f"{nombre[0]}\t{obtener_componente(nombre[0])[2]} F")
            self.modelo.modificarValor(nombre[0], Condensador(nombre[0], obtener_componente(nombre[0])[2], 50))
        if obtener_componente(nombre[0])[1] == "inductancia":
            index = self.l_inductancias.row(self.l_inductancias.findItems(nombre[1], Qt.MatchFlag.MatchExactly)[0])
            self.l_inductancias.takeItem(index)
            self.l_inductancias.insertItem(index, f"{nombre[0]}\t{obtener_componente(nombre[0])[2]} H")
            self.modelo.modificarValor(nombre[0], Inductancia(nombre[0], obtener_componente(nombre[0])[2], 50))

    def eliminar(self):
        if self.current is not None:
            nombre = self.current
            tipo = obtener_componente(nombre[0])[1]
            if tipo == "resistencia":
                index = self.l_resistencias.row(self.l_resistencias.findItems(nombre[1], Qt.MatchFlag.MatchExactly)[0])
                self.l_resistencias.takeItem(index)
            if tipo == "condensador":
                index = self.l_condensadores.row(self.l_condensadores.findItems(nombre[1], Qt.MatchFlag.MatchExactly)[0])
                self.l_condensadores.takeItem(index)
            if tipo == "inductancia":
                index = self.l_inductancias.row(self.l_inductancias.findItems(nombre[1], Qt.MatchFlag.MatchExactly)[0])
                self.l_inductancias.takeItem(index)
            self.combo_e1.removeItem(self.combo_e1.findText(nombre[0]))
            self.combo_e2.removeItem(self.combo_e2.findText(nombre[0]))
            eliminar_componentes(nombre[0])
            self.modelo.eliminar_objeto(nombre[0])

    def guardar(self, tipo, lista):
        archivo = lista.text()
        resultado = QMessageBox.question(self,"Quieres guardar el archivo JSON?", f"Se sobreescribirá {archivo}",  QMessageBox.Yes | QMessageBox.No)
        if resultado == QMessageBox.Yes:
            try:
                json.dump(self.modelo.retornar_componentes(tipo), open(archivo, "w", encoding='utf8') )
            except Exception as e:
                self.lbl_error.setText(str(e))

    def importar(self, tipo, lista):
        archivo = lista.text()
        resultado = QMessageBox.question(self,"Quieres importar el archivo JSON?", f"Se perderán los valores actualmente guardados",  QMessageBox.Yes | QMessageBox.No)
        if resultado == QMessageBox.Yes:
            try:
                datos_json = json.load(open(archivo, "r", encoding='utf8'))
                sustituir_componentes(tipo, datos_json)
                if tipo == "resistencia":
                    self.l_resistencias.clear()
                if tipo == "condensador":
                    self.l_condensadores.clear()
                if tipo == "inductancia":
                    self.l_inductancias.clear()
                for dato in datos_json:
                    self.actualizar(dato)
            except Exception as e:
                self.lbl_error.setText(str(e))

    def crear_asociacion(self):
        try:
            if not self.bloqueado:
                self.tabWidget.setTabEnabled(0, False)
                self.timer.start(10000)
                self.lbl_bloqueo.setVisible(True)
                self.bloqueado = True

            e1 = self.combo_e1.currentText()
            e2 = self.combo_e2.currentText()
            operacion = self.combo_operacion.currentText()
            I1 = self.modelo.obtener_objeto_por_id(e1)
            I2 = self.modelo.obtener_objeto_por_id(e2)

            nombre = self.le_idresul.text().strip()

            if self.modelo.existe_objeto(nombre):
                raise ValueError("El nombre ya existe.")
            elif nombre == "":
                raise ValueError("El nombre no puede estar vacío.")

            if operacion == "Serie":
                resultado = I1 - I2
                self.modelo.add_datos(resultado, nombre=nombre)
            if operacion == "Paralelo":
                resultado = I1 | I2
                self.modelo.add_datos(resultado, nombre=nombre)

            self.combo_e1.addItem(nombre)
            self.combo_e2.addItem(nombre)
            self.l_asociaciones.addItem(f"{nombre} = {e1} {operacion} {e2}\t\t{self.modelo.obtener_objeto_por_id(nombre).impedancia}")
            self.lbl_error_asociaciones.setText("")
        except Exception as e:
            self.lbl_error_asociaciones.setText(str(e))

    def finalizar(self):
        self.lbl_bloqueo.setVisible(False)
        self.timer.stop()

    def vaciar(self):
        l = []
        for i in range(self.modelo.rowCount(QModelIndex())):
            fila = self.modelo.obtener_objeto_por_fila(i)
            clave = self.modelo.obtener_id_por_fila(i)
            if not isinstance(fila, (Resistencia, Condensador, Inductancia)):
                l.append(clave)
        for componente in l:
            self.combo_e1.removeItem(self.combo_e1.findText(componente))
            self.combo_e2.removeItem(self.combo_e2.findText(componente))
            self.modelo.eliminar_objeto(componente)

        self.l_asociaciones.clear()
        self.tabWidget.setTabEnabled(0, True)
        self.lbl_bloqueo.setVisible(False)
        self.bloqueado = False



    def catalogo(self):
        self.widget.setVisible(False)

    def resultado(self):
        self.widget.setVisible(True)

    def filtrar(self, mostrar):
        self.mostrar = mostrar
        v = "Todos"
        match mostrar:
            case "Resistencias":
                v = "resistencia"
            case "Condensadores":
                v = "condensador"
            case "Inductancias":
                v = "inductancia"
            case "Impedancias":
                v = "impedancia equivalente"
        for fila in range(self.modelo.rowCount(QModelIndex())):
            if v == "Todos":
                self.tableView.setRowHidden(fila, False)
            else:
                self.tableView.setRowHidden(fila, self.modelo.obtener_objeto_por_fila(fila).tipo != v)

    def selection_changed(self, current):
        componente = self.modelo.obtener_objeto_por_fila(current)
        self.currentImpedancia = current
        self.lbl_el.setText(self.modelo.obtener_id_por_fila(current))
        self.lbl_Z.setText(f"{componente.impedancia}    |{componente.modulo:.3f}| [{componente.angulo:.3f}")

    def calcular(self):
        try:
            if self.currentImpedancia == None:
                raise ValueError("Debes seleccionar una impedancia")
            modulo = self.le_mod.text()
            angulo = self.le_ang.text()
            if modulo == "" or angulo == "":
                raise ValueError("Los valores de módulo o argumento no pueden ser nulos")
            magnitud = crear_valor_polar(float(modulo), float(angulo))
            impedancia = self.modelo.obtener_objeto_por_fila(self.currentImpedancia)

            self.lbl_I.setText(str(impedancia.calcular_intensidad(magnitud) + " A"))
            self.lbl_V.setText(f"{magnitud:.3f}")

            self.lbl_error_resultados.setText("")
        except Exception as e:
            self.lbl_error_resultados.setText(str(e))

app = QApplication(sys.argv)
ventana = VentanaPrincipal()
ventana.show()
sys.exit(app.exec())
