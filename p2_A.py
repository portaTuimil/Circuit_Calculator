from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QMainWindow, QApplication, QMessageBox

from Práctica_2.calculos import asociar_paralelo, asociar_serie, impedancia_condensador, impedancia_inductancia, impedancia_resistencia
from Práctica_2.impedancias import *
from Práctica_2.ui_interfaz import Ui_MainWindow
from catalogo_componentes import *
import json
import sys

class VentanaPrincipal(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.pb_addComponent.clicked.connect(self.addItem)
        self.cb_tipo.addItems(["resistencia", "condensador", "inductancia"])
        self.le_frecuencia.setEnabled(False)
        self.cb_tipo.currentIndexChanged.connect(self.cbValueFormat, self.cb_tipo)
        self.l_resistencias.itemSelectionChanged.connect(lambda: self.currentItem(self.l_resistencias.currentItem()))
        self.l_condensadores.itemSelectionChanged.connect(lambda: self.currentItem(self.l_condensadores.currentItem()))
        self.l_inductancias.itemSelectionChanged.connect(lambda: self.currentItem(self.l_inductancias.currentItem()))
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
            self.l_resistencias.addItem(f"{id}\t{obtener_componente(id)[2]} Ω")
            self.catalogo_objetos_componentes[id] = Resistencia(id, obtener_componente(id)[2])

        if tipo == "condensador":
            self.l_condensadores.addItem(f"{id}\t{obtener_componente(id)[2]} F")
            self.catalogo_objetos_componentes[id] = Condensador(id, obtener_componente(id)[2], 50)

        if tipo == "inductancia":
            self.l_inductancias.addItem(f"{id}\t{obtener_componente(id)[2]} H")
            self.catalogo_objetos_componentes[id] = Inductancia(id, obtener_componente(id)[2], 50)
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
        self.current = (current.text().split("\t")[0].strip(), current.text())
        self.lbl_currentID.setText(self.current[0])
        self.le_nuevoValor.setText(f"{obtener_componente(self.current[0])[2]}")
        if obtener_componente(self.current[0])[1] == "resistencia":
            self.lbl_simboloNuevoValor.setText("Ω")
        elif obtener_componente(self.current[0])[1] == "condensador":
            self.lbl_simboloNuevoValor.setText("F")
        elif obtener_componente(self.current[0])[1] == "inductancia":
            self.lbl_simboloNuevoValor.setText("H")

    def modificarValor(self):
        nombre = self.current
        modificar_componente(nombre[0], self.le_nuevoValor.text())
        if obtener_componente(nombre[0])[1] == "resistencia":
            index = self.l_resistencias.row(self.l_resistencias.findItems(nombre[1], Qt.MatchFlag.MatchExactly)[0])
            self.l_resistencias.takeItem(index)
            self.l_resistencias.insertItem(index, f"{nombre[0]}\t{obtener_componente(nombre[0])[2]} Ω")
        if obtener_componente(nombre[0])[1] == "condensador":
            index = self.l_condensadores.row(self.l_condensadores.findItems(nombre[1], Qt.MatchFlag.MatchExactly)[0])
            self.l_condensadores.takeItem(index)
            self.l_condensadores.insertItem(index, f"{nombre[0]}\t{obtener_componente(nombre[0])[2]} F")
        if obtener_componente(nombre[0])[1] == "inductancia":
            index = self.l_inductancias.row(self.l_inductancias.findItems(nombre[1], Qt.MatchFlag.MatchExactly)[0])
            self.l_inductancias.takeItem(index)
            self.l_inductancias.insertItem(index, f"{nombre[0]}\t{obtener_componente(nombre[0])[2]} H")

    def eliminar(self):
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

    def guardar(self, tipo, lista):
        archivo = lista.text()
        resultado = QMessageBox.question(self,"Quieres guardar el archivo JSON?", f"Se sobreescribirá {archivo}",  QMessageBox.Yes | QMessageBox.No)
        if resultado == QMessageBox.Yes:
            try:
                json.dump(retornar_componentes(tipo), open(archivo, "w", encoding='utf8') )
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
            I1 = self.catalogo_objetos_componentes[e1]
            I2 = self.catalogo_objetos_componentes[e2]

            nombre = self.le_idresul.text().strip()

            if nombre in self.catalogo_objetos_componentes.keys() or nombre in componentes.keys():
                raise ValueError("El nombre ya existe.")
            elif nombre == "":
                raise ValueError("El nombre no puede estar vacío.")

            if operacion == "Serie":
                resultado = I1 - I2
                self.catalogo_objetos_componentes[nombre] = resultado
            if operacion == "Paralelo":
                resultado = I1 | I2
                self.catalogo_objetos_componentes[nombre] = resultado

            self.combo_e1.addItem(nombre)
            self.combo_e2.addItem(nombre)
            self.l_asociaciones.addItem(f"{nombre} = {e1} {operacion} {e2}\t\t{self.catalogo_objetos_componentes[nombre].impedancia}")
            self.lbl_error_asociaciones.setText("")
        except Exception as e:
            self.lbl_error_asociaciones.setText(str(e))


    def finalizar(self):
        self.lbl_bloqueo.setVisible(False)
        self.timer.stop()

    def vaciar(self):
        l = []
        lc = []
        for componente in self.catalogo_objetos_componentes.keys():
            if not isinstance(self.catalogo_objetos_componentes[componente], (Resistencia, Condensador, Inductancia)):
                l.append(componente)
                lc.append(self.catalogo_objetos_componentes[componente].identificador)
        for componente in l:
            self.combo_e1.removeItem(self.combo_e1.findText(componente))
            self.combo_e2.removeItem(self.combo_e2.findText(componente))
            self.catalogo_objetos_componentes.pop(componente)

        self.l_asociaciones.clear()
        self.tabWidget.setTabEnabled(0, True)
        self.lbl_bloqueo.setVisible(False)
        self.bloqueado = False

app = QApplication(sys.argv)
ventana = VentanaPrincipal()
ventana.show()
sys.exit(app.exec())
