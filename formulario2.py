import os
import sys

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QTextEdit,
    QPushButton, QMessageBox, QGroupBox, QRadioButton, QButtonGroup,
    QGridLayout, QScrollArea, QDateEdit, QTableWidget, QTableWidgetItem,
    QHeaderView, QDialog, QSizePolicy, QComboBox
)
from PySide6.QtCore import Qt, QDateTime
from PySide6.QtGui import QPixmap

from database import (
    guardar_tamizaje_violencia,
    buscar_tamizajes_violencia,
    obtener_tamizaje_violencia_por_id
)
from pdf_generator import generar_pdf_tamizaje_violencia
from doctores import DOCTORES


class FormularioAdolescentes2(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Tamizaje No. 3 - Violencia en Adolescentes")
        self.resize(1050, 720)

        self.campos = {}
        self.id_paciente_actual = None
        self.id_tamizaje_actual = None

        principal = QVBoxLayout(self)

        encabezado = QHBoxLayout()

        logo = QLabel()
        logo.setFixedWidth(180)
        logo.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        ruta_logo = self.ruta_recurso(os.path.join("img", "logo_demo.png"))

        if os.path.exists(ruta_logo):
            pixmap = QPixmap(ruta_logo)
            pixmap = pixmap.scaled(150, 70, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            logo.setPixmap(pixmap)
        else:
            logo.setText("DEMO")
            logo.setStyleSheet("font-size: 28px; font-weight: bold;")

        titulo = QLabel(
            "HOJA DE TAMIZAJE PARA DETECTAR\n"
            "VIOLENCIA EN ADOLESCENTES (TAMIZAJE No. 3)"
        )
        titulo.setAlignment(Qt.AlignCenter)
        titulo.setStyleSheet("font-size:20px; font-weight:bold; color:#000; padding:8px;")

        self.btn_menu = QPushButton("Menú")
        self.btn_menu.setFixedWidth(100)
        self.btn_menu.clicked.connect(self.volver_menu)

        self.btn_abrir_busqueda = QPushButton("Buscar tamizaje")
        self.btn_abrir_busqueda.setFixedWidth(180)
        self.btn_abrir_busqueda.clicked.connect(self.abrir_busqueda_paciente)

        botones_encabezado = QHBoxLayout()
        botones_encabezado.addWidget(self.btn_menu)
        botones_encabezado.addWidget(self.btn_abrir_busqueda)

        encabezado.addWidget(logo)
        encabezado.addWidget(titulo, 1)
        encabezado.addLayout(botones_encabezado)

        principal.addLayout(encabezado)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        pagina = QWidget()
        self.layout_pagina = QVBoxLayout(pagina)
        scroll.setWidget(pagina)

        principal.addWidget(scroll)

        self.crear_encabezado_formulario()
        self.crear_tamizaje()
        self.crear_final_formulario()

        botones = QHBoxLayout()

        self.btn_guardar = QPushButton("Guardar")
        self.btn_pdf = QPushButton("Generar PDF")
        self.btn_limpiar = QPushButton("Limpiar")

        botones.addWidget(self.btn_guardar)
        botones.addWidget(self.btn_pdf)
        botones.addWidget(self.btn_limpiar)

        principal.addLayout(botones)

        self.btn_guardar.clicked.connect(self.guardar)
        self.btn_pdf.clicked.connect(self.exportar_pdf)
        self.btn_limpiar.clicked.connect(self.limpiar)

        self.setStyleSheet("""
            QWidget {
                font-family: Arial;
                font-size: 12px;
                color: #000;
            }

            QGroupBox {
                font-weight: bold;
                border: 1px solid #444;
                margin-top: 12px;
                padding: 10px;
                background: #fafafa;
            }

            QLabel {
                font-weight: bold;
            }

            QRadioButton {
                font-weight: normal;
            }

            QLineEdit, QTextEdit, QDateEdit {
                padding: 4px;
                border: 1px solid #777;
                border-radius: 4px;
                background: white;
                min-height: 24px;
                font-weight: normal;
            }

            QPushButton {
                background-color: #003366;
                color: white;
                padding: 10px;
                border-radius: 6px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #0055aa;
            }

            QTableWidget {
                background: white;
                border: 1px solid #444;
                gridline-color: #444;
            }

            QHeaderView::section {
                background-color: #e6e6e6;
                font-weight: bold;
                border: 1px solid #444;
                padding: 5px;
            }
        """)

    def ruta_recurso(self, ruta_relativa):
        try:
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")

        return os.path.join(base_path, ruta_relativa)

    def volver_menu(self):
        if hasattr(self, "menu_principal") and self.menu_principal is not None:
            self.menu_principal.show()
            self.hide()
        else:
            self.close()

    def configurar_grid(self, grid):
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(8)
        grid.setContentsMargins(10, 10, 10, 10)

    def input(self, nombre):
        campo = QLineEdit()
        self.campos[nombre] = campo
        return campo

    def texto(self, nombre, alto=70):
        campo = QTextEdit()
        campo.setFixedHeight(alto)
        self.campos[nombre] = campo
        return campo

    def fecha(self, nombre):
        campo = QDateEdit()
        campo.setCalendarPopup(True)
        campo.setDisplayFormat("dd/MM/yyyy")
        campo.setDate(QDateTime.currentDateTime().date())
        self.campos[nombre] = campo
        return campo

    def radios(self, nombre, opciones):
        contenedor = QWidget()
        layout = QHBoxLayout(contenedor)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        grupo = QButtonGroup(self)
        self.campos[nombre] = grupo

        for opcion in opciones:
            rb = QRadioButton(opcion)
            grupo.addButton(rb)
            layout.addWidget(rb)

        layout.addStretch()
        return contenedor

    def crear_combo(self, nombre):
        combo = QComboBox()
        self.campos[nombre] = combo
        return combo

    def actualizar_medicos(self):
        area = self.combo_area_medica.currentText()
        self.combo_medico_responsable.clear()

        if area in DOCTORES:
            self.combo_medico_responsable.addItems(DOCTORES[area].keys())


    def crear_encabezado_formulario(self):
        grupo = QGroupBox("DATOS GENERALES")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        grid.addWidget(QLabel("Fecha:"), 0, 0)
        grid.addWidget(self.fecha("fecha"), 0, 1)

        grid.addWidget(QLabel("Centro de atención:"), 0, 2)
        grid.addWidget(self.input("centro_atencion"), 0, 3)

        grid.addWidget(QLabel("Nombre:"), 1, 0)
        grid.addWidget(self.input("nombre"), 1, 1, 1, 3)

        grid.addWidget(QLabel("N° de afiliación:"), 2, 0)
        grid.addWidget(self.input("afiliacion"), 2, 1)

        grid.addWidget(QLabel("Área médica:"), 3, 0)
        self.combo_area_medica = self.crear_combo("area_medica")
        self.combo_area_medica.addItems(DOCTORES.keys())
        self.combo_area_medica.currentIndexChanged.connect(self.actualizar_medicos)
        grid.addWidget(self.combo_area_medica, 3, 1)

        grid.addWidget(QLabel("Médico responsable:"), 3, 2)
        self.combo_medico_responsable = self.crear_combo("medico_responsable")
        grid.addWidget(self.combo_medico_responsable, 3, 3)

        self.actualizar_medicos()

        self.layout_pagina.addWidget(grupo)

    def crear_tamizaje(self):
        grupo = QGroupBox("TAMIZAJE PARA DETECTAR VIOLENCIA EN ADOLESCENTES")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        grid.setColumnStretch(0, 0)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(2, 0)

        lbl_num = QLabel("N°")
        lbl_num.setAlignment(Qt.AlignCenter)

        lbl_pregunta = QLabel("Pregunta")
        lbl_pregunta.setAlignment(Qt.AlignCenter)

        lbl_respuesta = QLabel("Respuesta")
        lbl_respuesta.setAlignment(Qt.AlignCenter)

        grid.addWidget(lbl_num, 0, 0)
        grid.addWidget(lbl_pregunta, 0, 1)
        grid.addWidget(lbl_respuesta, 0, 2)

        preguntas = [
            "¿Siente miedo a algún extraño(a) o a alguien de su familia, cuidador(a), amigo(a), vecino(a) u otro miembro de su comunidad?",
            "¿Alguien de su familia, cuidador(a), maestro(a), compañero(a), amigo(a), vecino(a) u otro miembro de la comunidad le ha amenazado, gritado, humillado o le ha hecho sentir mal mediante mensajes, redes sociales, teléfono o actividades grupales?",
            "¿Algún miembro de su familia, cuidador(a), maestro(a), compañero(a) o amigo(a) le ha lastimado físicamente con golpes, aruñones, jalones de pelo o empujones?",
            "¿Alguna vez ha tenido que suspender actividades recreativas o de estudio por estar obligado a trabajar?",
            "¿Le han presionado o amenazado para pertenecer a un grupo de jóvenes que usted no desea?",
            "¿Alguna vez su pareja, novio(a) o compañero(a) le ha insultado verbalmente, amenazado o golpeado?",
            "¿Está o ha estado en una relación de noviazgo o pareja donde se ha sentido maltratada/o u obligada/o a tener contacto íntimo sin protección?",
            "¿Alguna vez alguien de su familia, maestro(a) u otra persona le ha tocado partes íntimas o le ha pedido hacerlo?",
            "¿Alguna persona le ha pedido tener sexo a cambio de algo? ( obtener o conservar un trabajo, prestamo de dinero, proporcionar alimentos, ropa, viajes, estudios o joyas )",
            "¿Alguna vez se ha sentido solo(a), desilusionado(a), sin forma de resolver alguna situación en su vida, angustiado(a), sin ganas de vivir?",
            "¿Alguna vez ha deseado morirse, pensado o intentado dañar su cuerpo usted mismo?",
        ]

        for i, pregunta in enumerate(preguntas, start=1):
            lbl_numero = QLabel(str(i))
            lbl_numero.setAlignment(Qt.AlignCenter)
            lbl_numero.setFixedWidth(40)

            lbl_pregunta = QLabel(pregunta)
            lbl_pregunta.setWordWrap(True)
            lbl_pregunta.setMinimumHeight(55)
            lbl_pregunta.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
            lbl_pregunta.setStyleSheet("""
                QLabel {
                    font-weight: normal;
                    border: 1px solid #444;
                    padding: 8px;
                    background: white;
                }
            """)

            respuesta = self.radios(f"tamizaje_{i}", ["Sí", "No"])
            respuesta.setFixedWidth(150)

            grid.addWidget(lbl_numero, i, 0)
            grid.addWidget(lbl_pregunta, i, 1)
            grid.addWidget(respuesta, i, 2)

        self.layout_pagina.addWidget(grupo)

    def crear_final_formulario(self):
        grupo = QGroupBox("OBSERVACIONES")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        nota = QLabel(
            "Nota: Una respuesta positiva a cualquiera de estas preguntas es sugestiva "
            "de que la persona está siendo afectada por alguna forma de violencia."
        )
        nota.setWordWrap(True)
        nota.setStyleSheet("font-weight: bold; color: #000; padding: 6px;")

        grid.addWidget(nota, 0, 0, 1, 4)

        grid.addWidget(QLabel("Observaciones:"), 1, 0)
        grid.addWidget(self.texto("observaciones", 90), 1, 1, 1, 3)

        grid.addWidget(QLabel("Médico responsable:"), 2, 0)
        grid.addWidget(QLabel("Se tomará automáticamente del área médica seleccionada arriba."), 2, 1, 1, 3)

        self.layout_pagina.addWidget(grupo)
        self.layout_pagina.addStretch()

    def abrir_busqueda_paciente(self):
        self.dialog_busqueda = QDialog(self)
        self.dialog_busqueda.setWindowTitle("Buscar tamizaje guardado")
        self.dialog_busqueda.resize(850, 420)

        layout_principal = QVBoxLayout(self.dialog_busqueda)

        grupo = QGroupBox("BUSCAR TAMIZAJE GUARDADO")
        layout = QGridLayout(grupo)
        self.configurar_grid(layout)

        layout.addWidget(QLabel("Nombre:"), 0, 0)
        self.buscar_nombre = QLineEdit()
        layout.addWidget(self.buscar_nombre, 0, 1)

        layout.addWidget(QLabel("# Afiliación:"), 0, 2)
        self.buscar_afiliacion = QLineEdit()
        layout.addWidget(self.buscar_afiliacion, 0, 3)

        self.btn_buscar_paciente = QPushButton("Buscar")
        self.btn_cargar_paciente = QPushButton("Cargar seleccionado")

        layout.addWidget(self.btn_buscar_paciente, 0, 4)
        layout.addWidget(self.btn_cargar_paciente, 0, 5)

        self.tabla_busqueda = QTableWidget()
        self.tabla_busqueda.setColumnCount(5)
        self.tabla_busqueda.setHorizontalHeaderLabels([
            "ID", "Nombre", "Afiliación", "Fecha", "Centro de atención"
        ])
        self.tabla_busqueda.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabla_busqueda.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabla_busqueda.setEditTriggers(QTableWidget.NoEditTriggers)

        layout.addWidget(self.tabla_busqueda, 1, 0, 1, 6)

        self.btn_buscar_paciente.clicked.connect(self.buscar_pacientes)
        self.btn_cargar_paciente.clicked.connect(self.cargar_paciente_seleccionado)
        self.tabla_busqueda.doubleClicked.connect(self.cargar_paciente_seleccionado)

        layout_principal.addWidget(grupo)

        self.dialog_busqueda.exec()

    def buscar_pacientes(self):
        nombre = self.buscar_nombre.text().strip()
        afiliacion = self.buscar_afiliacion.text().strip()

        resultados = buscar_tamizajes_violencia(nombre, afiliacion)

        self.tabla_busqueda.setRowCount(0)

        for fila, registro in enumerate(resultados):
            self.tabla_busqueda.insertRow(fila)

            for columna, valor in enumerate(registro):
                item = QTableWidgetItem(str(valor) if valor is not None else "")
                self.tabla_busqueda.setItem(fila, columna, item)

        if not resultados:
            QMessageBox.information(
                self,
                "Sin resultados",
                "No se encontraron tamizajes guardados con esos datos."
            )

    def cargar_paciente_seleccionado(self):
        fila = self.tabla_busqueda.currentRow()

        if fila < 0:
            QMessageBox.warning(
                self,
                "Seleccione un registro",
                "Debe seleccionar un tamizaje de la tabla."
            )
            return

        item_id = self.tabla_busqueda.item(fila, 0)

        if item_id is None:
            return

        id_tamizaje = item_id.text()
        datos = obtener_tamizaje_violencia_por_id(id_tamizaje)

        if not datos:
            QMessageBox.warning(
                self,
                "No se pudo cargar",
                "No se pudo cargar la información de este tamizaje."
            )
            return

        self.cargar_datos_en_formulario(datos)
        self.id_tamizaje_actual = id_tamizaje
        self.id_paciente_actual = datos.get("id_adolescente", None)

        if hasattr(self, "dialog_busqueda"):
            self.dialog_busqueda.close()

        QMessageBox.information(
            self,
            "Tamizaje cargado",
            "El tamizaje fue cargado correctamente."
        )

    def cargar_datos_en_formulario(self, datos):
        if "area_medica" in datos and "area_medica" in self.campos:
            self.combo_area_medica.setCurrentText(str(datos.get("area_medica", "")))
            self.actualizar_medicos()

        if "medico_responsable" in datos and "medico_responsable" in self.campos:
            self.combo_medico_responsable.setCurrentText(str(datos.get("medico_responsable", "")))

        for nombre, valor in datos.items():
            if nombre not in self.campos:
                continue

            obj = self.campos[nombre]

            if isinstance(obj, QLineEdit):
                obj.setText(str(valor))

            elif isinstance(obj, QTextEdit):
                obj.setPlainText(str(valor))

            elif isinstance(obj, QComboBox):
                obj.setCurrentText(str(valor))

            elif isinstance(obj, QDateEdit):
                try:
                    obj.setDate(obj.date().fromString(str(valor), "dd/MM/yyyy"))
                except Exception:
                    pass

            elif isinstance(obj, QButtonGroup):
                for boton in obj.buttons():
                    boton.setChecked(boton.text() == str(valor))

    def obtener_valor(self, campo):
        obj = self.campos[campo]

        if isinstance(obj, QLineEdit):
            return obj.text()

        if isinstance(obj, QTextEdit):
            return obj.toPlainText()

        if isinstance(obj, QDateEdit):
            return obj.date().toString("dd/MM/yyyy")

        if isinstance(obj, QComboBox):
            return obj.currentText()

        if isinstance(obj, QButtonGroup):
            boton = obj.checkedButton()
            return boton.text() if boton else ""

        return ""

    def obtener_todos_los_datos(self):
        datos = {nombre: self.obtener_valor(nombre) for nombre in self.campos}
        datos["id_adolescente"] = self.id_paciente_actual
        return datos

    def guardar(self):
        datos = self.obtener_todos_los_datos()

        if not datos.get("nombre", "").strip():
            QMessageBox.warning(
                self,
                "Campo requerido",
                "Debe ingresar el nombre del adolescente."
            )
            return

        guardar_tamizaje_violencia(datos, self.id_paciente_actual)

        QMessageBox.information(
            self,
            "Guardado",
            "Tamizaje guardado correctamente en la base de datos."
        )

    def exportar_pdf(self):
        try:
            datos = self.obtener_todos_los_datos()

            if not datos.get("nombre", "").strip():
                QMessageBox.warning(
                    self,
                    "Campo requerido",
                    "Debe ingresar el nombre antes de generar PDF."
                )
                return

            ruta = generar_pdf_tamizaje_violencia(datos)

            QMessageBox.information(
                self,
                "PDF generado",
                f"PDF guardado en:\n{ruta}"
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                "Error al generar PDF",
                f"Ocurrió un error al generar el PDF:\n\n{e}"
            )

    def limpiar(self):
        for obj in self.campos.values():
            if isinstance(obj, QLineEdit):
                obj.clear()

            elif isinstance(obj, QTextEdit):
                obj.clear()

            elif isinstance(obj, QDateEdit):
                obj.setDate(QDateTime.currentDateTime().date())

            elif isinstance(obj, QComboBox):
                obj.setCurrentIndex(0)

            elif isinstance(obj, QButtonGroup):
                obj.setExclusive(False)
                for boton in obj.buttons():
                    boton.setChecked(False)
                obj.setExclusive(True)

        self.id_paciente_actual = None
        self.id_tamizaje_actual = None

    def closeEvent(self, event):
        if self.parent():
            self.parent().show()
        event.accept()