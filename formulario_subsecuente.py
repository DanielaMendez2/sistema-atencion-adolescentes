import os
import sys

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QTextEdit,
    QPushButton, QMessageBox, QGroupBox, QRadioButton, QButtonGroup,
    QGridLayout, QScrollArea, QDateEdit, QDateTimeEdit, QCheckBox,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QDialog,
    QTabWidget
)

from PySide6.QtCore import Qt, QDateTime
from PySide6.QtGui import QPixmap

from database import (
    guardar_subsecuente,
    buscar_subsecuentes,
    obtener_subsecuente_por_id,
    actualizar_subsecuente
)
from pdf_generator import generar_pdf_subsecuente
from doctores import DOCTORES


class FormularioSubsecuenteAdolescentes(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Sistema Adolescentes - Demo")
        self.resize(1050, 720)

        self.campos = {}
        self.color_riesgo_actual = "#2ecc71"
        self.id_registro_actual = None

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
            "CENTRO DE SALUD DEMOSTRATIVO\n"
            "HOJA DE CONTROL SUBSECUENTE ATENCIÓN ADOLESCENTES"
        )
        titulo.setAlignment(Qt.AlignCenter)
        titulo.setStyleSheet("font-size:20px; font-weight:bold; color:#000; padding:8px;")

        self.btn_menu = QPushButton("Menú")
        self.btn_menu.setFixedWidth(100)
        self.btn_menu.clicked.connect(self.volver_menu)

        self.btn_abrir_busqueda = QPushButton("Buscar subsecuente")
        self.btn_abrir_busqueda.setFixedWidth(180)
        self.btn_abrir_busqueda.clicked.connect(self.abrir_busqueda_subsecuente)

        botones_encabezado = QHBoxLayout()
        botones_encabezado.addWidget(self.btn_menu)
        botones_encabezado.addWidget(self.btn_abrir_busqueda)

        encabezado.addWidget(logo)
        encabezado.addWidget(titulo, 1)
        encabezado.addLayout(botones_encabezado)

        principal.addLayout(encabezado)




        self.tabs = QTabWidget()
        principal.addWidget(self.tabs)

        self.crear_datos_generales()
        self.crear_datos_consulta()
        self.crear_educacion_trabajo()
        self.crear_gineco_urologico()
        self.crear_sexualidad()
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
        self.btn_editar.clicked.connect(self.editar)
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

            QLineEdit, QTextEdit, QDateEdit, QDateTimeEdit, QComboBox {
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
        campo.setDate(QDateTime.currentDateTime().date())
        self.campos[nombre] = campo
        return campo

    def fecha_hora(self, nombre):
        campo = QDateTimeEdit()
        campo.setCalendarPopup(True)
        campo.setDateTime(QDateTime.currentDateTime())
        campo.setDisplayFormat("dd/MM/yyyy hh:mm")
        self.campos[nombre] = campo
        return campo

    def combo_area_medica(self):
        combo = QComboBox()
        combo.addItems(list(DOCTORES.keys()))
        self.campos["area_medica"] = combo
        combo.currentTextChanged.connect(self.actualizar_medicos)
        return combo

    def combo_medico_responsable(self):
        combo = QComboBox()
        self.campos["medico_responsable"] = combo
        return combo

    def actualizar_medicos(self):
        area = self.campos["area_medica"].currentText()
        combo_medico = self.campos["medico_responsable"]

        medico_actual = combo_medico.currentText()

        combo_medico.clear()
        combo_medico.addItems(list(DOCTORES.get(area, {}).keys()))

        if medico_actual:
            index = combo_medico.findText(medico_actual)
            if index >= 0:
                combo_medico.setCurrentIndex(index)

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




    def crear_datos_generales(self):
        scroll, layout = self.crear_scroll()

        grupo = QGroupBox("DATOS GENERALES")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        grid.addWidget(QLabel("Área médica:"), 0, 0)
        grid.addWidget(self.combo_area_medica(), 0, 1)

        grid.addWidget(QLabel("Médico responsable:"), 0, 2)
        grid.addWidget(self.combo_medico_responsable(), 0, 3)

        self.actualizar_medicos()

        grid.addWidget(QLabel("Nombre del adolescente:"), 1, 0)
        grid.addWidget(self.input("nombre_adolescente"), 1, 1, 1, 3)

        grid.addWidget(QLabel("Carnet:"), 2, 0)
        grid.addWidget(self.input("carnet"), 2, 1)

        grid.addWidget(QLabel("# Afiliación:"), 2, 2)
        grid.addWidget(self.input("afiliacion"), 2, 3)

        grid.addWidget(QLabel("Edad:"), 3, 0)
        grid.addWidget(self.input("edad"), 3, 1)

        grid.addWidget(QLabel("Sexo:"), 3, 2)
        grid.addWidget(self.radios("sexo", ["M", "F"]), 3, 3)

        grid.addWidget(QLabel("Tipo de derechohabiente:"), 4, 0)
        grid.addWidget(
            self.radios_con_otro("tipo_derechohabiente", ["Cotizante", "Beneficiario", "Otro"]),
            4, 1, 1, 3
        )

        grid.addWidget(QLabel("Fecha de nacimiento:"), 5, 0)
        grid.addWidget(self.fecha("fecha_nacimiento"), 5, 1)

        grid.addWidget(QLabel("Lugar de nacimiento:"), 5, 2)
        grid.addWidget(self.input("lugar_nacimiento"), 5, 3)

        grid.addWidget(QLabel("Dirección:"), 6, 0)
        grid.addWidget(self.input("direccion"), 6, 1, 1, 3)

        grid.addWidget(QLabel("Zona:"), 7, 0)
        grid.addWidget(self.radios("zona", ["Urbano", "Rural"]), 7, 1)

        grid.addWidget(QLabel("Estado civil:"), 7, 2)
        grid.addWidget(self.radios("estado_civil", ["Soltero", "Casado", "Acompañado", "Separado"]), 7, 3)

        grid.addWidget(QLabel("Municipio:"), 8, 0)
        grid.addWidget(self.input("municipio"), 8, 1)

        grid.addWidget(QLabel("Departamento:"), 8, 2)
        grid.addWidget(self.input("departamento"), 8, 3)

        grid.addWidget(QLabel("Teléfono casa:"), 9, 0)
        grid.addWidget(self.input("telefono_casa"), 9, 1)

        grid.addWidget(QLabel("Teléfono celular:"), 9, 2)
        grid.addWidget(self.input("telefono_celular"), 9, 3)

        grid.addWidget(QLabel("Correo electrónico:"), 10, 0)
        grid.addWidget(self.input("correo"), 10, 1, 1, 3)

        layout.addWidget(grupo)
        layout.addStretch()
        self.tabs.addTab(scroll, "Datos generales")




    def crear_datos_consulta(self):
        scroll, layout = self.crear_scroll()

        grupo = QGroupBox("DATOS DE LA CONSULTA")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        grid.addWidget(QLabel("Fecha y hora de consulta:"), 0, 0)
        grid.addWidget(self.fecha_hora("fecha_hora_consulta"), 0, 1)

        grid.addWidget(QLabel("Tipo de consulta:"), 1, 0)
        grid.addWidget(self.radios("tipo_consulta", ["Inscripción", "Subsecuente", "Morbilidad", "Referida"]), 1, 1, 1, 3)

        grid.addWidget(QLabel("Médico consultante:"), 2, 0)
        grid.addWidget(self.input("medico_consultante"), 2, 1, 1, 3)

        grid.addWidget(QLabel("Especialidad:"), 3, 0)
        grid.addWidget(
            self.radios_con_otro("especialidad", ["General", "Familiar", "Pediatra", "Otro"], "Otra especialidad:"),
            3, 1, 1, 3
        )

        grid.addWidget(QLabel("¿Adolescente viene acompañado?"), 4, 0)
        grid.addWidget(self.radios("viene_acompanado", ["Sí", "No"]), 4, 1)

        grid.addWidget(QLabel("Si respuesta es Sí:"), 5, 0)
        grid.addWidget(
            self.radios_con_otro("acompanante", ["Madre", "Padre", "Pareja", "Otro"], "Otro acompañante:"),
            5, 1, 1, 3
        )

        grid.addWidget(QLabel("Consulta por:"), 6, 0)
        grid.addWidget(self.input("consulta_por"), 6, 1, 1, 3)

        grid.addWidget(QLabel("Descripción del motivo de consulta:"), 7, 0)
        grid.addWidget(self.texto("motivo_consulta", 150), 7, 1, 1, 3)

        layout.addWidget(grupo)
        layout.addStretch()
        self.tabs.addTab(scroll, "Datos de consulta")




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
        grid.addWidget(self.radios("nivel_escolar", ["Ninguno", "Básico", "Superior"]), 3, 1, 1, 3)

        grid.addWidget(QLabel("Educación no formal:"), 4, 0)
        grid.addWidget(self.radios("educacion_no_formal", ["Sí", "No"]), 4, 1)

        grid.addWidget(QLabel("Grado actual:"), 4, 2)
        grid.addWidget(self.input("grado_actual"), 4, 3)

        grid.addWidget(QLabel("Deserción / Exclusión:"), 5, 0)
        grid.addWidget(self.radios("desercion", ["Sí", "No"]), 5, 1)

        grid.addWidget(QLabel("Causa:"), 6, 0)
        grid.addWidget(self.input("causa_desercion"), 6, 1, 1, 3)

        grid.addWidget(QLabel("¿Ha repetido años?"), 7, 0)
        grid.addWidget(self.radios("repetido_anios", ["Sí", "No"]), 7, 1)

        grid.addWidget(QLabel("Causa:"), 8, 0)
        grid.addWidget(self.input("causa_repetido"), 8, 1, 1, 3)

        grid.addWidget(QLabel("Problemas en la escuela:"), 9, 0)
        grid.addWidget(self.radios("problemas_escuela", ["Sí", "No"]), 9, 1)

        grid.addWidget(QLabel('Si respondió "Sí":'), 10, 0)
        grid.addWidget(
            self.radios_con_otro(
                "tipo_problema_escuela",
                ["Violencia", "Falta de aceptación", "Falta de adaptación", "Otro"]
            ),
            10, 1, 1, 3
        )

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
        grid_t.addWidget(
            self.radios_con_otro("dias_trabajo", ["Todos", "Lun-Vie", "Fin de semana", "Otro"]),
            1, 3
        )

        grid_t.addWidget(QLabel("Horario de trabajo:"), 2, 2)
        grid_t.addWidget(
            self.radios_con_otro("horario_trabajo", ["Mañana", "Tarde", "Noche", "Otro"]),
            2, 3
        )

        grid_t.addWidget(QLabel("Trabajo legalizado:"), 3, 0)
        grid_t.addWidget(self.radios("trabajo_legalizado", ["Sí", "No"]), 3, 1)

        grid_t.addWidget(QLabel('Si respuesta es "No", explique:'), 3, 2)
        grid_t.addWidget(self.input("explica_no_legalizado"), 3, 3)

        grid_t.addWidget(QLabel("Razón de trabajo:"), 4, 0)
        grid_t.addWidget(
            self.radios_con_otro(
                "razon_trabajo",
                ["Indispensable para subsistencia", "Autonomía", "Obligado", "Otro"]
            ),
            4, 1, 1, 3
        )

        grid_t.addWidget(QLabel("Observaciones:"), 5, 0)
        grid_t.addWidget(self.texto("observaciones_educacion_trabajo", 80), 5, 1, 1, 3)

        layout.addWidget(grupo_trabajo)
        layout.addStretch()
        self.tabs.addTab(scroll, "Educación y trabajo")




    def crear_gineco_urologico(self):
        scroll, layout = self.crear_scroll()

        grupo = QGroupBox("GINECO-UROLÓGICO")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        grid.addWidget(QLabel("Fecha de última regla:"), 0, 0)
        grid.addWidget(self.fecha("fecha_ultima_regla"), 0, 1)

        grid.addWidget(QLabel("Ciclos menstruales regulares:"), 0, 2)
        grid.addWidget(self.radios("ciclos_regulares", ["Sí", "No"]), 0, 3)

        grid.addWidget(QLabel("Dismenorrea:"), 1, 0)
        grid.addWidget(self.radios("dismenorrea", ["Sí", "No"]), 1, 1)

        grid.addWidget(QLabel("¿Flujo patológico?"), 1, 2)
        grid.addWidget(self.radios("flujo_patologico", ["Sí", "No"]), 1, 3)

        grid.addWidget(QLabel("¿Ha tenido infecciones?"), 2, 0)
        grid.addWidget(self.radios("infecciones", ["Sí", "No"]), 2, 1)

        grid.addWidget(QLabel("¿Ha recibido tratamiento?"), 2, 2)
        grid.addWidget(self.radios("tratamiento", ["Sí", "No"]), 2, 3)

        grid.addWidget(QLabel("¿Cuál?"), 3, 0)
        grid.addWidget(self.input("cual_tratamiento"), 3, 1, 1, 3)

        grid.addWidget(QLabel("¿Embarazos?"), 4, 0)
        grid.addWidget(self.radios("embarazos", ["Sí", "No"]), 4, 1)

        grid.addWidget(QLabel("¿Hijos?"), 4, 2)
        grid.addWidget(self.radios("hijos", ["Sí", "No"]), 4, 3)

        grid.addWidget(QLabel("¿Abortos?"), 5, 0)
        grid.addWidget(self.radios("abortos", ["Sí", "No"]), 5, 1)

        grid.addWidget(QLabel("¿Secreción peneana?"), 5, 2)
        grid.addWidget(self.radios("secrecion_peneana", ["Sí", "No"]), 5, 3)

        grid.addWidget(QLabel("Observaciones:"), 6, 0)
        grid.addWidget(self.texto("observaciones_gineco", 90), 6, 1, 1, 3)

        layout.addWidget(grupo)
        layout.addStretch()
        self.tabs.addTab(scroll, "Gineco-urológico")




    def crear_sexualidad(self):
        scroll, layout = self.crear_scroll()

        grupo = QGroupBox("PAREJA SEXUAL")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        grid.addWidget(QLabel("Pareja sexual:"), 0, 0)
        grid.addWidget(self.radios("pareja_sexual", ["Pareja única", "Más de una pareja", "No"]), 0, 1, 1, 3)

        grid.addWidget(QLabel("Edad de inicio de relaciones sexuales:"), 1, 0)
        grid.addWidget(self.input("edad_inicio_relaciones"), 1, 1)

        grid.addWidget(QLabel("Ha presentado dificultades en la relación sexual:"), 1, 2)
        grid.addWidget(self.radios("dificultades_relacion", ["Sí", "No"]), 1, 3)

        grid.addWidget(QLabel("Inicio de métodos anticonceptivos:"), 2, 0)
        grid.addWidget(self.input("inicio_metodos_anticonceptivos"), 2, 1)

        grid.addWidget(QLabel("Ha recibido consejería:"), 2, 2)
        grid.addWidget(self.radios("consejeria", ["Sí", "No"]), 2, 3)

        grid.addWidget(QLabel("Métodos anticonceptivos que utiliza:"), 3, 0)
        grid.addWidget(
            self.checks("metodo_anticonceptivo", [
                "Implante", "Inyectable", "ACO", "Otro hormonal",
                "Método barrera", "Ritmo", "DIU", "EQB", "Abstinencia"
            ]),
            3, 1, 1, 3
        )

        grid.addWidget(QLabel("Uso de condón:"), 4, 0)
        grid.addWidget(self.radios("uso_condon", ["Sí", "No"]), 4, 1)

        grid.addWidget(QLabel("¿Ha utilizado ACO de emergencia?"), 4, 2)
        grid.addWidget(self.radios("aco_emergencia", ["Sí", "No"]), 4, 3)

        grid.addWidget(QLabel("¿Ha identificado alto riesgo reproductivo?"), 5, 0)
        grid.addWidget(self.radios("alto_riesgo_reproductivo", ["Sí", "No"]), 5, 1)

        grid.addWidget(QLabel('Si es "Sí", explique:'), 5, 2)
        grid.addWidget(self.input("explica_alto_riesgo"), 5, 3)

        grid.addWidget(QLabel("Referencia a clínica de alto riesgo reproductivo:"), 6, 0)
        grid.addWidget(self.radios("referencia_clinica_riesgo", ["Sí", "No"]), 6, 1)

        grid.addWidget(QLabel('Si es "No", explique:'), 6, 2)
        grid.addWidget(self.input("explica_no_referencia"), 6, 3)

        grid.addWidget(QLabel("Observaciones:"), 7, 0)
        grid.addWidget(self.texto("observaciones_pareja", 90), 7, 1, 1, 3)

        layout.addWidget(grupo)
        layout.addStretch()
        self.tabs.addTab(scroll, "Sexualidad")




    def crear_examen_fisico(self):
        scroll, layout = self.crear_scroll()

        grupo = QGroupBox("EXAMEN FÍSICO")
        grid = QGridLayout(grupo)
        self.configurar_grid(grid)

        grid.addWidget(QLabel("Peso:"), 0, 0)
        grid.addWidget(self.input("peso"), 0, 1)

        grid.addWidget(QLabel("Talla:"), 0, 2)
        grid.addWidget(self.input("talla"), 0, 3)

        grid.addWidget(QLabel("IMC:"), 1, 0)
        grid.addWidget(self.input("imc"), 1, 1)

        grid.addWidget(QLabel("Estado nutricional:"), 1, 2)
        grid.addWidget(self.radios("estado_nutricional", ["Obesidad", "Sobrepeso", "Normal", "Delgadez", "Delgadez severa"]), 1, 3)

        grid.addWidget(QLabel("Consulta:"), 2, 0)
        grid.addWidget(self.radios("vez_consulta", ["1° vez", "Subsecuente"]), 2, 1)

        grid.addWidget(QLabel("Talla para la edad:"), 2, 2)
        grid.addWidget(self.radios("talla_edad", ["Alta", "Normal", "Retardo", "Retardo severo"]), 2, 3)

        grid.addWidget(QLabel("Presión arterial:"), 3, 0)
        grid.addWidget(self.input("presion_arterial"), 3, 1)

        grid.addWidget(QLabel("Frecuencia cardiaca:"), 3, 2)
        grid.addWidget(self.input("frecuencia_cardiaca"), 3, 3)

        grid.addWidget(QLabel("Temperatura:"), 4, 0)
        grid.addWidget(self.input("temperatura"), 4, 1)

        layout.addWidget(grupo)

        grupo_sistemas = QGroupBox("SISTEMAS")
        grid_s = QGridLayout(grupo_sistemas)
        self.configurar_grid(grid_s)

        sistemas = [
            "Cabeza", "Agudeza visual ojos", "Oídos", "Boca y dientes", "Cuello y tiroides",
            "Tórax y mamas", "Cardiopulmonar", "Abdomen", "Genitourinario", "Columna",
            "Extremidades superiores", "Extremidades inferiores", "Neurológico", "Sistema tegumentario"
        ]

        fila = 0
        for i, sistema in enumerate(sistemas, 1):
            clave = sistema.lower()
            clave = clave.replace(" ", "_").replace("á", "a").replace("é", "e")
            clave = clave.replace("í", "i").replace("ó", "o").replace("ú", "u")

            grid_s.addWidget(QLabel(f"({i}) {sistema}:"), fila, 0)
            grid_s.addWidget(self.radios(f"examen_{clave}", ["Normal", "Anormal"]), fila, 1)

            grid_s.addWidget(QLabel("Explique:"), fila, 2)
            grid_s.addWidget(self.input(f"explique_{clave}"), fila, 3)

            fila += 1

        layout.addWidget(grupo_sistemas)

        grupo_tanner = QGroupBox("TANNER")
        grid_t = QGridLayout(grupo_tanner)
        self.configurar_grid(grid_t)

        grid_t.addWidget(QLabel("Mamas:"), 0, 0)
        grid_t.addWidget(self.input("tanner_mamas"), 0, 1)

        grid_t.addWidget(QLabel("Genitales:"), 0, 2)
        grid_t.addWidget(self.input("tanner_genitales"), 0, 3)

        grid_t.addWidget(QLabel("Vello púbico:"), 1, 0)
        grid_t.addWidget(self.input("tanner_vello_pubico"), 1, 1)

        layout.addWidget(grupo_tanner)

        grupo_violencia = QGroupBox("TAMIZAJE DE VIOLENCIA")
        grid_v = QGridLayout(grupo_violencia)
        self.configurar_grid(grid_v)

        grid_v.addWidget(QLabel("¿Ha identificado signos de violencia?"), 0, 0)
        grid_v.addWidget(self.radios("signos_violencia", ["Sí", "No"]), 0, 1)

        grid_v.addWidget(QLabel('Si es "Sí", explique:'), 0, 2)
        grid_v.addWidget(self.input("explica_violencia"), 0, 3)

        grid_v.addWidget(QLabel("Realizar reporte a juntas de protección:"), 1, 0)
        grid_v.addWidget(self.radios("reporte_juntas", ["Sí", "No"]), 1, 1)

        grid_v.addWidget(QLabel('Si es "No", explique:'), 1, 2)
        grid_v.addWidget(self.input("explica_no_reporte_juntas"), 1, 3)

        grid_v.addWidget(QLabel("Observaciones:"), 2, 0)
        grid_v.addWidget(self.texto("observaciones_examen_fisico", 90), 2, 1, 1, 3)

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
        grid_f.addWidget(
            self.checks("componentes_historia_clinica", [
                "Antecedentes personales", "Antecedentes familiares",
                "Vivienda y familiar", "Educación y trabajo",
                "Hábitos y vida social", "Gineco-urológico",
                "Sexualidad", "Situación psicoemocional"
            ]),
            0, 1
        )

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
        grid_r.addWidget(
            self.checks("referencias", ["Odontología", "Nutrición", "Salud Mental", "Grupos de apoyo"]),
            0, 1
        )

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
        grid_r.addWidget(self.input("nombre_firma_responsable"), 4, 1, 1, 3)

        layout.addWidget(grupo_ref)
        layout.addStretch()
        self.tabs.addTab(scroll, "Plan y referencias")




    def abrir_busqueda_subsecuente(self):
        self.dialog_busqueda = QDialog(self)
        self.dialog_busqueda.setWindowTitle("Buscar hoja subsecuente")
        self.dialog_busqueda.resize(850, 420)

        layout_principal = QVBoxLayout(self.dialog_busqueda)

        grupo = QGroupBox("BUSCAR HOJA SUBSECUENTE")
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
        self.tabla_busqueda.setColumnCount(7)
        self.tabla_busqueda.setHorizontalHeaderLabels([
            "ID", "Nombre", "Afiliación", "Carnet", "Edad", "Sexo", "Fecha consulta"
        ])
        self.tabla_busqueda.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabla_busqueda.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabla_busqueda.setEditTriggers(QTableWidget.NoEditTriggers)

        layout.addWidget(self.tabla_busqueda, 1, 0, 1, 6)

        self.btn_buscar_paciente.clicked.connect(self.buscar_registros)
        self.btn_cargar_paciente.clicked.connect(self.cargar_registro_seleccionado)
        self.tabla_busqueda.doubleClicked.connect(self.cargar_registro_seleccionado)

        layout_principal.addWidget(grupo)
        self.dialog_busqueda.exec()

    def buscar_registros(self):
        nombre = self.buscar_nombre.text().strip()
        afiliacion = self.buscar_afiliacion.text().strip()

        resultados = buscar_subsecuentes(nombre, afiliacion)

        self.tabla_busqueda.setRowCount(0)

        for fila, registro in enumerate(resultados):
            self.tabla_busqueda.insertRow(fila)
            for columna, valor in enumerate(registro):
                item = QTableWidgetItem(str(valor) if valor is not None else "")
                self.tabla_busqueda.setItem(fila, columna, item)

        if not resultados:
            QMessageBox.information(self, "Sin resultados", "No se encontraron registros con esos datos.")

    def cargar_registro_seleccionado(self):
        fila = self.tabla_busqueda.currentRow()

        if fila < 0:
            QMessageBox.warning(self, "Seleccione un registro", "Debe seleccionar un registro de la tabla.")
            return

        item_id = self.tabla_busqueda.item(fila, 0)

        if item_id is None:
            return

        id_subsecuente = item_id.text()
        datos = obtener_subsecuente_por_id(id_subsecuente)

        if not datos:
            QMessageBox.warning(self, "No se pudo cargar", "No se pudo cargar la información de este registro.")
            return

        self.cargar_datos_en_formulario(datos)

        self.id_registro_actual = id_subsecuente
        self.btn_editar.setEnabled(True)

        if hasattr(self, "dialog_busqueda"):
            self.dialog_busqueda.close()

        QMessageBox.information(self, "Registro cargado", "La hoja subsecuente fue cargada correctamente.")




    def obtener_valor(self, campo):
        obj = self.campos[campo]

        if isinstance(obj, QLineEdit):
            return obj.text()

        if isinstance(obj, QTextEdit):
            return obj.toPlainText()

        if isinstance(obj, QDateEdit):
            return obj.date().toString("dd/MM/yyyy")

        if isinstance(obj, QDateTimeEdit):
            return obj.dateTime().toString("dd/MM/yyyy hh:mm")

        if isinstance(obj, QButtonGroup):
            boton = obj.checkedButton()
            return boton.text() if boton else ""

        if isinstance(obj, QComboBox):
            return obj.currentText()

        if isinstance(obj, list):
            return ", ".join(cb.text() for cb in obj if cb.isChecked())

        return ""

    def obtener_todos_los_datos(self):
        datos = {nombre: self.obtener_valor(nombre) for nombre in self.campos}
        datos["color_riesgo_actual"] = self.color_riesgo_actual
        datos["color_riesgo_texto"] = self.combo_color_riesgo.currentText()
        return datos

    def cargar_datos_en_formulario(self, datos):
        for nombre, valor in datos.items():
            if nombre not in self.campos:
                continue

            obj = self.campos[nombre]

            if isinstance(obj, QLineEdit):
                obj.setText(str(valor))

            elif isinstance(obj, QTextEdit):
                obj.setPlainText(str(valor))

            elif isinstance(obj, QDateEdit):
                try:
                    obj.setDate(QDateTime.fromString(str(valor), "dd/MM/yyyy").date())
                except Exception:
                    pass

            elif isinstance(obj, QDateTimeEdit):
                try:
                    obj.setDateTime(QDateTime.fromString(str(valor), "dd/MM/yyyy hh:mm"))
                except Exception:
                    pass

            elif isinstance(obj, QComboBox):
                index = obj.findText(str(valor))
                if index >= 0:
                    obj.setCurrentIndex(index)

                if nombre == "area_medica":
                    self.actualizar_medicos()

            elif isinstance(obj, QButtonGroup):
                for boton in obj.buttons():
                    boton.setChecked(boton.text() == str(valor))

            elif isinstance(obj, list):
                valores = [v.strip() for v in str(valor).split(",")]
                for cb in obj:
                    cb.setChecked(cb.text() in valores)

        if datos.get("color_riesgo_texto"):
            index = self.combo_color_riesgo.findText(datos.get("color_riesgo_texto"))
            if index >= 0:
                self.combo_color_riesgo.setCurrentIndex(index)




    def guardar(self):
        datos = self.obtener_todos_los_datos()

        if not datos.get("nombre_adolescente", "").strip():
            QMessageBox.warning(self, "Campo requerido", "Debe ingresar el nombre del adolescente.")
            return

        guardar_subsecuente(datos)
        QMessageBox.information(self, "Guardado", "Registro guardado correctamente.")

    def editar(self):
        if not self.id_registro_actual:
            QMessageBox.warning(self, "Sin registro cargado", "Primero debe buscar y cargar un registro para editarlo.")
            return

        datos = self.obtener_todos_los_datos()

        if not datos.get("nombre_adolescente", "").strip():
            QMessageBox.warning(self, "Campo requerido", "Debe ingresar el nombre del adolescente.")
            return

        actualizar_subsecuente(self.id_registro_actual, datos)
        QMessageBox.information(self, "Actualizado", "Registro actualizado correctamente.")

    def exportar_pdf(self):
        datos = self.obtener_todos_los_datos()

        if not datos.get("nombre_adolescente", "").strip():
            QMessageBox.warning(self, "Campo requerido", "Debe ingresar el nombre antes de generar PDF.")
            return

        ruta = generar_pdf_subsecuente(datos)
        QMessageBox.information(self, "PDF generado", f"PDF guardado en:\n{ruta}")

    def limpiar(self):
        for obj in self.campos.values():
            if isinstance(obj, QLineEdit):
                obj.clear()

            elif isinstance(obj, QTextEdit):
                obj.clear()

            elif isinstance(obj, QDateTimeEdit):
                obj.setDateTime(QDateTime.currentDateTime())

            elif isinstance(obj, QDateEdit):
                obj.setDate(QDateTime.currentDateTime().date())

            elif isinstance(obj, QComboBox):
                obj.setCurrentIndex(0)

            elif isinstance(obj, QButtonGroup):
                obj.setExclusive(False)
                for boton in obj.buttons():
                    boton.setChecked(False)
                obj.setExclusive(True)

            elif isinstance(obj, list):
                for cb in obj:
                    cb.setChecked(False)

        self.actualizar_medicos()
        self.id_registro_actual = None
        self.btn_editar.setEnabled(False)
        self.combo_color_riesgo.setCurrentIndex(0)

    def closeEvent(self, event):
        if hasattr(self, "menu_principal") and self.menu_principal is not None:
            self.menu_principal.show()
            self.hide()
            event.ignore()
        else:
            event.accept()


