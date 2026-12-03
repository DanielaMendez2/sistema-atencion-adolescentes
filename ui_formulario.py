import os
import sys

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QTextEdit,
    QPushButton, QMessageBox, QTabWidget, QGroupBox, QRadioButton,
    QButtonGroup, QGridLayout, QScrollArea, QDateEdit, QDateTimeEdit,
    QCheckBox, QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QDialog
)
from PySide6.QtCore import Qt, QDateTime
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt, QDateTime 
from database import guardar_adolescente, buscar_adolescentes, obtener_adolescente_por_id, actualizar_adolescente
from pdf_generator import generar_pdf
from doctores import DOCTORES


class FormularioAdolescentes(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistema Adolescentes - Demo")
        self.resize(1050, 720)
        self.campos = {}
        self.color_riesgo_actual = "#2ecc71"
        self.id_paciente_actual = None

        principal = QVBoxLayout(self)

        titulo = QLabel(
            "CENTRO DE SALUD DEMOSTRATIVO\n"
            "HOJA DE INSCRIPCIÓN ATENCIÓN DE ADOLESCENTES"
        )
        titulo.setAlignment(Qt.AlignCenter)
        titulo.setStyleSheet("font-size:20px; font-weight:bold; color:#000; padding:8px;")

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

        self.btn_menu = QPushButton("Menú")
        self.btn_menu.setFixedWidth(100)
        self.btn_menu.clicked.connect(self.volver_menu)

        self.btn_abrir_busqueda = QPushButton("Buscar paciente")
        self.btn_abrir_busqueda.setFixedWidth(180)
        self.btn_abrir_busqueda.clicked.connect(self.abrir_busqueda_paciente)

        botones_encabezado = QHBoxLayout()
        botones_encabezado.addWidget(self.btn_menu)
        botones_encabezado.addWidget(self.btn_abrir_busqueda)

        encabezado.addWidget(logo)
        encabezado.addWidget(titulo, 1)
        encabezado.addLayout(botones_encabezado)

        principal.addLayout(encabezado)

        self.crear_seleccion_medico(principal)

        self.tabs = QTabWidget()
        principal.addWidget(self.tabs)

        self.crear_datos_generales()
        self.crear_datos_consulta()
        self.crear_antecedentes_familiares()
        self.crear_antecedentes_personales()
        self.crear_vivienda_familia()
        self.crear_educacion_trabajo()
        self.crear_habitos_vida_social()
        self.crear_gineco_urologico()
        self.crear_sexualidad()
        self.crear_situacion_psicoemocional()
        self.crear_examen_fisico()
        self.crear_impresion_plan_referencias()

        botones = QHBoxLayout()

        botones.addWidget(QLabel("Color de riesgo:"))

        self.combo_color_riesgo = QComboBox()
        self.combo_color_riesgo.addItem("Verde / Bajo riesgo", "#2ecc71")
        self.combo_color_riesgo.addItem("Amarillo / Riesgo medio", "#f1c40f")
        self.combo_color_riesgo.addItem("Rojo / Alto riesgo", "#e74c3c")
        self.combo_color_riesgo.currentIndexChanged.connect(self.cambiar_color_riesgo)
        botones.addWidget(self.combo_color_riesgo)

        self.btn_guardar = QPushButton("Guardar")
        self.btn_editar = QPushButton("Editar / Actualizar")
        self.btn_pdf = QPushButton("Generar PDF")
        self.btn_limpiar = QPushButton("Limpiar")

        self.btn_editar.setEnabled(False)

        botones.addWidget(self.btn_guardar)
        botones.addWidget(self.btn_editar)
        botones.addWidget(self.btn_pdf)
        botones.addWidget(self.btn_limpiar)
        principal.addLayout(botones)

        self.btn_guardar.clicked.connect(self.guardar)
        self.btn_editar.clicked.connect(self.editar_paciente)
        self.btn_pdf.clicked.connect(self.exportar_pdf)
        self.btn_limpiar.clicked.connect(self.limpiar)

        self.setStyleSheet("""
            QWidget {
                font-family: Arial;
                font-size: 12px;
                color: #000;
            }

            QTabBar::tab {
                padding: 8px 14px;
                font-weight: bold;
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

            QRadioButton, QCheckBox {
                font-weight: normal;
            }

            QLineEdit, QTextEdit, QDateEdit, QDateTimeEdit {
                padding: 4px;
                border: 1px solid #777;
                border-radius: 4px;
                background: white;
                min-height: 24px;
                font-weight: normal;
            }

            QLineEdit:disabled {
                background: #e6e6e6;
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

    def crear_seleccion_medico(self, principal):
        grupo_medico = QGroupBox("MÉDICO RESPONSABLE")
        grid_medico = QGridLayout(grupo_medico)
        self.configurar_grid(grid_medico)

        grid_medico.addWidget(QLabel("Área médica:"), 0, 0)
        self.combo_area_medica = QComboBox()
        self.combo_area_medica.addItems(DOCTORES.keys())
        self.campos["area_medica"] = self.combo_area_medica
        grid_medico.addWidget(self.combo_area_medica, 0, 1)

        grid_medico.addWidget(QLabel("Médico responsable:"), 0, 2)
        self.combo_medico_responsable = QComboBox()
        self.campos["medico_responsable"] = self.combo_medico_responsable
        grid_medico.addWidget(self.combo_medico_responsable, 0, 3)

        self.combo_area_medica.currentTextChanged.connect(self.actualizar_medicos_por_area)
        self.actualizar_medicos_por_area()

        principal.addWidget(grupo_medico)

    def actualizar_medicos_por_area(self):
        area = self.combo_area_medica.currentText()
        medico_actual = self.combo_medico_responsable.currentText()

        self.combo_medico_responsable.clear()

        medicos = list(DOCTORES.get(area, {}).keys())
        self.combo_medico_responsable.addItems(medicos)

        if medico_actual in medicos:
            self.combo_medico_responsable.setCurrentText(medico_actual)

    def crear_scroll(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        pagina = QWidget()
        layout = QVBoxLayout(pagina)
        scroll.setWidget(pagina)
        return scroll, layout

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
        self.campos[nombre] = campo
        return campo

    def fecha_hora(self, nombre):
        campo = QDateTimeEdit()
        campo.setCalendarPopup(True)
        campo.setDateTime(QDateTime.currentDateTime())
        campo.setDisplayFormat("dd/MM/yyyy hh:mm AP")
        self.campos[nombre] = campo
        return campo

    def cambiar_color_riesgo(self):
        self.color_riesgo_actual = self.combo_color_riesgo.currentData()

    def estilo_radio(self, color):
        return f"""
            QRadioButton::indicator {{
                width: 15px;
                height: 15px;
                border-radius: 7px;
                border: 2px solid #444;
                background: white;
            }}

            QRadioButton::indicator:checked {{
                background-color: {color};
                border: 2px solid #000;
            }}
        """

    def pintar_radio(self, boton, checked):
        if checked:
            color = getattr(self, "color_riesgo_actual", "#2ecc71")
            boton.setStyleSheet(self.estilo_radio(color))
        else:
            boton.setStyleSheet("")

    def radios(self, nombre, opciones):
        contenedor = QWidget()
        layout = QHBoxLayout(contenedor)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        grupo = QButtonGroup(self)
        self.campos[nombre] = grupo

        for opcion in opciones:
            rb = QRadioButton(opcion)
            rb.toggled.connect(lambda checked, boton=rb: self.pintar_radio(boton, checked))
            grupo.addButton(rb)
            layout.addWidget(rb)

        layout.addStretch()
        return contenedor

    def radios_con_otro(self, nombre, opciones, texto_otro="¿Cuál?"):
        contenedor = QWidget()
        layout = QHBoxLayout(contenedor)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        grupo = QButtonGroup(self)
        self.campos[nombre] = grupo
        otro_radio = None

        for opcion in opciones:
            rb = QRadioButton(opcion)
            rb.toggled.connect(lambda checked, boton=rb: self.pintar_radio(boton, checked))
            grupo.addButton(rb)
            layout.addWidget(rb)
            if opcion.lower() in ["otro", "otra"]:
                otro_radio = rb

        layout.addWidget(QLabel(texto_otro))
        campo_otro = QLineEdit()
        campo_otro.setEnabled(False)
        campo_otro.setMaximumWidth(250)
        self.campos[f"{nombre}_otro"] = campo_otro
        layout.addWidget(campo_otro)

        if otro_radio:
            otro_radio.toggled.connect(campo_otro.setEnabled)
            otro_radio.toggled.connect(lambda checked: campo_otro.clear() if not checked else None)

        layout.addStretch()
        return contenedor

    def check_unico(self, nombre):
        cb = QCheckBox("")
        self.campos[nombre] = cb
        return cb

    def checks(self, nombre, opciones):
        contenedor = QWidget()
        layout = QHBoxLayout(contenedor)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)

        lista = []
        self.campos[nombre] = lista

        for opcion in opciones:
            cb = QCheckBox(opcion)
            lista.append(cb)
            layout.addWidget(cb)

        layout.addStretch()
        return contenedor

    def checks_con_otra(self, nombre, opciones, texto_otro="¿Cuál?"):
        contenedor = QWidget()
        layout = QHBoxLayout(contenedor)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)

        lista = []
        self.campos[nombre] = lista
        otra_check = None

        for opcion in opciones:
            cb = QCheckBox(opcion)
            lista.append(cb)
            layout.addWidget(cb)
            if opcion.lower() in ["otro", "otra"]:
                otra_check = cb

        layout.addWidget(QLabel(texto_otro))
        campo_otro = QLineEdit()
        campo_otro.setEnabled(False)
        campo_otro.setMaximumWidth(250)
        self.campos[f"{nombre}_otro"] = campo_otro
        layout.addWidget(campo_otro)

        if otra_check:
            otra_check.toggled.connect(campo_otro.setEnabled)
            otra_check.toggled.connect(lambda checked: campo_otro.clear() if not checked else None)

        layout.addStretch()
        return contenedor
    def abrir_busqueda_paciente(self):
        self.dialog_busqueda = QDialog(self)
        self.dialog_busqueda.setWindowTitle("Buscar paciente")
        self.dialog_busqueda.resize(850, 420)

        layout_principal = QVBoxLayout(self.dialog_busqueda)

        grupo = QGroupBox("BUSCAR PACIENTE")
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
        self.tabla_busqueda.setColumnCount(6)
        self.tabla_busqueda.setHorizontalHeaderLabels([
            "ID", "Nombre", "Afiliación", "Edad", "Sexo", "Teléfono"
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

        resultados = buscar_adolescentes(nombre, afiliacion)

        self.tabla_busqueda.setRowCount(0)

        for fila, registro in enumerate(resultados):
            self.tabla_busqueda.insertRow(fila)

            for columna, valor in enumerate(registro):
                item = QTableWidgetItem(str(valor) if valor is not None else "")
                self.tabla_busqueda.setItem(fila, columna, item)

        if not resultados:
            QMessageBox.information(self, "Sin resultados", "No se encontraron pacientes con esos datos.")

    def cargar_paciente_seleccionado(self):
        fila = self.tabla_busqueda.currentRow()

        if fila < 0:
            QMessageBox.warning(self, "Seleccione un paciente", "Debe seleccionar un paciente de la tabla.")
            return

        item_id = self.tabla_busqueda.item(fila, 0)

        if item_id is None:
            return

        id_adolescente = item_id.text()
        datos = obtener_adolescente_por_id(id_adolescente)

        if not datos:
            QMessageBox.warning(
                self,
                "No se pudo cargar",
                "Este registro fue guardado con la versión anterior y no tiene el formulario completo."
            )
            return

        self.cargar_datos_en_formulario(datos)

        self.id_paciente_actual = id_adolescente
        self.btn_editar.setEnabled(True)

        if hasattr(self, "dialog_busqueda"):
            self.dialog_busqueda.close()

        QMessageBox.information(self, "Paciente cargado", "Los datos del paciente fueron cargados correctamente.")

    def cargar_datos_en_formulario(self, datos):
        for nombre, valor in datos.items():
            if nombre not in self.campos:
                continue

            obj = self.campos[nombre]

            if isinstance(obj, QLineEdit):
                obj.setText(str(valor))

            elif isinstance(obj, QTextEdit):
                obj.setPlainText(str(valor))

            elif isinstance(obj, QButtonGroup):
                for boton in obj.buttons():
                    boton.setChecked(boton.text() == str(valor))

            elif isinstance(obj, QCheckBox):
                obj.setChecked(str(valor) == "Sí")

            elif isinstance(obj, list):
                valores = [v.strip() for v in str(valor).split(",")]
                for cb in obj:
                    cb.setChecked(cb.text() in valores)

            elif isinstance(obj, QComboBox):
                obj.setCurrentText(str(valor))

                if nombre == "area_medica":
                    self.actualizar_medicos_por_area()

            elif isinstance(obj, QDateEdit):
                try:
                    obj.setDate(obj.date().fromString(str(valor), "dd/MM/yyyy"))
                except Exception:
                    pass

            elif isinstance(obj, QDateTimeEdit):
                try:
                    obj.setDateTime(QDateTime.fromString(str(valor), "dd/MM/yyyy hh:mm AP"))
                except Exception:
                    pass

    def crear_datos_generales(self):
        scroll, layout = self.crear_scroll()

        grupo = QGroupBox("DATOS GENERALES")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        grid.addWidget(QLabel("Nombre del adolescente:"), 0, 0)
        grid.addWidget(self.input("nombre"), 0, 1, 1, 3)

        grid.addWidget(QLabel("Carnet Minoridad / NUI:"), 1, 0)
        grid.addWidget(self.input("nui"), 1, 1)

        grid.addWidget(QLabel("# Afiliación:"), 1, 2)
        grid.addWidget(self.input("afiliacion"), 1, 3)

        grid.addWidget(QLabel("Tipo de derechohabiente:"), 2, 0)
        grid.addWidget(
            self.radios_con_otro("tipo_derechohabiente", ["Cotizante", "Beneficiario", "Otro"]),
            2, 1, 1, 3
        )

        grid.addWidget(QLabel("Fecha de nacimiento:"), 3, 0)
        grid.addWidget(self.fecha("fecha_nacimiento"), 3, 1)

        grid.addWidget(QLabel("Edad:"), 3, 2)
        grid.addWidget(self.input("edad"), 3, 3)

        grid.addWidget(QLabel("Lugar de nacimiento:"), 4, 0)
        grid.addWidget(self.input("lugar_nacimiento"), 4, 1)

        grid.addWidget(QLabel("Sexo:"), 4, 2)
        grid.addWidget(self.radios("sexo", ["M", "F"]), 4, 3)

        grid.addWidget(QLabel("Dirección:"), 5, 0)
        grid.addWidget(self.input("direccion"), 5, 1, 1, 3)

        grid.addWidget(QLabel("Municipio:"), 6, 0)
        grid.addWidget(self.input("municipio"), 6, 1)

        grid.addWidget(QLabel("Departamento:"), 6, 2)
        grid.addWidget(self.input("departamento"), 6, 3)

        grid.addWidget(QLabel("Procedencia:"), 7, 0)
        grid.addWidget(self.radios("procedencia", ["Urbano", "Rural"]), 7, 1)

        grid.addWidget(QLabel("Estado civil:"), 7, 2)
        grid.addWidget(self.radios("estado_civil", ["Soltero", "Casado", "Acompañado", "Separado"]), 7, 3)

        grid.addWidget(QLabel("Teléfono celular:"), 8, 0)
        grid.addWidget(self.input("telefono_celular"), 8, 1)

        grid.addWidget(QLabel("Correo electrónico:"), 8, 2)
        grid.addWidget(self.input("correo"), 8, 3)

        grid.addWidget(QLabel("Teléfono casa:"), 9, 0)
        grid.addWidget(self.input("telefono_casa"), 9, 1)

        layout.addWidget(grupo)
        layout.addStretch()
        self.tabs.addTab(scroll, "Datos generales")

    def crear_datos_consulta(self):
        scroll, layout = self.crear_scroll()

        grupo = QGroupBox("DATOS DE LA CONSULTA")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        grid.addWidget(QLabel("Fecha y hora de consulta:"), 0, 0)
        grid.addWidget(self.fecha_hora("fecha_consulta"), 0, 1)

        grid.addWidget(QLabel("Tipo de consulta:"), 1, 0)
        grid.addWidget(self.radios("tipo_consulta", ["Inscripción", "Subsecuente", "Morbilidad", "Referido"]), 1, 1, 1, 3)

        grid.addWidget(QLabel("Médico consultante:"), 2, 0)
        grid.addWidget(self.input("medico_consultante"), 2, 1, 1, 3)

        grid.addWidget(QLabel("Especialidad:"), 3, 0)
        grid.addWidget(
            self.radios_con_otro("especialidad", ["General", "Familiar", "Pediatra", "Otro"]),
            3, 1, 1, 3
        )

        grid.addWidget(QLabel("¿Adolescente viene acompañado?"), 4, 0)
        grid.addWidget(self.radios("viene_acompanado", ["Sí", "No"]), 4, 1)

        grid.addWidget(QLabel("Si respuesta es Sí:"), 5, 0)
        grid.addWidget(
            self.radios_con_otro("acompanante", ["Madre", "Padre", "Pareja", "Otro"]),
            5, 1, 1, 3
        )

        grid.addWidget(QLabel("Consulta por:"), 6, 0)
        grid.addWidget(self.input("consulta_por"), 6, 1, 1, 3)

        grid.addWidget(QLabel("Descripción del motivo de consulta:"), 7, 0)
        grid.addWidget(self.texto("motivo_consulta", 150), 7, 1, 1, 3)

        layout.addWidget(grupo)
        layout.addStretch()
        self.tabs.addTab(scroll, "Datos de consulta")

    def crear_antecedentes_familiares(self):
        scroll, layout = self.crear_scroll()

        grupo = QGroupBox("ANTECEDENTES FAMILIARES")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        items = [
            "Diabetes", "Alergias", "Problemas psicológicos", "Madre/padre adolescente",
            "Obesidad", "Infecciones", "Alcohol y drogas",
            "Antecedentes penales, judiciales o policiales",
            "Cardiovascular (HTA, cardiopatía, etc)", "Cáncer", "Violencia intrafamiliar",
        ]

        for i, item in enumerate(items, 1):
            grid.addWidget(QLabel(f"({i}) {item}:"), i - 1, 0)
            grid.addWidget(self.radios(f"fam_{i}", ["Sí", "No", "No sabe"]), i - 1, 1)

        grid.addWidget(QLabel("Otros datos relevantes:"), 11, 0)
        grid.addWidget(self.texto("familiares_otros", 80), 11, 1)

        grid.addWidget(QLabel('Para las respuestas de "Sí", explique:'), 12, 0)
        grid.addWidget(self.texto("familiares_explique", 100), 12, 1)

        layout.addWidget(grupo)
        layout.addStretch()
        self.tabs.addTab(scroll, "Antecedentes familiares")

    def crear_antecedentes_personales(self):
        scroll, layout = self.crear_scroll()

        grupo = QGroupBox("ANTECEDENTES PERSONALES")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        items = [
            "Historia perinatal de riesgo", "Crecimiento normal", "Desarrollo normal",
            "Posee alergias", "Recibe atención odontológica", "Posee enfermedades crónicas",
            "Posee enfermedades infecto contagiosas",
            "Ha sufrido daños físicos por situaciones eventuales",
            "Accidentes llamativamente frecuentes", "Ha tenido intoxicaciones",
            "Ha tenido cirugías/hospitalizaciones", "Utiliza medicamentos",
            "Tiene problemas relacionados a salud mental", "Es víctima de violencia",
            "Posee antecedentes penales, judiciales o policiales",
        ]

        for i, item in enumerate(items, 1):
            grid.addWidget(QLabel(f"({i}) {item}:"), i - 1, 0)
            grid.addWidget(self.radios(f"per_{i}", ["Sí", "No", "No sabe"]), i - 1, 1)

        layout.addWidget(grupo)

        grupo_vacunas = QGroupBox("VACUNACIÓN")
        grid_v = QGridLayout(grupo_vacunas)
        self.configurar_grid(grid_v)

        grid_v.addWidget(QLabel("Esquema de vacunación completo:"), 0, 0)
        grid_v.addWidget(self.radios("vacunacion_completa", ["Sí", "No"]), 0, 1)

        grid_v.addWidget(QLabel("Vacunas:"), 1, 0)
        grid_v.addWidget(self.checks("vacunas_1", ["BCG", "MMR", "Hepatitis B", "Influenza"]), 1, 1)
        grid_v.addWidget(QLabel(""), 2, 0)
        grid_v.addWidget(self.checks("vacunas_2", ["Pentavalente", "Varicela", "IPV", "Hepatitis A"]), 2, 1)
        grid_v.addWidget(QLabel(""), 3, 0)
        grid_v.addWidget(self.checks("vacunas_3", ["Neumococo", "DT", "Rotavirus", "VPH"]), 3, 1)

        layout.addWidget(grupo_vacunas)

        grupo_disc = QGroupBox("DISCAPACIDAD")
        grid_d = QGridLayout(grupo_disc)
        self.configurar_grid(grid_d)

        grid_d.addWidget(QLabel("¿Posee discapacidad?"), 0, 0)
        grid_d.addWidget(self.radios("discapacidad", ["Sí", "No", "No sabe"]), 0, 1)

        grid_d.addWidget(QLabel("Tipo de discapacidad:"), 1, 0)
        grid_d.addWidget(self.checks("discapacidad_1", ["Motora", "Visual", "Auditiva", "Lenguaje"]), 1, 1)

        grid_d.addWidget(QLabel(""), 2, 0)
        grid_d.addWidget(
            self.checks_con_otra(
                "discapacidad_2",
                ["Mental", "Trastornos del aprendizaje", "Trastornos de conducta", "Otra"]
            ),
            2, 1
        )

        grid_d.addWidget(QLabel("Otros datos relevantes:"), 3, 0)
        grid_d.addWidget(self.texto("personales_otros", 80), 3, 1)

        grid_d.addWidget(QLabel('Para respuestas de "Sí/No", explique:'), 4, 0)
        grid_d.addWidget(self.texto("personales_explique", 100), 4, 1)

        layout.addWidget(grupo_disc)
        layout.addStretch()
        self.tabs.addTab(scroll, "Antecedentes personales")

    def crear_vivienda_familia(self):
        scroll, layout = self.crear_scroll()

        grupo = QGroupBox("VIVIENDA")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        grid.addWidget(QLabel("Vivienda:"), 0, 0)
        grid.addWidget(
            self.radios_con_otro(
                "vivienda",
                ["Vive solo", "Casa familiar", "Situación de calle", "Institución", "Privado de libertad", "Otro"]
            ),
            0, 1, 1, 5
        )

        grid.addWidget(QLabel("Energía eléctrica:"), 1, 0)
        grid.addWidget(self.radios("energia_electrica", ["Sí", "No"]), 1, 1)

        grid.addWidget(QLabel("Hacinamiento:"), 1, 2)
        grid.addWidget(self.radios("hacinamiento", ["Sí", "No"]), 1, 3)

        grid.addWidget(QLabel("Agua potable:"), 1, 4)
        grid.addWidget(self.radios("agua_potable", ["Sí", "No"]), 1, 5)

        grid.addWidget(QLabel("Sistema aguas negras:"), 2, 0)
        grid.addWidget(self.radios("aguas_negras", ["Sí", "No"]), 2, 1)

        layout.addWidget(grupo)

        grupo2 = QGroupBox("CONVIVENCIA EN EL HOGAR")
        grid2 = QGridLayout(grupo2)
        self.configurar_grid(grid2)

        grid2.addWidget(QLabel("Persona"), 0, 0)
        grid2.addWidget(QLabel("En la casa"), 0, 1)
        grid2.addWidget(QLabel("En el cuarto"), 0, 2)
        grid2.addWidget(QLabel("Comparte la cama"), 0, 3)

        convivientes = [
            "Madre", "Padre", "Madrastra", "Padrastro",
            "Hermanos: cantidad", "Pareja", "Hijos", "Otros"
        ]

        for fila, persona in enumerate(convivientes, start=1):
            clave = persona.lower().replace(":", "").replace(" ", "_").replace("/", "_")

            grid2.addWidget(QLabel(persona), fila, 0)
            grid2.addWidget(self.check_unico(f"{clave}_en_la_casa"), fila, 1)
            grid2.addWidget(self.check_unico(f"{clave}_en_el_cuarto"), fila, 2)
            grid2.addWidget(self.check_unico(f"{clave}_comparte_la_cama"), fila, 3)

        layout.addWidget(grupo2)

        grupo3 = QGroupBox("NIVEL EDUCATIVO TUTORES / PAREJA")
        grid3 = QGridLayout(grupo3)
        self.configurar_grid(grid3)

        grid3.addWidget(QLabel("Persona"), 0, 0)
        grid3.addWidget(QLabel("Ninguno"), 0, 1)
        grid3.addWidget(QLabel("Básica"), 0, 2)
        grid3.addWidget(QLabel("Superior"), 0, 3)
        grid3.addWidget(QLabel("Grado alcanzado"), 0, 4)

        personas_educacion = ["Madre/tutor", "Padre/tutor", "Pareja"]

        for fila, persona in enumerate(personas_educacion, start=1):
            clave = persona.lower().replace("/", "_").replace(" ", "_")

            grid3.addWidget(QLabel(persona), fila, 0)
            grid3.addWidget(self.check_unico(f"{clave}_educacion_ninguno"), fila, 1)
            grid3.addWidget(self.check_unico(f"{clave}_educacion_basica"), fila, 2)
            grid3.addWidget(self.check_unico(f"{clave}_educacion_superior"), fila, 3)
            grid3.addWidget(self.input(f"{clave}_grado_alcanzado"), fila, 4)

        layout.addWidget(grupo3)

        grupo4 = QGroupBox("TRABAJO TUTORES / PAREJA")
        grid4 = QGridLayout(grupo4)
        self.configurar_grid(grid4)

        grid4.addWidget(QLabel("Persona"), 0, 0)
        grid4.addWidget(QLabel("Ninguno"), 0, 1)
        grid4.addWidget(QLabel("Estable"), 0, 2)
        grid4.addWidget(QLabel("No estable"), 0, 3)
        grid4.addWidget(QLabel("Ocupación"), 0, 4)

        personas_trabajo = ["Madre/tutor", "Padre/tutor", "Pareja"]

        for fila, persona in enumerate(personas_trabajo, start=1):
            clave = persona.lower().replace("/", "_").replace(" ", "_")

            grid4.addWidget(QLabel(persona), fila, 0)
            grid4.addWidget(self.check_unico(f"{clave}_trabajo_ninguno"), fila, 1)
            grid4.addWidget(self.check_unico(f"{clave}_trabajo_estable"), fila, 2)
            grid4.addWidget(self.check_unico(f"{clave}_trabajo_no_estable"), fila, 3)
            grid4.addWidget(self.input(f"{clave}_ocupacion"), fila, 4)

        layout.addWidget(grupo4)

        grupo5 = QGroupBox("PERCEPCIÓN DEL ADOLESCENTE SOBRE SU FAMILIA")
        grid5 = QGridLayout(grupo5)
        self.configurar_grid(grid5)

        grid5.addWidget(QLabel("Percepción:"), 0, 0)
        grid5.addWidget(self.radios("percepcion_familia", ["Buena", "Regular", "Mala", "No hay relación"]), 0, 1)

        grid5.addWidget(QLabel("Observaciones:"), 1, 0)
        grid5.addWidget(self.texto("observaciones_familia", 90), 1, 1)

        grid5.addWidget(QLabel("¿Apoyo social o subsidio?"), 2, 0)
        grid5.addWidget(self.radios("apoyo_social", ["Sí", "No", "No sabe"]), 2, 1)

        grid5.addWidget(QLabel("Tipo:"), 3, 0)
        grid5.addWidget(self.input("tipo_apoyo"), 3, 1)

        layout.addWidget(grupo5)

        layout.addStretch()
        self.tabs.addTab(scroll, "Vivienda y familia")


    def habilitar_campos_por_radio(self, nombre_radio, campos_a_habilitar):
        grupo = self.campos.get(nombre_radio)
        if not isinstance(grupo, QButtonGroup):
            return

        def limpiar_objeto(obj):
            if isinstance(obj, QLineEdit):
                obj.clear()
            elif isinstance(obj, QTextEdit):
                obj.clear()
            elif isinstance(obj, QButtonGroup):
                obj.setExclusive(False)
                for boton_radio in obj.buttons():
                    boton_radio.setChecked(False)
                obj.setExclusive(True)
            elif isinstance(obj, QCheckBox):
                obj.setChecked(False)
            elif isinstance(obj, list):
                for cb in obj:
                    cb.setChecked(False)

        def cambiar_estado(obj, activar):
            if isinstance(obj, (QLineEdit, QTextEdit, QDateEdit, QDateTimeEdit, QCheckBox)):
                obj.setEnabled(activar)
                if not activar:
                    limpiar_objeto(obj)
            elif isinstance(obj, QButtonGroup):
                for boton_radio in obj.buttons():
                    boton_radio.setEnabled(activar)
                if not activar:
                    limpiar_objeto(obj)
            elif isinstance(obj, list):
                for cb in obj:
                    cb.setEnabled(activar)
                    if not activar:
                        cb.setChecked(False)

        def actualizar():
            boton = grupo.checkedButton()
            activar = boton is not None and boton.text() == "Sí"
            for nombre_campo in campos_a_habilitar:
                obj = self.campos.get(nombre_campo)
                if obj is not None:
                    cambiar_estado(obj, activar)

        for boton in grupo.buttons():
            boton.toggled.connect(actualizar)

        actualizar()

    def crear_educacion_trabajo(self):
        scroll, layout = self.crear_scroll()

        grupo = QGroupBox("EDUCACIÓN")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        grid.addWidget(QLabel("Estudia:"), 0, 0)
        grid.addWidget(self.radios("estudia", ["Sí", "No"]), 0, 1)

        grid.addWidget(QLabel('Si "Sí", centro al que asiste:'), 1, 0)
        grid.addWidget(self.input("centro_estudio"), 1, 1, 1, 3)

        grid.addWidget(QLabel('Si "No", motivo:'), 2, 0)
        grid.addWidget(self.input("motivo_no_estudia"), 2, 1, 1, 3)

        grid.addWidget(QLabel("Nivel escolar actual:"), 3, 0)
        grid.addWidget(self.radios("nivel_escolar", ["Ninguno", "Básico", "Superior", "Educación no formal"]), 3, 1, 1, 3)

        grid.addWidget(QLabel("Grado actual:"), 4, 0)
        grid.addWidget(self.input("grado_actual"), 4, 1)

        grid.addWidget(QLabel("¿Ha repetido años?"), 5, 0)
        grid.addWidget(self.radios("ha_repetido", ["Sí", "No"]), 5, 1)

        grid.addWidget(QLabel("Causa:"), 6, 0)
        grid.addWidget(self.input("causa_repetido"), 6, 1, 1, 3)

        grid.addWidget(QLabel("Deserción / Exclusión:"), 7, 0)
        grid.addWidget(self.radios("desercion", ["Sí", "No"]), 7, 1)

        grid.addWidget(QLabel("Causa:"), 8, 0)
        grid.addWidget(self.input("causa_desercion"), 8, 1, 1, 3)

        grid.addWidget(QLabel("Problemas en la escuela:"), 9, 0)
        grid.addWidget(self.radios("problemas_escuela", ["Sí", "No"]), 9, 1)

        grid.addWidget(QLabel('Si respuesta es "Sí":'), 10, 0)
        grid.addWidget(self.radios_con_otro("tipo_problema_escuela", ["Violencia", "Falta de adaptación", "Falta de aceptación", "Otro"]), 10, 1, 1, 3)

        layout.addWidget(grupo)

        grupo_trabajo = QGroupBox("TRABAJO")
        grid_t = QGridLayout(grupo_trabajo)
        self.configurar_grid(grid_t)

        grid_t.addWidget(QLabel("Trabaja:"), 0, 0)
        grid_t.addWidget(self.radios("trabaja", ["Sí", "No"]), 0, 1)

        grid_t.addWidget(QLabel("Edad inicio trabajo:"), 1, 0)
        grid_t.addWidget(self.input("edad_inicio_trabajo"), 1, 1)

        grid_t.addWidget(QLabel("Horas de trabajo por semana:"), 2, 0)
        grid_t.addWidget(self.input("horas_trabajo_semana"), 2, 1)

        grid_t.addWidget(QLabel("Días de trabajo:"), 1, 2)
        grid_t.addWidget(self.radios_con_otro("dias_trabajo", ["Todos semana", "Lun-Vie", "Fin de semana", "Otro"]), 1, 3)

        grid_t.addWidget(QLabel("Horario de trabajo:"), 2, 2)
        grid_t.addWidget(self.radios_con_otro("horario_trabajo", ["Mañana", "Tarde", "Noche", "Otro"]), 2, 3)

        grid_t.addWidget(QLabel("Trabajo legalizado:"), 3, 0)
        grid_t.addWidget(self.radios("trabajo_legalizado", ["Sí", "No"]), 3, 1)

        grid_t.addWidget(QLabel('Si respuesta es "No", explique:'), 3, 2)
        grid_t.addWidget(self.input("trabajo_no_explique"), 3, 3)

        grid_t.addWidget(QLabel("Razón de trabajo:"), 4, 0)
        grid_t.addWidget(self.radios_con_otro("razon_trabajo", ["Indispensable para su subsistencia o de la familia", "Autonomía", "Obligado", "Otro"]), 4, 1, 1, 3)

        grid_t.addWidget(QLabel("Observaciones:"), 5, 0)
        grid_t.addWidget(self.texto("trabajo_observaciones", 80), 5, 1, 1, 3)

        layout.addWidget(grupo_trabajo)

        self.habilitar_campos_por_radio("trabaja", [
            "edad_inicio_trabajo", "horas_trabajo_semana", "dias_trabajo", "dias_trabajo_otro",
            "horario_trabajo", "horario_trabajo_otro", "trabajo_legalizado", "trabajo_no_explique",
            "razon_trabajo", "razon_trabajo_otro", "trabajo_observaciones"
        ])

        layout.addStretch()
        self.tabs.addTab(scroll, "Educación y trabajo")

    def crear_habitos_vida_social(self):
        scroll, layout = self.crear_scroll()

        grupo = QGroupBox("HÁBITOS Y VIDA SOCIAL")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        grid.addWidget(QLabel("Sueño:"), 0, 0)
        grid.addWidget(self.radios("sueno", ["Normal", "Anormal"]), 0, 1)

        grid.addWidget(QLabel("Horas:"), 0, 2)
        grid.addWidget(self.input("sueno_horas"), 0, 3)

        grid.addWidget(QLabel("Alimentación adecuada:"), 1, 0)
        grid.addWidget(self.radios("alimentacion_adecuada", ["Sí", "No"]), 1, 1)

        grid.addWidget(QLabel('Si es "No", explique:'), 1, 2)
        grid.addWidget(self.input("alimentacion_no_explique"), 1, 3)

        grid.addWidget(QLabel("Comidas por día:"), 2, 0)
        grid.addWidget(self.input("comidas_por_dia"), 2, 1)

        grid.addWidget(QLabel("Cuántas comidas al día son con familia, explique:"), 2, 2)
        grid.addWidget(self.input("comidas_con_familia_explique"), 2, 3)

        layout.addWidget(grupo)

        grupo_tabaco = QGroupBox("TABAQUISMO")
        grid_tabaco = QGridLayout(grupo_tabaco)
        self.configurar_grid(grid_tabaco)

        grid_tabaco.addWidget(QLabel("Tabaquismo:"), 0, 0)
        grid_tabaco.addWidget(self.radios("tabaquismo", ["Sí", "No"]), 0, 1)

        grid_tabaco.addWidget(QLabel("Edad de inicio:"), 0, 2)
        grid_tabaco.addWidget(self.input("tabaquismo_edad_inicio"), 0, 3)

        grid_tabaco.addWidget(QLabel("Es frecuente:"), 1, 0)
        grid_tabaco.addWidget(self.radios("tabaquismo_frecuente", ["Sí", "No"]), 1, 1)

        grid_tabaco.addWidget(QLabel('Si es "Sí", explique:'), 1, 2)
        grid_tabaco.addWidget(self.input("tabaquismo_si_explique"), 1, 3)

        layout.addWidget(grupo_tabaco)

        grupo_alcohol = QGroupBox("ALCOHOLISMO")
        grid_alcohol = QGridLayout(grupo_alcohol)
        self.configurar_grid(grid_alcohol)

        grid_alcohol.addWidget(QLabel("Alcoholismo:"), 0, 0)
        grid_alcohol.addWidget(self.radios("alcoholismo", ["Sí", "No"]), 0, 1)

        grid_alcohol.addWidget(QLabel("Edad de inicio:"), 0, 2)
        grid_alcohol.addWidget(self.input("alcoholismo_edad_inicio"), 0, 3)

        grid_alcohol.addWidget(QLabel("Es frecuente:"), 1, 0)
        grid_alcohol.addWidget(self.radios("alcoholismo_frecuente", ["Sí", "No"]), 1, 1)

        grid_alcohol.addWidget(QLabel('Si es "Sí", explique:'), 1, 2)
        grid_alcohol.addWidget(self.input("alcoholismo_si_explique"), 1, 3)

        grid_alcohol.addWidget(QLabel("Episodios de intoxicación:"), 2, 0)
        grid_alcohol.addWidget(self.radios("episodios_intoxicacion", ["Sí", "No"]), 2, 1)

        layout.addWidget(grupo_alcohol)

        grupo_sustancia = QGroupBox("OTRA SUSTANCIA")
        grid_sustancia = QGridLayout(grupo_sustancia)
        self.configurar_grid(grid_sustancia)

        grid_sustancia.addWidget(QLabel("Otra sustancia:"), 0, 0)
        grid_sustancia.addWidget(self.radios("otra_sustancia", ["Sí", "No"]), 0, 1)

        grid_sustancia.addWidget(QLabel("Edad de inicio:"), 0, 2)
        grid_sustancia.addWidget(self.input("otra_sustancia_edad_inicio"), 0, 3)

        grid_sustancia.addWidget(QLabel("Es frecuente:"), 1, 0)
        grid_sustancia.addWidget(self.radios("otra_sustancia_frecuente", ["Sí", "No"]), 1, 1)

        grid_sustancia.addWidget(QLabel('Si es "Sí", explique:'), 1, 2)
        grid_sustancia.addWidget(self.input("otra_sustancia_si_explique"), 1, 3)

        grid_sustancia.addWidget(QLabel("¿Cuál?"), 2, 0)
        grid_sustancia.addWidget(self.input("otra_sustancia_cual"), 2, 1, 1, 3)

        layout.addWidget(grupo_sustancia)

        grupo_obs = QGroupBox("OBSERVACIONES")
        grid_obs = QGridLayout(grupo_obs)
        self.configurar_grid(grid_obs)
        grid_obs.addWidget(QLabel("Observaciones:"), 0, 0)
        grid_obs.addWidget(self.texto("habitos_vida_social_observaciones", 90), 0, 1)
        layout.addWidget(grupo_obs)

        self.habilitar_campos_por_radio("tabaquismo", ["tabaquismo_edad_inicio", "tabaquismo_frecuente", "tabaquismo_si_explique"])
        self.habilitar_campos_por_radio("alcoholismo", ["alcoholismo_edad_inicio", "alcoholismo_frecuente", "alcoholismo_si_explique", "episodios_intoxicacion"])
        self.habilitar_campos_por_radio("otra_sustancia", ["otra_sustancia_edad_inicio", "otra_sustancia_frecuente", "otra_sustancia_si_explique", "otra_sustancia_cual"])

        layout.addStretch()
        self.tabs.addTab(scroll, "Hábitos y vida social")

    def crear_gineco_urologico(self):
        scroll, layout = self.crear_scroll()

        grupo = QGroupBox("GINECO-UROLÓGICO")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        grid.addWidget(QLabel("Menarca:"), 0, 0)
        grid.addWidget(self.radios("menarca", ["Sí", "No"]), 0, 1)
        grid.addWidget(QLabel("Edad:"), 0, 2)
        grid.addWidget(self.input("menarca_edad"), 0, 3)
        grid.addWidget(QLabel("Fecha de última regla:"), 0, 4)
        grid.addWidget(self.fecha("fecha_ultima_regla"), 0, 5)

        grid.addWidget(QLabel("Ciclos menstruales regulares:"), 1, 0)
        grid.addWidget(self.radios("ciclos_menstruales_regulares", ["Sí", "No"]), 1, 1)
        grid.addWidget(QLabel("Dismenorrea:"), 1, 2)
        grid.addWidget(self.radios("dismenorrea", ["Sí", "No"]), 1, 3)
        grid.addWidget(QLabel("Flujo patológico:"), 1, 4)
        grid.addWidget(self.radios("flujo_patologico", ["Sí", "No"]), 1, 5)

        grid.addWidget(QLabel("Espermarca:"), 2, 0)
        grid.addWidget(self.radios("espermarca", ["Sí", "No"]), 2, 1)
        grid.addWidget(QLabel("Edad:"), 2, 2)
        grid.addWidget(self.input("espermarca_edad"), 2, 3)
        grid.addWidget(QLabel("Secreción peneana:"), 2, 4)
        grid.addWidget(self.radios("secrecion_peneana", ["Sí", "No"]), 2, 5)

        grid.addWidget(QLabel("¿Ha tenido infecciones?"), 3, 0)
        grid.addWidget(self.radios("ha_tenido_infecciones", ["Sí", "No"]), 3, 1)
        grid.addWidget(QLabel("¿Ha recibido tratamiento?"), 3, 2)
        grid.addWidget(self.radios("ha_recibido_tratamiento", ["Sí", "No"]), 3, 3)
        grid.addWidget(QLabel("¿Cuál?"), 3, 4)
        grid.addWidget(self.input("tratamiento_cual"), 3, 5)

        grid.addWidget(QLabel("Embarazo:"), 4, 0)
        grid.addWidget(self.radios("embarazo", ["Sí", "No"]), 4, 1)
        grid.addWidget(QLabel("Hijos:"), 4, 2)
        grid.addWidget(self.radios("hijos", ["Sí", "No"]), 4, 3)
        grid.addWidget(QLabel("Abortos:"), 4, 4)
        grid.addWidget(self.radios("abortos", ["Sí", "No"]), 4, 5)

        grid.addWidget(QLabel("Observaciones:"), 5, 0)
        grid.addWidget(self.texto("gineco_urologico_observaciones", 90), 5, 1, 1, 5)

        layout.addWidget(grupo)
        self.habilitar_campos_por_radio("menarca", ["menarca_edad", "fecha_ultima_regla", "ciclos_menstruales_regulares", "dismenorrea", "flujo_patologico"])
        self.habilitar_campos_por_radio("espermarca", ["espermarca_edad", "secrecion_peneana"])
        self.habilitar_campos_por_radio("ha_tenido_infecciones", ["ha_recibido_tratamiento", "tratamiento_cual"])
        layout.addStretch()
        self.tabs.addTab(scroll, "Gineco-urológico")

    def crear_sexualidad(self):
        scroll, layout = self.crear_scroll()

        grupo = QGroupBox("SEXUALIDAD")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        grid.addWidget(QLabel("Pareja sexual:"), 0, 0)
        grid.addWidget(self.radios("pareja_sexual", ["Pareja única", "Más de una pareja", "No"]), 0, 1, 1, 3)

        grid.addWidget(QLabel("Edad de inicio de relaciones sexuales:"), 1, 0)
        grid.addWidget(self.input("edad_inicio_relaciones_sexuales"), 1, 1)

        grid.addWidget(QLabel("Ha presentado dificultades en la relación sexual:"), 1, 2)
        grid.addWidget(self.radios("dificultades_relacion_sexual", ["Sí", "No"]), 1, 3)

        grid.addWidget(QLabel("Inicio de métodos anticonceptivos:"), 2, 0)
        grid.addWidget(self.radios("inicio_metodos_anticonceptivos", ["Sí", "No"]), 2, 1)

        grid.addWidget(QLabel("Ha recibido consejería:"), 2, 2)
        grid.addWidget(self.radios("ha_recibido_consejeria", ["Sí", "No"]), 2, 3)

        grid.addWidget(QLabel("Métodos anticonceptivos que utiliza:"), 3, 0)
        grid.addWidget(
            self.checks("metodos_anticonceptivos", [
                "Implante", "Inyectable", "ACO", "Otro hormonal", "Otro método barrera",
                "Ritmo", "DIU", "ECB", "Abstinencia"
            ]),
            3, 1, 1, 3
        )

        grid.addWidget(QLabel("¿Uso de condón?"), 4, 0)
        grid.addWidget(self.radios("uso_condon", ["Sí", "No"]), 4, 1)

        grid.addWidget(QLabel("¿Ha utilizado ACO de emergencia?"), 4, 2)
        grid.addWidget(self.radios("aco_emergencia", ["Sí", "No"]), 4, 3)

        grid.addWidget(QLabel("¿Ha identificado alto riesgo reproductivo?"), 5, 0)
        grid.addWidget(self.radios("alto_riesgo_reproductivo", ["Sí", "No"]), 5, 1)

        grid.addWidget(QLabel('Si es "Sí", explique:'), 5, 2)
        grid.addWidget(self.input("alto_riesgo_reproductivo_explique"), 5, 3)

        grid.addWidget(QLabel("Referencia a clínica de alto riesgo reproductivo:"), 6, 0)
        grid.addWidget(self.radios("referencia_clinica_alto_riesgo", ["Sí", "No"]), 6, 1)

        grid.addWidget(QLabel('Si es "No", explique:'), 6, 2)
        grid.addWidget(self.input("referencia_clinica_no_explique"), 6, 3)

        grid.addWidget(QLabel("Observaciones:"), 7, 0)
        grid.addWidget(self.texto("sexualidad_observaciones", 90), 7, 1, 1, 3)

        layout.addWidget(grupo)
        layout.addStretch()
        self.tabs.addTab(scroll, "Sexualidad")

    def crear_situacion_psicoemocional(self):
        scroll, layout = self.crear_scroll()

        grupo = QGroupBox("SITUACIÓN PSICOEMOCIONAL")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        grid.addWidget(QLabel("Percepción de su imagen corporal:"), 0, 0)
        grid.addWidget(self.radios("percepcion_imagen_corporal", ["Conforme", "Crea preocupación", "Impide relación con los demás"]), 0, 1, 1, 3)

        grid.addWidget(QLabel("Estado de ánimo:"), 1, 0)
        grid.addWidget(self.radios_con_otro("estado_animo", ["Alegre", "Ansioso", "Triste", "Angustiado", "Retraído", "Hostil", "Otro"]), 1, 1, 1, 3)

        grid.addWidget(QLabel("Vida con proyecto:"), 2, 0)
        grid.addWidget(self.radios("vida_con_proyecto", ["Claro", "Confuso", "Ausente"]), 2, 1)

        grid.addWidget(QLabel("Uso diario de dispositivos electrónicos:"), 2, 2)
        grid.addWidget(self.radios("uso_diario_dispositivos", ["< 2 horas", "2-5 horas", "> 5 horas"]), 2, 3)

        grid.addWidget(QLabel("Persona adulto referente - Nombre:"), 3, 0)
        grid.addWidget(self.input("adulto_referente_nombre"), 3, 1)

        grid.addWidget(QLabel("Parentesco:"), 4, 0)
        grid.addWidget(self.input("adulto_referente_parentesco"), 4, 1)

        grid.addWidget(QLabel("Cel:"), 5, 0)
        grid.addWidget(self.input("adulto_referente_cel"), 5, 1)

        grid.addWidget(QLabel("Observaciones:"), 6, 0)
        grid.addWidget(self.texto("psicoemocional_observaciones", 90), 6, 1, 1, 3)

        layout.addWidget(grupo)
        layout.addStretch()
        self.tabs.addTab(scroll, "Situación psicoemocional")

    def crear_examen_fisico(self):
        scroll, layout = self.crear_scroll()

        grupo = QGroupBox("EXAMEN FÍSICO")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        grid.addWidget(QLabel("Peso:"), 0, 0)
        grid.addWidget(self.input("peso"), 0, 1)
        grid.addWidget(QLabel("Talla:"), 1, 0)
        grid.addWidget(self.input("talla"), 1, 1)
        grid.addWidget(QLabel("IMC:"), 0, 2)
        grid.addWidget(self.input("imc"), 0, 3)

        grid.addWidget(QLabel("Estado nutricional:"), 1, 2)
        grid.addWidget(self.radios("estado_nutricional", ["Obesidad", "Sobrepeso", "Normal", "Delgadez", "Delgadez severa"]), 1, 3, 1, 3)

        grid.addWidget(QLabel("Talla para la edad:"), 2, 0)
        grid.addWidget(self.radios("talla_para_edad", ["Alta", "Normal", "Retardo", "Retardo severo"]), 2, 1, 1, 2)

        grid.addWidget(QLabel("Presión arterial:"), 2, 3)
        grid.addWidget(self.input("presion_arterial"), 2, 4)
        grid.addWidget(QLabel("Frecuencia cardíaca:"), 3, 0)
        grid.addWidget(self.input("frecuencia_cardiaca"), 3, 1)
        grid.addWidget(QLabel("Temperatura:"), 3, 2)
        grid.addWidget(self.input("temperatura"), 3, 3)

        partes = [
            "Cabeza", "Agudeza visual ojos", "Oídos", "Boca y dientes", "Cuello y tiroides",
            "Tórax y mamas", "Cardiopulmonar", "Abdomen", "Genitourinario", "Columna",
            "Extremidades superiores", "Extremidades inferiores", "Neurológico", "Sistema tegumentario"
        ]

        fila = 4
        for i, parte in enumerate(partes, 1):
            clave = parte.lower().replace(" ", "_").replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u")
            grid.addWidget(QLabel(f"({i}) {parte}:"), fila, 0)
            grid.addWidget(self.radios(f"examen_{clave}", ["Normal", "Anormal"]), fila, 1)
            grid.addWidget(QLabel("Explique:"), fila, 2)
            grid.addWidget(self.input(f"examen_{clave}_explique"), fila, 3, 1, 3)
            fila += 1

        grupo_tanner = QGroupBox("TANNER")
        grid_tanner = QGridLayout(grupo_tanner)
        self.configurar_grid(grid_tanner)
        grid_tanner.addWidget(QLabel("Mamas:"), 0, 0)
        grid_tanner.addWidget(self.input("tanner_mamas"), 0, 1)
        grid_tanner.addWidget(QLabel("Genitales:"), 0, 2)
        grid_tanner.addWidget(self.input("tanner_genitales"), 0, 3)
        grid_tanner.addWidget(QLabel("Vello púbico:"), 1, 0)
        grid_tanner.addWidget(self.input("tanner_vello_pubico"), 1, 1)
        layout.addWidget(grupo)
        layout.addWidget(grupo_tanner)

        grupo_violencia = QGroupBox("TAMIZAJE DE VIOLENCIA")
        grid_v = QGridLayout(grupo_violencia)
        self.configurar_grid(grid_v)
        grid_v.addWidget(QLabel("¿Ha identificado signos de violencia?"), 0, 0)
        grid_v.addWidget(self.radios("signos_violencia", ["Sí", "No"]), 0, 1)
        grid_v.addWidget(QLabel('Si es "Sí", explique:'), 0, 2)
        grid_v.addWidget(self.input("signos_violencia_explique"), 0, 3)
        grid_v.addWidget(QLabel("Realizar reporte a junta de protección:"), 1, 0)
        grid_v.addWidget(self.radios("reporte_junta_proteccion", ["Sí", "No"]), 1, 1)
        grid_v.addWidget(QLabel('Si es "No", explique:'), 1, 2)
        grid_v.addWidget(self.input("reporte_junta_no_explique"), 1, 3)
        grid_v.addWidget(QLabel("Observaciones:"), 2, 0)
        grid_v.addWidget(self.texto("examen_fisico_observaciones", 80), 2, 1, 1, 3)
        layout.addWidget(grupo_violencia)

        layout.addStretch()
        self.tabs.addTab(scroll, "Examen físico")

    def crear_impresion_plan_referencias(self):
        scroll, layout = self.crear_scroll()

        grupo_impresion = QGroupBox("IMPRESIÓN DIAGNÓSTICA")
        grid_i = QGridLayout(grupo_impresion)
        self.configurar_grid(grid_i)
        grid_i.addWidget(QLabel("Impresión diagnóstica:"), 0, 0)
        grid_i.addWidget(self.texto("impresion_diagnostica", 90), 0, 1)
        layout.addWidget(grupo_impresion)

        grupo_factores = QGroupBox("FACTORES DE RIESGO PSICOSOCIALES")
        grid_f = QGridLayout(grupo_factores)
        self.configurar_grid(grid_f)
        grid_f.addWidget(QLabel("Componentes de historia clínica:"), 0, 0)
        grid_f.addWidget(self.checks("componentes_historia_clinica", [
            "Antecedentes personales", "Antecedentes familiares", "Vivienda y familia",
            "Educación y trabajo", "Hábitos y vida social", "Gineco-urológico",
            "Sexualidad", "Situación psicoemocional"
        ]), 0, 1)
        grid_f.addWidget(QLabel("Factores de riesgo identificados:"), 1, 0)
        grid_f.addWidget(self.texto("factores_riesgo_identificados", 90), 1, 1)
        layout.addWidget(grupo_factores)

        grupo_plan = QGroupBox("PRESCRIPCIONES Y PLAN")
        grid_p = QGridLayout(grupo_plan)
        self.configurar_grid(grid_p)
        grid_p.addWidget(QLabel("Prescripciones:"), 0, 0)
        grid_p.addWidget(self.texto("prescripciones", 90), 0, 1)
        grid_p.addWidget(QLabel("Plan:"), 1, 0)
        grid_p.addWidget(self.texto("plan", 90), 1, 1)
        layout.addWidget(grupo_plan)

        grupo_ref = QGroupBox("REFERENCIAS Y REMISIONES")
        grid_r = QGridLayout(grupo_ref)
        self.configurar_grid(grid_r)
        grid_r.addWidget(QLabel("Referencias:"), 0, 0)
        grid_r.addWidget(self.checks("referencias", ["Odontología", "Nutrición", "Salud mental", "Grupos de apoyo", "Otra"]), 0, 1)
        grid_r.addWidget(QLabel("Especialidades - Centro:"), 1, 0)
        grid_r.addWidget(self.input("isss_centro"), 1, 1)
        grid_r.addWidget(QLabel("Especialidad:"), 1, 2)
        grid_r.addWidget(self.input("isss_especialidad"), 1, 3)
        grid_r.addWidget(QLabel("Centro externo:"), 2, 0)
        grid_r.addWidget(self.input("minsal_centro"), 2, 1)
        grid_r.addWidget(QLabel("Especialidad:"), 2, 2)
        grid_r.addWidget(self.input("minsal_especialidad"), 2, 3)
        grid_r.addWidget(QLabel("Próxima cita:"), 3, 0)
        grid_r.addWidget(self.fecha("proxima_cita"), 3, 1)
        grid_r.addWidget(QLabel("Nombre y firma del responsable:"), 4, 0)
        grid_r.addWidget(self.input("responsable_nombre_firma"), 4, 1, 1, 3)
        layout.addWidget(grupo_ref)

        layout.addStretch()
        self.tabs.addTab(scroll, "Plan y referencias")

    def obtener_valor(self, campo):
        obj = self.campos[campo]

        if isinstance(obj, QLineEdit):
            return obj.text()

        if isinstance(obj, QDateEdit):
            return obj.date().toString("dd/MM/yyyy")

        if isinstance(obj, QDateTimeEdit):
            return obj.dateTime().toString("dd/MM/yyyy hh:mm AP")

        if isinstance(obj, QTextEdit):
            return obj.toPlainText()

        if isinstance(obj, QButtonGroup):
            boton = obj.checkedButton()
            return boton.text() if boton else ""

        if isinstance(obj, QComboBox):
            return obj.currentText()

        if isinstance(obj, QCheckBox):
            return "Sí" if obj.isChecked() else ""

        if isinstance(obj, list):
            return ", ".join(cb.text() for cb in obj if cb.isChecked())

        return ""

    def obtener_todos_los_datos(self):
        return {nombre: self.obtener_valor(nombre) for nombre in self.campos}

    def guardar(self):
        datos = self.obtener_todos_los_datos()

        if not datos.get("nombre", "").strip():
            QMessageBox.warning(self, "Campo requerido", "Debe ingresar el nombre del adolescente.")
            return

        guardar_adolescente(datos)
        QMessageBox.information(self, "Guardado", "Registro guardado correctamente.")

    def exportar_pdf(self):
        datos = self.obtener_todos_los_datos()

        if not datos.get("nombre", "").strip():
            QMessageBox.warning(self, "Campo requerido", "Debe ingresar el nombre antes de generar PDF.")
            return

        ruta = generar_pdf(datos)
        QMessageBox.information(self, "PDF generado", f"PDF guardado en:\n{ruta}")


    def editar_paciente(self):
        if not self.id_paciente_actual:
            QMessageBox.warning(
                self,
                "Sin paciente cargado",
                "Primero debe buscar y cargar un paciente para poder editarlo."
            )
            return

        datos = self.obtener_todos_los_datos()

        if not datos.get("nombre", "").strip():
            QMessageBox.warning(self, "Campo requerido", "Debe ingresar el nombre del adolescente.")
            return

        actualizar_adolescente(self.id_paciente_actual, datos)

        QMessageBox.information(
            self,
            "Paciente actualizado",
            "Los datos del paciente fueron actualizados correctamente."
        )   

    

    def limpiar(self):
        for obj in self.campos.values():
            if isinstance(obj, QLineEdit):
                obj.clear()

            elif isinstance(obj, QTextEdit):
                obj.clear()

            elif isinstance(obj, QButtonGroup):
                obj.setExclusive(False)
                for boton in obj.buttons():
                    boton.setChecked(False)
                obj.setExclusive(True)

            elif isinstance(obj, QDateTimeEdit):
                obj.setDateTime(QDateTime.currentDateTime())

            elif isinstance(obj, QDateEdit):
                obj.setDate(QDateTime.currentDateTime().date())

            elif isinstance(obj, QCheckBox):
                obj.setChecked(False)

            elif isinstance(obj, list):
                for cb in obj:
                    cb.setChecked(False)

            elif isinstance(obj, QComboBox):
                obj.setCurrentIndex(0)

        self.actualizar_medicos_por_area()
        self.id_paciente_actual = None
        self.btn_editar.setEnabled(False)

    def closeEvent(self, event):
        if self.parent():
            self.parent().show()
        event.accept()