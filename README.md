# Sistema de Atención de Adolescentes

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-41CD52?style=for-the-badge&logo=qt&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![ReportLab](https://img.shields.io/badge/ReportLab-B22222?style=for-the-badge)
![Windows](https://img.shields.io/badge/Windows-0078D6?style=for-the-badge)

## Descripción del proyecto

Sistema de escritorio desarrollado para digitalizar y gestionar los formularios de atención integral de adolescentes.

La aplicación permite registrar, consultar, actualizar y almacenar información mediante distintos formularios, facilitando el control de la atención médica, el tamizaje de violencia y el seguimiento subsecuente de adolescentes.

Además, el sistema genera reportes en PDF y trabaja con almacenamiento local mediante SQLite.

## Menú principal

![Menú principal](Capturas/Menu.jpeg)

## Características principales

- Interfaz gráfica de escritorio.
- Menú principal con acceso a los módulos del sistema.
- Registro de datos de inscripción y atención de adolescentes.
- Tamizaje para detectar violencia en adolescentes.
- Hoja de control subsecuente.
- Almacenamiento local con SQLite.
- Consulta y búsqueda de registros.
- Edición y actualización de información.
- Generación de reportes PDF.
- Uso local sin necesidad de conexión a Internet.

## Tecnologías utilizadas

| Tecnología | Implementación |
|---|---|
| Python | Desarrollo de la lógica del sistema |
| PySide6 | Construcción de interfaces gráficas |
| SQLite | Almacenamiento local de datos |
| ReportLab | Generación de documentos PDF |
| PyInstaller | Creación de ejecutables |
| Git y GitHub | Control de versiones |

## Módulos del sistema

### 01. Hoja de inscripción y atención de adolescentes

Formulario principal para el registro integral de adolescentes, incluyendo datos generales, antecedentes, vivienda, educación, hábitos, salud y plan de atención.

![Formulario 1](Capturas/Formulario%201.jpeg)

### 02. Hoja de tamizaje para detectar violencia en adolescentes

Módulo orientado al registro y evaluación de situaciones de violencia mediante preguntas estructuradas de tamizaje.

![Formulario 2](Capturas/Formulario%202.jpeg)

### 03. Hoja de control subsecuente atención adolescentes

Formulario para el seguimiento subsecuente de adolescentes atendidos, permitiendo registrar evolución, evaluación y controles posteriores.

![Formulario 3](Capturas/Formulario%203.jpeg)

![Formulario 3 - Vista adicional](Capturas/Formulario%203.1.jpeg)

## Instalación y ejecución

### Clonar el repositorio

```bash
git clone https://github.com/DanielaMendez2/sistema-atencion-adolescentes.git
```

### Ingresar a la carpeta del proyecto

```bash
cd sistema-atencion-adolescentes
```

### Instalar dependencias

```bash
python -m pip install -r requirements.txt
```

### Ejecutar el sistema

```bash
python main.py
```

## Versión de demostración

Esta versión fue adaptada con fines de demostración y portafolio profesional.

Los nombres de médicos, responsables y referencias institucionales fueron reemplazados por datos ficticios. La base de datos utilizada por esta versión es independiente del entorno original.

No se incluyen registros clínicos reales. Este proyecto debe utilizarse únicamente con datos de demostración.

## Autora

**Daniela Abigail Méndez Rodríguez**  
Ingeniería en Sistemas y Redes Informáticas  
Universidad Gerardo Barrios | El Salvador

[Perfil de GitHub](https://github.com/DanielaMendez2)