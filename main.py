import sys
import os

from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QPushButton,
    QFrame
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap

from database import crear_tabla
from ui_formulario import FormularioAdolescentes
from formulario2 import FormularioAdolescentes2
from formulario_subsecuente import FormularioSubsecuenteAdolescentes


def ruta_recurso(ruta_relativa):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, ruta_relativa)


class MenuPrincipal(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Menú Principal - Sistema de atención - Demo")
        self.resize(850, 500)

        self.ventana_adolescentes = None
        self.ventana_formulario_2 = None
        self.ventana_formulario_3 = None

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(18)

        logo = QLabel()
        logo.setAlignment(Qt.AlignCenter)

        ruta_logo = ruta_recurso(os.path.join("img", "logo_demo.png"))

        if os.path.exists(ruta_logo):
            pixmap = QPixmap(ruta_logo)
            pixmap = pixmap.scaled(160, 90, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            logo.setPixmap(pixmap)
        else:
            logo.setText("DEMO")
            logo.setStyleSheet("font-size: 28px; font-weight: bold;")

        layout.addWidget(logo)

        titulo = QLabel(
            "CENTRO DE SALUD DEMOSTRATIVO\n"
            "MENÚ PRINCIPAL"
        )
        titulo.setAlignment(Qt.AlignCenter)
        titulo.setStyleSheet("""
            font-size: 22px;
            font-weight: bold;
            color: #003366;
            margin-bottom: 10px;
        """)
        layout.addWidget(titulo)

        contenedor = QFrame()
        contenedor.setFixedWidth(650)
        contenedor.setStyleSheet("""
            QFrame {
                background: #f8f8f8;
                border: 1px solid #cccccc;
                border-radius: 10px;
                padding: 20px;
            }
        """)

        botones_layout = QVBoxLayout(contenedor)
        botones_layout.setSpacing(12)

        self.btn_adolescentes = QPushButton("Hoja de inscripción y atención de adolescentes")
        self.btn_formulario_2 = QPushButton("Hoja de tamizaje para detectar violencia en adolescentes")
        self.btn_formulario_3 = QPushButton("Hoja de control subsecuente atención adolescente")
        self.btn_salir = QPushButton("Salir")

        self.btn_adolescentes.setMinimumWidth(560)
        self.btn_formulario_2.setMinimumWidth(560)
        self.btn_formulario_3.setMinimumWidth(560)
        self.btn_salir.setMinimumWidth(560)

        self.btn_adolescentes.setMinimumHeight(48)
        self.btn_formulario_2.setMinimumHeight(48)
        self.btn_formulario_3.setMinimumHeight(48)
        self.btn_salir.setMinimumHeight(48)

        botones_layout.addWidget(self.btn_adolescentes)
        botones_layout.addWidget(self.btn_formulario_2)
        botones_layout.addWidget(self.btn_formulario_3)
        botones_layout.addWidget(self.btn_salir)

        layout.addWidget(contenedor, alignment=Qt.AlignCenter)

        self.btn_adolescentes.clicked.connect(self.abrir_formulario_adolescentes)
        self.btn_formulario_2.clicked.connect(self.abrir_formulario_2)
        self.btn_formulario_3.clicked.connect(self.abrir_formulario_3)
        self.btn_salir.clicked.connect(self.close)

        self.setStyleSheet("""
            QWidget {
                font-family: Arial;
                font-size: 13px;
                background: white;
            }

            QPushButton {
                background-color: #003366;
                color: white;
                padding: 12px;
                border-radius: 7px;
                font-weight: bold;
                font-size: 13px;
                text-align: center;
            }

            QPushButton:hover {
                background-color: #0055aa;
            }
        """)

    def abrir_formulario_adolescentes(self):
        self.ventana_adolescentes = FormularioAdolescentes()
        self.ventana_adolescentes.menu_principal = self
        self.ventana_adolescentes.showMaximized()
        self.hide()

    def abrir_formulario_2(self):
        self.ventana_formulario_2 = FormularioAdolescentes2()
        self.ventana_formulario_2.menu_principal = self
        self.ventana_formulario_2.showMaximized()
        self.hide()

    def abrir_formulario_3(self):
        self.ventana_formulario_3 = FormularioSubsecuenteAdolescentes()
        self.ventana_formulario_3.menu_principal = self
        self.ventana_formulario_3.showMaximized()
        self.hide()

    def formulario_no_disponible(self):
        from PySide6.QtWidgets import QMessageBox

        QMessageBox.information(
            self,
            "Formulario pendiente",
            "Este formulario todavía no está configurado."
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    crear_tabla()

    menu = MenuPrincipal()
    menu.show()

    sys.exit(app.exec())