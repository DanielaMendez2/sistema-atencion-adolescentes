import os
import re
import sys
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.pdfgen import canvas

try:
    from doctores import DOCTORES
except Exception:
    DOCTORES = {}

PAGE_SIZE = landscape(letter)
PAGE_W, PAGE_H = PAGE_SIZE
MARGIN = 18
CONTENT_W = PAGE_W - (MARGIN * 2)

BLACK = colors.black
GRAY = colors.HexColor("#555555")
LIGHT_GRAY = colors.HexColor("#EFEFEF")
ALERT_GREEN = colors.HexColor("#5E7F22")

DRAW_SCALE = 1.0
FONT_SCALE = 1.0

def sy(y):
    return y * DRAW_SCALE

def sh(h):
    return h * DRAW_SCALE



def generar_pdf(datos):
    os.makedirs("pdf", exist_ok=True)

    nombre = limpiar_nombre_archivo(datos.get("nombre", "") or "formulario")
    fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta = os.path.join("pdf", f"{nombre}_{fecha}.pdf")

    c = canvas.Canvas(ruta, pagesize=PAGE_SIZE)
    pagina_1(c, datos)
    c.showPage()
    pagina_2(c, datos)
    c.save()
    return ruta






def pagina_1(c, d):
    global DRAW_SCALE, FONT_SCALE
    DRAW_SCALE = 0.88
    FONT_SCALE = 0.84
    encabezado(c, "1 de 2")
    y = 62

    y = datos_generales(c, d, y)
    y = datos_consulta(c, d, y)
    y = antecedentes_familiares(c, d, y)
    y = antecedentes_personales(c, d, y)
    y = vivienda_familia(c, d, y)
    y = educacion_trabajo_1(c, d, y)

    pie(c, "1 de 2")


def datos_generales(c, d, y):
    x = MARGIN
    w = CONTENT_W
    title(c, x, y, w, "DATOS GENERALES")
    y += 10

    row_h = 15
    cell(c, x, y, 382, row_h, "Nombre del adolescente", v(d, "nombre"))
    cell(c, x + 382, y, 110, row_h, "Carnet Minoridad/NUI", v(d, "nui"))
    cell(c, x + 492, y, 120, row_h, "# Afiliación", v(d, "afiliacion"))
    opts(c, x + 612, y, 140, row_h, "Sexo", ["M", "F"], v(d, "sexo"), cols=2, ox=52, oy=9)
    y += row_h

    opts(c, x, y, 300, row_h, "Tipo derechohabiente", ["Cotizante", "Beneficiario", "Otro"], v(d, "tipo_derechohabiente"), otro=v(d, "tipo_derechohabiente_otro"), cols=3, ox=70, oy=9)
    cell(c, x + 300, y, 145, row_h, "Fecha nacimiento", v(d, "fecha_nacimiento"))
    cell(c, x + 445, y, 65, row_h, "Edad", v(d, "edad"))
    cell(c, x + 510, y, 242, row_h, "Lugar de nacimiento", v(d, "lugar_nacimiento"))
    y += row_h

    cell(c, x, y, 290, row_h, "Dirección", v(d, "direccion"))
    cell(c, x + 290, y, 170, row_h, "Municipio", v(d, "municipio"))
    cell(c, x + 460, y, 170, row_h, "Departamento", v(d, "departamento"))
    cell(c, x + 630, y, 122, row_h, "Teléfono casa", v(d, "telefono_casa"))
    y += row_h

    opts(c, x, y, 190, row_h, "Procedencia", ["Urbano", "Rural"], v(d, "procedencia"), cols=2, ox=62, oy=9)
    opts(c, x + 190, y, 350, row_h, "Estado civil", ["Soltero", "Casado", "Acompañado", "Separado"], v(d, "estado_civil"), cols=4, ox=58, oy=9)
    cell(c, x + 540, y, 212, row_h, "Teléfono celular", v(d, "telefono_celular"))
    y += row_h

    cell(c, x, y, 376, row_h, "Correo electrónico", v(d, "correo"))
    cell(c, x + 376, y, 376, row_h, "", "")
    y += row_h

    return y + 4


def datos_consulta(c, d, y):
    x = MARGIN
    w = CONTENT_W
    title(c, x, y, w, "DATOS DE LA CONSULTA")
    y += 10

    cell(c, x, y, 175, 15, "Fecha y hora consulta", v(d, "fecha_consulta"))
    opts(c, x + 175, y, 330, 15, "Tipo consulta", ["Inscripción", "Subsecuente", "Morbilidad", "Referido"], v(d, "tipo_consulta"), cols=4, ox=62, oy=9)
    opts(c, x + 505, y, 247, 15, "Especialidad", ["General", "Familiar", "Pediatra", "Otro"], v(d, "especialidad"), otro=v(d, "especialidad_otro"), cols=4, ox=48, oy=9)
    y += 15

    cell(c, x, y, 260, 15, "Médico consultante", v(d, "medico_consultante"))
    cell(c, x + 260, y, 492, 15, "Consulta por", v(d, "consulta_por"))
    y += 15

    opts(c, x, y, 145, 46, "¿Adolescente viene acompañado?", ["Sí", "No"], v(d, "viene_acompanado"), cols=1, ox=0, oy=8, start_x=92, start_y=14)
    opts(c, x + 145, y, 135, 46, 'Si respuesta es "Sí"', ["Madre", "Padre", "Pareja", "Otro"], v(d, "acompanante"), otro=v(d, "acompanante_otro"), cols=1, ox=0, oy=8, start_x=10, start_y=16)
    textarea(c, x + 280, y, 472, 46, "Descripción del motivo de consulta", v(d, "motivo_consulta"), lines=4)
    y += 46

    return y + 4


def antecedentes_familiares(c, d, y):
    x = MARGIN
    w = CONTENT_W
    title(c, x, y, w, "ANTECEDENTES FAMILIARES")
    y += 10

    items = [
        ("(1) Diabetes", "fam_1"), ("(2) Alergias", "fam_2"), ("(3) Problemas psicológicos", "fam_3"), ("(4) Madre/padre adolescente", "fam_4"),
        ("(5) Obesidad", "fam_5"), ("(6) Infecciones", "fam_6"), ("(7) Alcohol y drogas", "fam_7"), ("(8) Ant. penales/judiciales/policiales", "fam_8"),
        ("(9) Cardiovascular", "fam_9"), ("(10) Cáncer", "fam_10"), ("(11) Violencia intrafamiliar", "fam_11"),
    ]
    col_w = w / 3
    row_h = 15
    for i, (label, key) in enumerate(items):
        col = i // 4
        row = i % 4
        cx = x + col * col_w
        cy = y + row * row_h
        box(c, cx, cy, col_w, row_h)
        draw_text(c, cx + 3, cy + 8, cortar(label, 31), bold=True, size=5.0)
        option_marks(c, cx + col_w - 88, cy + 8, ["Sí", "No", "No sabe"], v(d, key), cols=3, ox=30, oy=7, size=4.7)

    y += row_h * 4
    textarea(c, x, y, 330, 18, 'Para las respuestas de "Sí", explique', v(d, "familiares_explique"), lines=1)
    textarea(c, x + 330, y, 422, 18, "Otros datos relevantes", v(d, "familiares_otros"), lines=1)
    y += 18
    return y + 4


def antecedentes_personales(c, d, y):
    x = MARGIN
    w = CONTENT_W
    title(c, x, y, w, "ANTECEDENTES PERSONALES")
    y += 10

    items = [
        ("(1) Historia perinatal de riesgo", "per_1"), ("(2) Crecimiento normal", "per_2"), ("(3) Desarrollo normal", "per_3"), ("(4) Posee alergias", "per_4"), ("(5) Atención odontológica", "per_5"),
        ("(6) Enfermedades crónicas", "per_6"), ("(7) Enf. infectocontagiosas", "per_7"), ("(8) Daños físicos eventuales", "per_8"), ("(9) Accidentes frecuentes", "per_9"), ("(10) Intoxicaciones", "per_10"),
        ("(11) Cirugías/hospitalizaciones", "per_11"), ("(12) Utiliza medicamentos", "per_12"), ("(13) Problemas salud mental", "per_13"), ("(14) Víctima de violencia", "per_14"), ("(15) Ant. penales/judiciales/policiales", "per_15"),
    ]
    col_w = w / 3
    row_h = 14
    for i, (label, key) in enumerate(items):
        col = i // 5
        row = i % 5
        cx = x + col * col_w
        cy = y + row * row_h
        box(c, cx, cy, col_w, row_h)
        draw_text(c, cx + 3, cy + 8, cortar(label, 30), bold=True, size=4.8)
        option_marks(c, cx + col_w - 92, cy + 8, ["Sí", "No", "No sabe"], v(d, key), cols=3, ox=30, oy=7, size=4.1)

    y += row_h * 5

    box(c, x, y, 180, 20)
    draw_text(c, x + 3, y + 7, "Esquema vacunación completo", bold=True, size=4.9)
    option_marks(c, x + 112, y + 14, ["Sí", "No"], v(d, "vacunacion_completa"), cols=2, ox=32, oy=7, size=4.3)

    vacunas = unir_textos([v(d, "vacunas_1"), v(d, "vacunas_2"), v(d, "vacunas_3")])
    cell(c, x + 180, y, 572, 20, "Vacunas", vacunas, label_w=38, value_lines=2)
    y += 20

    box(c, x, y, 180, 22)
    draw_text(c, x + 3, y + 7, "Posee discapacidad", bold=True, size=4.9)
    option_marks(c, x + 83, y + 14, ["Sí", "No", "No sabe"], v(d, "discapacidad"), cols=3, ox=30, oy=7, size=4.1)

    discapacidad = unir_textos([v(d, "discapacidad_1"), unir_otro(d, "discapacidad_2")])
    cell(c, x + 180, y, 572, 22, "Tipo de discapacidad", discapacidad, label_w=78, value_lines=2)
    y += 22

    textarea(c, x, y, 376, 18, "Otros datos relevantes", v(d, "personales_otros"), lines=1)
    textarea(c, x + 376, y, 376, 18, 'Para respuestas "Sí/No", explique', v(d, "personales_explique"), lines=1)
    y += 18

    return y + 4


def vivienda_familia(c, d, y):
    x = MARGIN
    w = CONTENT_W
    title(c, x, y, w, "VIVIENDA Y FAMILIA")
    y += 10

    opts(c, x, y, w, 15, "Vivienda", ["Vive solo", "Casa familiar", "Situación calle", "Institución", "Privado libertad", "Otro"], v(d, "vivienda"), otro=v(d, "vivienda_otro"), cols=6, ox=83, oy=8, start_x=54, start_y=8)
    y += 15

    opts(c, x, y, 188, 14, "Energía eléctrica", ["Sí", "No"], v(d, "energia_electrica"), cols=2, ox=38, oy=8, start_x=103, start_y=8)
    opts(c, x + 188, y, 188, 14, "Hacinamiento", ["Sí", "No"], v(d, "hacinamiento"), cols=2, ox=38, oy=8, start_x=92, start_y=8)
    opts(c, x + 376, y, 188, 14, "Agua potable", ["Sí", "No"], v(d, "agua_potable"), cols=2, ox=38, oy=8, start_x=87, start_y=8)
    opts(c, x + 564, y, 188, 14, "Aguas negras", ["Sí", "No"], v(d, "aguas_negras"), cols=2, ox=38, oy=8, start_x=85, start_y=8)
    y += 14


    conv_x, conv_w, conv_h = x, 265, 70
    box(c, conv_x, y, conv_w, conv_h)
    draw_text(c, conv_x + 4, y + 7, "Convive en el hogar", bold=True, size=4.8)
    draw_text(c, conv_x + 96, y + 7, "Casa", bold=True, size=4.5)
    draw_text(c, conv_x + 139, y + 7, "Cuarto", bold=True, size=4.5)
    draw_text(c, conv_x + 190, y + 7, "Cama", bold=True, size=4.5)
    personas = [("madre", "madre"), ("padre", "padre"), ("madrastra", "madrastra"), ("padrastro", "padrastro"), ("hermanos", "hermanos_cantidad"), ("pareja", "pareja"), ("hijos", "hijos"), ("otros", "otros")]
    for i, (label, key) in enumerate(personas):
        cy = y + 14 + i * 6.5
        draw_text(c, conv_x + 4, cy + 5, label, size=4.4)
        draw_text(c, conv_x + 105, cy + 5, marca(v(d, f"{key}_en_la_casa")), bold=True, size=5)
        draw_text(c, conv_x + 150, cy + 5, marca(v(d, f"{key}_en_el_cuarto")), bold=True, size=5)
        draw_text(c, conv_x + 200, cy + 5, marca(v(d, f"{key}_comparte_la_cama")), bold=True, size=5)


    edu_x, edu_w = x + 265, 242
    box(c, edu_x, y, edu_w, conv_h)
    draw_text(c, edu_x + 4, y + 7, "Nivel educativo tutores/pareja", bold=True, size=4.7)
    for i, enc in enumerate(["Ning.", "Bás.", "Sup.", "Grado"]):
        draw_text(c, edu_x + 80 + i * 38, y + 15, enc, bold=True, size=4.3)
    for i, (label, key) in enumerate([("Madre/tutor", "madre_tutor"), ("Padre/tutor", "padre_tutor"), ("Pareja", "pareja")]):
        cy = y + 25 + i * 13
        draw_text(c, edu_x + 4, cy + 5, label, size=4.6)
        draw_text(c, edu_x + 88, cy + 5, marca(v(d, f"{key}_educacion_ninguno")), bold=True, size=5)
        draw_text(c, edu_x + 126, cy + 5, marca(v(d, f"{key}_educacion_basica")), bold=True, size=5)
        draw_text(c, edu_x + 164, cy + 5, marca(v(d, f"{key}_educacion_superior")), bold=True, size=5)
        draw_text(c, edu_x + 199, cy + 5, cortar(v(d, f"{key}_grado_alcanzado"), 11), size=4.6)


    tra_x, tra_w = x + 507, 245
    box(c, tra_x, y, tra_w, conv_h)
    draw_text(c, tra_x + 4, y + 7, "Trabajo tutores/pareja", bold=True, size=4.7)
    for i, enc in enumerate(["Ning.", "Est.", "No est.", "Ocup."]):
        draw_text(c, tra_x + 76 + i * 38, y + 15, enc, bold=True, size=4.3)
    for i, (label, key) in enumerate([("Madre/tutor", "madre_tutor"), ("Padre/tutor", "padre_tutor"), ("Pareja", "pareja")]):
        cy = y + 25 + i * 13
        draw_text(c, tra_x + 4, cy + 5, label, size=4.6)
        draw_text(c, tra_x + 83, cy + 5, marca(v(d, f"{key}_trabajo_ninguno")), bold=True, size=5)
        draw_text(c, tra_x + 121, cy + 5, marca(v(d, f"{key}_trabajo_estable")), bold=True, size=5)
        draw_text(c, tra_x + 162, cy + 5, marca(v(d, f"{key}_trabajo_no_estable")), bold=True, size=5)
        draw_text(c, tra_x + 197, cy + 5, cortar(v(d, f"{key}_ocupacion"), 11), size=4.6)
    y += conv_h

    opts(c, x, y, 265, 16, "Apoyo social/subsidio", ["Sí", "No", "No sabe"], v(d, "apoyo_social"), cols=3, ox=38, oy=8, start_x=120, start_y=9)
    cell(c, x + 265, y, 180, 16, "Tipo", v(d, "tipo_apoyo"))
    opts(c, x + 445, y, 307, 16, "Percepción familia", ["Buena", "Regular", "Mala", "No hay relación"], v(d, "percepcion_familia"), cols=4, ox=56, oy=8, start_x=92, start_y=9)
    y += 16

    textarea(c, x, y, w, 16, "Observaciones", v(d, "observaciones_familia"), lines=1)
    y += 16
    return y + 4


def educacion_trabajo_1(c, d, y):
    x = MARGIN
    w = CONTENT_W
    title(c, x, y, w, "EDUCACIÓN Y TRABAJO")
    y += 10
    opts(c, x, y, 150, 15, "Estudia", ["Sí", "No"], v(d, "estudia"), cols=2, ox=38, oy=8, start_x=65, start_y=8)
    cell(c, x + 150, y, 300, 15, 'Si "Sí", centro al que asiste', v(d, "centro_estudio"))
    cell(c, x + 450, y, 302, 15, 'Si "No", motivo', v(d, "motivo_no_estudia"))
    y += 15
    opts(c, x, y, 275, 15, "Nivel escolar actual", ["Ninguno", "Básico", "Superior", "Educación no formal"], v(d, "nivel_escolar"), cols=4, ox=45, oy=8, start_x=85, start_y=8)
    cell(c, x + 275, y, 165, 15, "Grado actual", v(d, "grado_actual"))
    opts(c, x + 440, y, 145, 15, "¿Ha repetido años?", ["Sí", "No"], v(d, "ha_repetido"), cols=2, ox=38, oy=8, start_x=95, start_y=8)
    cell(c, x + 585, y, 167, 15, "Causa", v(d, "causa_repetido"))
    y += 15
    opts(c, x, y, 160, 15, "Deserción/Exclusión", ["Sí", "No"], v(d, "desercion"), cols=2, ox=38, oy=8, start_x=100, start_y=8)
    cell(c, x + 160, y, 210, 15, "Causa", v(d, "causa_desercion"))
    opts(c, x + 370, y, 150, 15, "Problemas escuela", ["Sí", "No"], v(d, "problemas_escuela"), cols=2, ox=38, oy=8, start_x=98, start_y=8)
    opts(c, x + 520, y, 232, 15, 'Si respuesta es "Sí"', ["Violencia", "Falta adaptación", "Falta aceptación", "Otro"], v(d, "tipo_problema_escuela"), otro=v(d, "tipo_problema_escuela_otro"), cols=4, ox=45, oy=8, start_x=82, start_y=8)
    y += 15

    return y + 3






def pagina_2(c, d):
    global DRAW_SCALE, FONT_SCALE
    DRAW_SCALE = 0.82
    FONT_SCALE = 0.82
    y = 16
    y = educacion_trabajo_2(c, d, y)
    y = habitos_vida_social(c, d, y)
    y = gineco_urologico(c, d, y)
    y = sexualidad(c, d, y)
    y = psicoemocional(c, d, y)
    y = examen_fisico(c, d, y)
    y = impresion_plan_referencias(c, d, y)
    dibujar_firma_medico_responsable(c, d, PAGE_W, PAGE_H, MARGIN, y_linea=28)

    pie(c, "2 de 2")


def educacion_trabajo_2(c, d, y):
    x = MARGIN
    w = CONTENT_W
    opts(c, x, y, 85, 35, "Trabaja", ["Sí", "No"], v(d, "trabaja"), cols=1, ox=0, oy=11, start_x=48, start_y=12)
    cell(c, x + 85, y, 115, 17, 'Si es "Sí"', "")
    cell(c, x + 200, y, 110, 17, "Edad inicio trabajo", v(d, "edad_inicio_trabajo"))
    opts(c, x + 310, y, 205, 17, "Días trabajo", ["Todos", "Lun-Vie", "Fin semana", "Otro"], v(d, "dias_trabajo"), otro=v(d, "dias_trabajo_otro"), cols=4, ox=43, oy=8, start_x=70, start_y=9)
    opts(c, x + 515, y, 237, 17, "Trabajo legalizado", ["Sí", "No"], v(d, "trabajo_legalizado"), cols=2, ox=38, oy=8, start_x=100, start_y=9)

    cell(c, x + 85, y + 17, 115, 18, "", "")
    cell(c, x + 200, y + 17, 110, 18, "Horas semana", v(d, "horas_trabajo_semana"))
    opts(c, x + 310, y + 17, 205, 18, "Horario", ["Mañana", "Tarde", "Noche", "Otro"], v(d, "horario_trabajo"), otro=v(d, "horario_trabajo_otro"), cols=4, ox=43, oy=8, start_x=52, start_y=10)
    opts(c, x + 515, y + 17, 237, 18, "Razón trabajo", ["Subsistencia", "Autonomía", "Obligado", "Otro"], v(d, "razon_trabajo"), otro=v(d, "razon_trabajo_otro"), cols=2, ox=80, oy=8, start_x=70, start_y=8)

    y += 35
    textarea(c, x, y, w, 20, "Observaciones", unir_textos([v(d, "trabajo_no_explique"), v(d, "trabajo_observaciones")]), lines=1)
    return y + 24


def habitos_vida_social(c, d, y):
    x = MARGIN
    w = CONTENT_W
    title(c, x, y, w, "HÁBITOS Y VIDA SOCIAL")
    y += 10

    opts(c, x, y, 150, 17, "Sueño", ["Normal", "Anormal"], v(d, "sueno"), cols=2, ox=58, oy=8, start_x=42, start_y=9)
    cell(c, x + 150, y, 70, 17, "Horas", v(d, "sueno_horas"))
    opts(c, x + 220, y, 160, 17, "Alimentación adecuada", ["Sí", "No"], v(d, "alimentacion_adecuada"), cols=2, ox=35, oy=8, start_x=112, start_y=9)
    cell(c, x + 380, y, 150, 17, 'Si "No", explique', v(d, "alimentacion_no_explique"))
    cell(c, x + 530, y, 80, 17, "Comidas día", v(d, "comidas_por_dia"))
    textarea(c, x + 610, y, 142, 17, "Comidas con familia", v(d, "comidas_con_familia_explique"), lines=1)
    y += 17

    opts(c, x, y, 115, 18, "Tabaquismo", ["Sí", "No"], v(d, "tabaquismo"), cols=2, ox=35, oy=8, start_x=68, start_y=9)
    cell(c, x + 115, y, 80, 18, "Edad inicio", v(d, "tabaquismo_edad_inicio"))
    opts(c, x + 195, y, 120, 18, "Frecuente", ["Sí", "No"], v(d, "tabaquismo_frecuente"), cols=2, ox=35, oy=8, start_x=63, start_y=9)
    cell(c, x + 315, y, 145, 18, 'Si "Sí", explique', v(d, "tabaquismo_si_explique"))
    opts(c, x + 460, y, 115, 18, "Alcoholismo", ["Sí", "No"], v(d, "alcoholismo"), cols=2, ox=35, oy=8, start_x=70, start_y=9)
    cell(c, x + 575, y, 80, 18, "Edad inicio", v(d, "alcoholismo_edad_inicio"))
    opts(c, x + 655, y, 97, 18, "Frecuente", ["Sí", "No"], v(d, "alcoholismo_frecuente"), cols=2, ox=30, oy=8, start_x=58, start_y=9)
    y += 18

    cell(c, x, y, 190, 18, 'Alcohol: Si "Sí", explique', v(d, "alcoholismo_si_explique"))
    opts(c, x + 190, y, 155, 18, "Episodios intoxicación", ["Sí", "No"], v(d, "episodios_intoxicacion"), cols=2, ox=35, oy=8, start_x=112, start_y=9)
    opts(c, x + 345, y, 120, 18, "Otra sustancia", ["Sí", "No"], v(d, "otra_sustancia"), cols=2, ox=35, oy=8, start_x=80, start_y=9)
    cell(c, x + 465, y, 80, 18, "Edad inicio", v(d, "otra_sustancia_edad_inicio"))
    opts(c, x + 545, y, 110, 18, "Frecuente", ["Sí", "No"], v(d, "otra_sustancia_frecuente"), cols=2, ox=35, oy=8, start_x=63, start_y=9)
    cell(c, x + 655, y, 97, 18, "¿Cuál?", v(d, "otra_sustancia_cual"))
    y += 18

    textarea(c, x, y, 376, 18, 'Otra sustancia: Si "Sí", explique', v(d, "otra_sustancia_si_explique"), lines=1)
    textarea(c, x + 376, y, 376, 18, "Observaciones", v(d, "habitos_vida_social_observaciones"), lines=1)
    y += 18
    return y + 4


def gineco_urologico(c, d, y):
    x = MARGIN
    w = CONTENT_W
    title(c, x, y, w, "GINECO-UROLÓGICO")
    y += 10

    opts(c, x, y, 105, 28, "Menarca", ["Sí", "No"], v(d, "menarca"), cols=2, ox=35, oy=8, start_x=55, start_y=15)
    cell(c, x + 105, y, 65, 28, "Edad", mostrar_si(d, "menarca", "menarca_edad"))
    cell(c, x + 170, y, 105, 28, "Fecha última regla", mostrar_si(d, "menarca", "fecha_ultima_regla"))
    opts(c, x + 275, y, 115, 28, "Ciclos regulares", ["Sí", "No"], mostrar_si(d, "menarca", "ciclos_menstruales_regulares"), cols=2, ox=35, oy=8, start_x=68, start_y=17)
    opts(c, x + 390, y, 100, 28, "Dismenorrea", ["Sí", "No"], mostrar_si(d, "menarca", "dismenorrea"), cols=2, ox=35, oy=8, start_x=62, start_y=17)
    opts(c, x + 490, y, 105, 28, "Flujo patológico", ["Sí", "No"], mostrar_si(d, "menarca", "flujo_patologico"), cols=1, ox=0, oy=8, start_x=76, start_y=11)
    opts(c, x + 595, y, 80, 28, "Embarazo", ["Sí", "No"], v(d, "embarazo"), cols=1, ox=0, oy=8, start_x=55, start_y=11)
    opts(c, x + 675, y, 77, 28, "Hijos", ["Sí", "No"], v(d, "hijos"), cols=1, ox=0, oy=8, start_x=45, start_y=11)
    y += 28

    opts(c, x, y, 105, 28, "Espermarca", ["Sí", "No"], v(d, "espermarca"), cols=2, ox=35, oy=8, start_x=62, start_y=15)
    cell(c, x + 105, y, 65, 28, "Edad", mostrar_si(d, "espermarca", "espermarca_edad"))
    opts(c, x + 170, y, 130, 28, "Secreción peneana", ["Sí", "No"], mostrar_si(d, "espermarca", "secrecion_peneana"), cols=1, ox=0, oy=8, start_x=92, start_y=11)
    opts(c, x + 300, y, 135, 28, "¿Ha tenido infecciones?", ["Sí", "No"], v(d, "ha_tenido_infecciones"), cols=2, ox=35, oy=8, start_x=92, start_y=17)
    opts(c, x + 435, y, 145, 28, "¿Ha recibido tratamiento?", ["Sí", "No"], mostrar_si(d, "ha_tenido_infecciones", "ha_recibido_tratamiento"), cols=2, ox=35, oy=8, start_x=98, start_y=17)
    cell(c, x + 580, y, 95, 28, "¿Cuál?", mostrar_si(d, "ha_tenido_infecciones", "tratamiento_cual"))
    opts(c, x + 675, y, 77, 28, "Abortos", ["Sí", "No"], v(d, "abortos"), cols=1, ox=0, oy=8, start_x=45, start_y=11)
    y += 28

    textarea(c, x, y, w, 16, "Observaciones", v(d, "gineco_urologico_observaciones"), lines=1)
    y += 16
    return y + 4


def sexualidad(c, d, y):
    x = MARGIN
    w = CONTENT_W
    title(c, x, y, w, "SEXUALIDAD")
    y += 10

    opts(c, x, y, 120, 36, "Pareja sexual", ["Pareja única", "Más de una pareja", "No"], v(d, "pareja_sexual"), cols=1, ox=0, oy=8, start_x=8, start_y=16)
    cell(c, x + 120, y, 105, 36, "Edad inicio relaciones", v(d, "edad_inicio_relaciones_sexuales"))
    opts(c, x + 225, y, 130, 36, "Dificultades relación sexual", ["Sí", "No"], v(d, "dificultades_relacion_sexual"), cols=2, ox=44, oy=8, start_x=42, start_y=24)
    opts(c, x + 355, y, 120, 36, "Inicio métodos anticonceptivos", ["Sí", "No"], v(d, "inicio_metodos_anticonceptivos"), cols=2, ox=44, oy=8, start_x=36, start_y=24)
    opts(c, x + 475, y, 100, 36, "Consejería", ["Sí", "No"], v(d, "ha_recibido_consejeria"), cols=2, ox=40, oy=8, start_x=26, start_y=24)
    textarea(c, x + 575, y, 177, 36, "Métodos anticonceptivos que utiliza", v(d, "metodos_anticonceptivos"), lines=3)
    y += 36

    textarea(c, x, y, 180, 20, "Observaciones", v(d, "sexualidad_observaciones"), lines=1)
    opts(c, x + 180, y, 150, 20, "Uso de condón", ["Sí", "No"], v(d, "uso_condon"), cols=2, ox=44, oy=8, start_x=82, start_y=11)
    opts(c, x + 330, y, 150, 20, "ACO emergencia", ["Sí", "No"], v(d, "aco_emergencia"), cols=2, ox=44, oy=8, start_x=82, start_y=11)
    opts(c, x + 480, y, 145, 20, "Alto riesgo reproductivo", ["Sí", "No"], v(d, "alto_riesgo_reproductivo"), cols=2, ox=44, oy=8, start_x=98, start_y=11)
    cell(c, x + 625, y, 127, 20, "Explique", v(d, "alto_riesgo_reproductivo_explique"))
    y += 20

    opts(c, x, y, 270, 16, "Referencia clínica alto riesgo reproductivo", ["Sí", "No"], v(d, "referencia_clinica_alto_riesgo"), cols=2, ox=44, oy=8, start_x=190, start_y=9)
    cell(c, x + 270, y, 482, 16, 'Si es "No", explique', v(d, "referencia_clinica_no_explique"))
    y += 16
    return y + 4


def psicoemocional(c, d, y):
    x = MARGIN
    w = CONTENT_W
    title(c, x, y, w, "SITUACIÓN PSICOEMOCIONAL")
    y += 10

    opts(c, x, y, 190, 39, "Percepción imagen corporal", ["Conforme", "Crea preocupación", "Impide relación"], v(d, "percepcion_imagen_corporal"), cols=1, ox=0, oy=8, start_x=15, start_y=17)
    opts(c, x + 190, y, 210, 39, "Estado de ánimo", ["Alegre", "Ansioso", "Triste", "Angustiado", "Retraído", "Hostil", "Otro"], v(d, "estado_animo"), otro=v(d, "estado_animo_otro"), cols=2, ox=72, oy=8, start_x=70, start_y=9)
    opts(c, x + 400, y, 145, 39, "Vida con proyecto", ["Claro", "Confuso", "Ausente"], v(d, "vida_con_proyecto"), cols=1, ox=0, oy=8, start_x=82, start_y=15)
    opts(c, x + 545, y, 207, 39, "Uso diario dispositivos", ["< 2 horas", "2-5 horas", "> 5 horas"], v(d, "uso_diario_dispositivos"), cols=1, ox=0, oy=8, start_x=112, start_y=15)
    y += 39

    cell(c, x, y, 210, 18, "Adulto referente - Nombre", v(d, "adulto_referente_nombre"))
    cell(c, x + 210, y, 170, 18, "Parentesco", v(d, "adulto_referente_parentesco"))
    cell(c, x + 380, y, 140, 18, "Cel", v(d, "adulto_referente_cel"))
    textarea(c, x + 520, y, 232, 18, "Observaciones", v(d, "psicoemocional_observaciones"), lines=1)
    y += 18
    return y + 4


def examen_fisico(c, d, y):
    x = MARGIN
    w = CONTENT_W
    title(c, x, y, w, "EXAMEN FÍSICO")
    y += 10

    cell(c, x, y, 70, 32, "Peso", v(d, "peso"))
    cell(c, x + 70, y, 70, 32, "Talla", v(d, "talla"))
    cell(c, x + 140, y, 62, 32, "IMC", v(d, "imc"))
    opts(c, x + 202, y, 235, 32, "Estado nutricional", ["Obesidad", "Sobrepeso", "Normal", "Delgadez", "Delgadez severa"], v(d, "estado_nutricional"), cols=2, ox=86, oy=8, start_x=112, start_y=10)
    opts(c, x + 437, y, 165, 32, "Talla para edad", ["Alta", "Normal", "Retardo", "Retardo severo"], v(d, "talla_para_edad"), cols=2, ox=72, oy=8, start_x=85, start_y=10)
    cell(c, x + 602, y, 55, 32, "Presión", v(d, "presion_arterial"))
    cell(c, x + 657, y, 47, 32, "FC", v(d, "frecuencia_cardiaca"))
    cell(c, x + 704, y, 48, 32, "Temp.", v(d, "temperatura"))
    y += 32

    partes = [
        ("(1) Cabeza", "cabeza"), ("(2) Agudeza visual", "agudeza_visual_ojos"), ("(3) Oídos", "oidos"), ("(4) Boca y dientes", "boca_y_dientes"), ("(5) Cuello/tiroides", "cuello_y_tiroides"),
        ("(6) Violencia", "signos_violencia"), ("(7) Tórax/mamas", "torax_y_mamas"), ("(8) Cardiopulmonar", "cardiopulmonar"), ("(9) Abdomen", "abdomen"), ("(10) Genitourinario", "genitourinario"),
        ("(11) Columna", "columna"), ("(12) Ext. superiores", "extremidades_superiores"), ("(13) Ext. inferiores", "extremidades_inferiores"), ("(14) Neurológico", "neurologico"), ("(15) Sist. tegumentario", "sistema_tegumentario"),
    ]
    col_w = w / 3
    row_h = 13
    for i, (label, key) in enumerate(partes):
        col = i // 5
        row = i % 5
        cx = x + col * col_w
        cy = y + row * row_h
        if key == "signos_violencia":
            valor = v(d, "signos_violencia")
            explique = v(d, "signos_violencia_explique")
            lista = ["Sí", "No"]
        else:
            valor = v(d, f"examen_{key}")
            explique = v(d, f"examen_{key}_explique")
            lista = ["Normal", "Anormal"]
        box(c, cx, cy, col_w, row_h)
        draw_text(c, cx + 3, cy + 8, cortar(label, 22), bold=True, size=4.7)
        option_marks(c, cx + 82, cy + 8, lista, valor, cols=2, ox=48, oy=7, size=4.4)
        draw_text(c, cx + 165, cy + 8, cortar(explique, 20), size=4.4)
    y += row_h * 5

    cell(c, x, y, 90, 17, "Tanner mamas", v(d, "tanner_mamas"))
    cell(c, x + 90, y, 90, 17, "Genitales", v(d, "tanner_genitales"))
    cell(c, x + 180, y, 90, 17, "Vello púbico", v(d, "tanner_vello_pubico"))
    opts(c, x + 270, y, 170, 17, "Reporte junta", ["Sí", "No"], v(d, "reporte_junta_proteccion"), cols=2, ox=38, oy=8, start_x=90, start_y=9)
    cell(c, x + 440, y, 150, 17, 'Si "No", explique', v(d, "reporte_junta_no_explique"))
    textarea(c, x + 590, y, 162, 17, "Observaciones", v(d, "examen_fisico_observaciones"), lines=1)
    y += 17
    return y + 4


def impresion_plan_referencias(c, d, y):
    x = MARGIN
    w = CONTENT_W
    title(c, x, y, w, "IMPRESIÓN DIAGNÓSTICA")
    y += 10
    textarea(c, x, y, w, 20, "Impresión diagnóstica", v(d, "impresion_diagnostica"), lines=2)
    y += 20

    title(c, x, y, w, "FACTORES DE RIESGO PSICOSOCIALES")
    y += 10
    textarea(c, x, y, 310, 24, "Componentes de historia clínica", v(d, "componentes_historia_clinica"), lines=2)
    textarea(c, x + 310, y, 442, 24, "Factores de riesgo identificados", v(d, "factores_riesgo_identificados"), lines=2)
    y += 24

    textarea(c, x, y, 376, 22, "Prescripciones", v(d, "prescripciones"), lines=2)
    textarea(c, x + 376, y, 376, 22, "Plan", v(d, "plan"), lines=2)
    y += 22

    title(c, x, y, w, "REFERENCIAS Y REMISIONES")
    y += 10
    cell(c, x, y, 180, 15, "Referencias", v(d, "referencias"))
    cell(c, x + 180, y, 145, 15, "Centro de salud", v(d, "isss_centro"))
    cell(c, x + 325, y, 145, 15, "Especialidad", v(d, "isss_especialidad"))
    cell(c, x + 470, y, 145, 15, "Centro externo", v(d, "minsal_centro"))
    cell(c, x + 615, y, 137, 15, "Especialidad", v(d, "minsal_especialidad"))
    y += 15
    cell(c, x, y, 160, 15, "Próxima cita", v(d, "proxima_cita"))
    y += 15
    return y + 2






def encabezado(c, pagina):
    x = MARGIN
    y = 10
    box(c, x, y, CONTENT_W, 48)

    logo = ruta_recurso(os.path.join("img", "logo_demo.png"))
    if os.path.exists(logo):
        try:
            c.drawImage(logo, x + 8, PAGE_H - y - 40, width=115, height=30, preserveAspectRatio=True, mask="auto")
        except Exception:
            c.setFont("Helvetica-Bold", 18)
            c.drawString(x + 20, PAGE_H - y - 28, "DEMO")
    else:
        c.setFont("Helvetica-Bold", 18)
        c.drawString(x + 20, PAGE_H - y - 28, "DEMO")

    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(PAGE_W / 2, PAGE_H - y - 12, "CENTRO DE SALUD DEMOSTRATIVO")
    c.drawCentredString(PAGE_W / 2, PAGE_H - y - 26, "GERENCIA DE SALUD")
    c.setFont("Helvetica-Bold", 9)
    c.drawCentredString(PAGE_W / 2, PAGE_H - y - 40, "HOJA DE INSCRIPCIÓN ATENCIÓN DE ADOLESCENTES")

    box(c, PAGE_W - 155, y, 130, 48)
    draw_text(c, PAGE_W - 148, y + 16, "Centro de atención", bold=True, size=6)


def pie(c, pagina):
    c.setFillColor(BLACK)
    c.setFont("Helvetica", 5.5)
    c.drawCentredString(PAGE_W / 2, 8, pagina)
    c.drawRightString(PAGE_W - MARGIN, 8, "FORMATO DEMO")


def alert_note(c):
    c.setFillColor(ALERT_GREEN)
    c.circle(MARGIN + 5, 13, 3, fill=1, stroke=0)
    c.setFillColor(BLACK)
    c.setFont("Helvetica", 5.5)
    c.drawString(MARGIN + 13, 11, "Este color significa ALERTA")


def title(c, x, y, w, text):
    c.setFillColor(LIGHT_GRAY)
    c.rect(x, PAGE_H - sy(y) - sh(10), w, sh(10), fill=1, stroke=1)
    c.setFillColor(BLACK)
    c.setLineWidth(0.6)
    c.setFont("Helvetica-Bold", max(4, 6.5 * FONT_SCALE))
    c.drawCentredString(x + w / 2, PAGE_H - sy(y + 7), text)


def box(c, x, y, w, h):
    c.setFillColor(BLACK)
    c.setStrokeColor(BLACK)
    c.setLineWidth(0.55)
    c.rect(x, PAGE_H - sy(y) - sh(h), w, sh(h), stroke=1, fill=0)


def cell(c, x, y, w, h, label, value, label_w=None, value_lines=1):
    box(c, x, y, w, h)
    if label:
        draw_text(c, x + 3, y + 7, cortar(label, max(8, int(w / 5))), bold=True, size=5.2)
    text = limpiar_texto(value)
    if not text:
        return
    start = x + 3
    top = y + 14 if label else y + 8
    max_chars = max(8, int((w - 6) / 4.8))
    lines = wrap(text, max_chars)[:value_lines]
    for i, ln in enumerate(lines):
        draw_text(c, start, top + i * 6.2, ln, size=5.1)


def textarea(c, x, y, w, h, label, value, lines=2):
    box(c, x, y, w, h)
    if label:
        draw_text(c, x + 3, y + 7, cortar(label, max(8, int(w / 5))), bold=True, size=5.0)
    text = limpiar_texto(value)
    if not text:
        return
    max_chars = max(12, int((w - 8) / 4.5))
    for i, ln in enumerate(wrap(text, max_chars)[:lines]):
        draw_text(c, x + 3, y + 14 + i * 6.2, ln, size=4.9)


def opts(c, x, y, w, h, label, options, selected, otro="", cols=2, ox=45, oy=8, start_x=None, start_y=None):
    box(c, x, y, w, h)
    draw_text(c, x + 3, y + 7, cortar(label, max(8, int(w / 5))), bold=True, size=5.0)
    sx = x + (start_x if start_x is not None else min(75, w * 0.42))
    sy = y + (start_y if start_y is not None else 8)
    option_marks(c, sx, sy, options, selected, cols=cols, ox=ox, oy=oy, size=4.8)
    if limpiar_texto(otro):
        draw_text(c, x + w - 55, y + h - 4, cortar(otro, 14), size=4.5)


def option_marks(c, x, y, options, selected, cols=2, ox=45, oy=8, size=4.8):
    selected = limpiar_texto(selected)
    r = max(1.4, 2.3 * FONT_SCALE)
    fill_r = max(1.0, 1.7 * FONT_SCALE)
    font_size = max(3.4, size * FONT_SCALE)

    for i, op in enumerate(options):
        col = i % cols
        row = i // cols
        cx = x + col * ox
        cy = y + row * oy

        c.setStrokeColor(BLACK)
        c.setLineWidth(0.45)
        c.circle(cx + 3, PAGE_H - sy(cy + 2), r, stroke=1, fill=0)

        if comparar_opcion(selected, op):
            c.setFillColor(ALERT_GREEN)
            c.circle(cx + 3, PAGE_H - sy(cy + 2), fill_r, stroke=0, fill=1)
            c.setFillColor(BLACK)

        c.setFont("Helvetica", font_size)
        c.drawString(cx + 7, PAGE_H - sy(cy + 4), op)


def draw_text(c, x, y, text, bold=False, size=5):
    c.setFillColor(BLACK)
    c.setFont("Helvetica-Bold" if bold else "Helvetica", max(3.5, size * FONT_SCALE))
    c.drawString(x, PAGE_H - sy(y), limpiar_texto(text))







def normalizar_clave(texto):
    texto = limpiar_texto(texto).lower()
    cambios = {
        "á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u",
        "Á": "a", "É": "e", "Í": "i", "Ó": "o", "Ú": "u",
        "ñ": "n", "Ñ": "n",
    }
    for original, reemplazo in cambios.items():
        texto = texto.replace(original, reemplazo)
    return " ".join(texto.split())


def obtener_info_medico(datos):
    area = v(datos, "area_medica")
    medico = v(datos, "medico_responsable")

    info = {}

    if area and medico:
        area_normalizada = normalizar_clave(area)
        medico_normalizado = normalizar_clave(medico)

        for area_guardada, medicos in DOCTORES.items():
            if normalizar_clave(area_guardada) == area_normalizada:
                for medico_guardado, datos_medico in medicos.items():
                    if normalizar_clave(medico_guardado) == medico_normalizado:
                        info = datos_medico
                        break
                break

    return area, medico, info


def buscar_ruta_firma(firma_relativa):
    firma_relativa = limpiar_texto(firma_relativa)

    if not firma_relativa:
        return ""

    rutas_probar = []

    ruta_original = ruta_recurso(firma_relativa)
    rutas_probar.append(ruta_original)

    base, extension = os.path.splitext(firma_relativa)

    for ext in [".jpg", ".jpeg", ".png", ".JPG", ".JPEG", ".PNG"]:
        rutas_probar.append(ruta_recurso(base + ext))

    nombre_base = os.path.basename(base)
    carpeta_firmas = ruta_recurso(os.path.join("img", "firmas"))

    for ext in [".jpg", ".jpeg", ".png", ".JPG", ".JPEG", ".PNG"]:
        rutas_probar.append(os.path.join(carpeta_firmas, nombre_base + ext))

    for ruta in rutas_probar:
        if ruta and os.path.exists(ruta):
            return ruta

    return ""


def dibujar_firma_medico_responsable(
    c,
    datos,
    page_w,
    page_h,
    margen,
    y_linea=28,
    etiqueta_nombre="NOMBRE DEL MÉDICO RESPONSABLE",
    etiqueta_firma="FIRMA Y SELLO DEL MÉDICO RESPONSABLE",
    fallback_texto="",
    firma_w_max=150,
    firma_h=28,
    firma_y_offset=4,
    nombre_y_offset=17,
    area_y_offset=8
):
    area, medico, info = obtener_info_medico(datos)

    if not medico:
        medico = limpiar_texto(fallback_texto)

    if not medico:
        return

    firma_relativa = info.get("firma", "") if isinstance(info, dict) else ""
    ruta_firma = buscar_ruta_firma(firma_relativa)

    bloque_w = min(245, (page_w - (margen * 2) - 30) / 2)
    separacion = 30
    total_w = (bloque_w * 2) + separacion
    x_nombre = (page_w - total_w) / 2
    x_firma = x_nombre + bloque_w + separacion

    c.setFillColor(BLACK)
    c.setStrokeColor(BLACK)
    c.setLineWidth(0.7)


    c.setFont("Helvetica-Bold", 7)
    c.drawCentredString(x_nombre + bloque_w / 2, y_linea + nombre_y_offset, cortar(medico, 52))

    if area:
        c.setFont("Helvetica", 6)
        c.drawCentredString(x_nombre + bloque_w / 2, y_linea + area_y_offset, cortar(area, 42))

    c.line(x_nombre, y_linea, x_nombre + bloque_w, y_linea)
    c.setFont("Helvetica-Bold", 5.8)
    c.drawCentredString(x_nombre + bloque_w / 2, y_linea - 10, etiqueta_nombre)


    if ruta_firma:
        try:
            firma_w = min(bloque_w - 20, firma_w_max)
            firma_x = x_firma + (bloque_w - firma_w) / 2
            firma_y = y_linea + firma_y_offset

            c.drawImage(
                ruta_firma,
                firma_x,
                firma_y,
                width=firma_w,
                height=firma_h,
                preserveAspectRatio=True,
                mask="auto"
            )
        except Exception:
            pass

    c.line(x_firma, y_linea, x_firma + bloque_w, y_linea)
    c.setFont("Helvetica-Bold", 5.8)
    c.drawCentredString(x_firma + bloque_w / 2, y_linea - 10, etiqueta_firma)






def ruta_recurso(ruta_relativa):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, ruta_relativa)


def limpiar_nombre_archivo(nombre):
    nombre = limpiar_texto(nombre).replace(" ", "_")
    nombre = re.sub(r'[\\/*?:"<>|]', "", nombre)
    return nombre or "formulario"


def limpiar_texto(value):
    if value is None:
        return ""
    text = str(value).strip()
    if text.lower() in ["none", "null"]:
        return ""
    text = text.replace("\n", " ")
    return " ".join(text.split())


def cortar(text, limit):
    text = limpiar_texto(text)
    if len(text) <= limit:
        return text
    return text[: max(0, limit - 3)] + "..."


def wrap(text, limit):
    text = limpiar_texto(text)
    words = text.split()
    lines = []
    current = ""
    for word in words:
        if len((current + " " + word).strip()) <= limit:
            current = (current + " " + word).strip()
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines or [""]


def v(datos, key):
    return limpiar_texto(datos.get(key, ""))


def unir_otro(datos, key):
    value = v(datos, key)
    other = v(datos, f"{key}_otro")
    if other:
        return f"{value}: {other}" if value else other
    return value


def unir_textos(items):
    clean = [limpiar_texto(x) for x in items if limpiar_texto(x)]
    return " | ".join(clean)


def mostrar_si(datos, key_cond, key_val):
    return v(datos, key_val) if v(datos, key_cond) == "Sí" else ""


def marca(value):
    return "X" if limpiar_texto(value) == "Sí" else ""


def comparar_opcion(value, option):
    value = limpiar_texto(value).lower()
    option = limpiar_texto(option).lower()
    if not value:
        return False
    if value == option:
        return True

    equivalencias = {
        "subsistencia": "indispensable para su subsistencia o de la familia",
        "falta adaptación": "falta de adaptación",
        "falta aceptación": "falta de aceptación",
        "situación calle": "situación de calle",
        "privado libertad": "privado de libertad",
        "impide relación": "impide relación con los demás",
        "sist. tegumentario": "sistema tegumentario",
        "agudeza visual": "agudeza visual ojos",
    }

    if option in equivalencias and value == equivalencias[option]:
        return True
    if value in equivalencias and equivalencias[value] == option:
        return True
    return False





def generar_pdf_tamizaje_violencia(datos):
    os.makedirs("pdf", exist_ok=True)

    nombre = limpiar_nombre_archivo(datos.get("nombre", "") or "tamizaje")
    fecha_archivo = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta = os.path.join("pdf", f"tamizaje_violencia_{nombre}_{fecha_archivo}.pdf")

    page_size_tamizaje = letter
    page_w, page_h = page_size_tamizaje

    c = canvas.Canvas(ruta, pagesize=page_size_tamizaje)

    margen = 35
    ancho = page_w - (margen * 2)
    y = page_h - 35


    logo = ruta_recurso(os.path.join("img", "logo_demo.png"))
    if os.path.exists(logo):
        try:
            c.drawImage(
                logo,
                margen,
                y - 45,
                width=90,
                height=42,
                preserveAspectRatio=True,
                mask="auto"
            )
        except Exception:
            c.setFont("Helvetica-Bold", 18)
            c.drawString(margen, y - 25, "DEMO")
    else:
        c.setFont("Helvetica-Bold", 18)
        c.drawString(margen, y - 25, "DEMO")


    c.setFont("Helvetica-Bold", 13)
    c.drawCentredString(page_w / 2, y - 10, "HOJA DE TAMIZAJE PARA DETECTAR")
    c.drawCentredString(page_w / 2, y - 27, "VIOLENCIA EN ADOLESCENTES (TAMIZAJE No. 3)")

    y -= 70


    c.setFont("Helvetica-Bold", 8)
    c.drawString(margen, y, "Fecha:")
    c.rect(margen + 45, y - 5, 135, 18)
    c.setFont("Helvetica", 8)
    c.drawString(margen + 50, y + 1, limpiar_texto(datos.get("fecha", "")))

    c.setFont("Helvetica-Bold", 8)
    c.drawString(page_w - margen - 190, y, "Centro de atención:")
    c.rect(page_w - margen - 80, y - 5, 80, 18)
    c.setFont("Helvetica", 8)
    c.drawString(page_w - margen - 75, y + 1, cortar(datos.get("centro_atencion", ""), 18))

    y -= 30


    c.setFont("Helvetica-Bold", 8)
    c.drawString(margen, y, "Nombre:")
    c.rect(margen + 55, y - 5, 300, 18)
    c.setFont("Helvetica", 8)
    c.drawString(margen + 60, y + 1, cortar(datos.get("nombre", ""), 55))

    c.setFont("Helvetica-Bold", 8)
    c.drawString(margen + 370, y, "N° de afiliación:")
    c.rect(margen + 465, y - 5, 75, 18)
    c.setFont("Helvetica", 8)
    c.drawString(margen + 470, y + 1, cortar(datos.get("afiliacion", ""), 15))

    y -= 30


    tabla_x = margen
    tabla_w = ancho
    col_num = 35
    col_si = 35
    col_no = 35
    col_pregunta = tabla_w - col_num - col_si - col_no

    header_h = 22
    c.setLineWidth(1)
    c.rect(tabla_x, y - header_h, tabla_w, header_h)

    c.setFont("Helvetica-Bold", 9)
    c.drawCentredString(
        tabla_x + col_num + (col_pregunta / 2),
        y - 14,
        "Tamizaje para detectar violencia en adolescentes"
    )
    c.drawCentredString(tabla_x + col_num + col_pregunta + (col_si / 2), y - 14, "SI")
    c.drawCentredString(tabla_x + col_num + col_pregunta + col_si + (col_no / 2), y - 14, "NO")


    c.line(tabla_x + col_num, y, tabla_x + col_num, y - header_h)
    c.line(tabla_x + col_num + col_pregunta, y, tabla_x + col_num + col_pregunta, y - header_h)
    c.line(tabla_x + col_num + col_pregunta + col_si, y, tabla_x + col_num + col_pregunta + col_si, y - header_h)

    y -= header_h

    preguntas = [
        "¿Siente miedo a algún extraño(a) o a alguien de su familia, cuidador(a), amigo(a), vecino(a) u otro miembro de su comunidad?",
        "¿Alguien de su familia, cuidador(a), maestro(a), compañero(a), amigo(a), vecino(a) u otro miembro de la comunidad le ha amenazado, gritado, humillado o le ha hecho sentir mal mediante mensajes, redes sociales, teléfono o actividades grupales?",
        "¿Algún miembro de su familia, cuidador(a), maestro(a), compañero(a) o amigo(a) le ha lastimado físicamente con golpes, aruñones, jalones de pelo o empujones?",
        "¿Alguna vez ha tenido que suspender actividades recreativas o de estudio por estar obligado a trabajar?",
        "¿Le han presionado o amenazado para pertenecer a un grupo de jóvenes que usted no desea?",
        "¿Alguna vez su pareja, novio(a) o compañero(a) le ha insultado verbalmente, amenazado o golpeado?",
        "¿Está o ha estado en una relación de noviazgo o pareja donde se ha sentido maltratada/o u obligada/o a tener contacto íntimo sin protección?",
        "¿Alguna vez alguien de su familia, maestro(a) u otra persona le ha tocado partes íntimas o le ha pedido hacerlo?",
        "¿Alguna persona le ha pedido tener sexo a cambio de algo, como trabajo, dinero, alimentos, ropa, viajes, estudios o joyas?",
        "¿Alguna vez se ha sentido solo(a), desilusionado(a), angustiado(a) o sin forma de resolver alguna situación en su vida?",
        "Pregunta 11 - Riesgo emocional o de autocuidado.",
    ]

    alturas = [43, 58, 45, 35, 35, 38, 50, 45, 45, 42, 38]

    for i, pregunta in enumerate(preguntas, start=1):
        row_h = alturas[i - 1]


        c.rect(tabla_x, y - row_h, tabla_w, row_h)


        c.line(tabla_x + col_num, y, tabla_x + col_num, y - row_h)
        c.line(tabla_x + col_num + col_pregunta, y, tabla_x + col_num + col_pregunta, y - row_h)
        c.line(tabla_x + col_num + col_pregunta + col_si, y, tabla_x + col_num + col_pregunta + col_si, y - row_h)


        c.setFont("Helvetica-Bold", 9)
        c.drawCentredString(tabla_x + col_num / 2, y - (row_h / 2) - 3, str(i))


        c.setFont("Helvetica", 7.4)
        lineas = wrap(pregunta, 92)
        text_y = y - 13
        for linea in lineas[:4]:
            c.drawString(tabla_x + col_num + 5, text_y, linea)
            text_y -= 9


        respuesta = limpiar_texto(datos.get(f"tamizaje_{i}", ""))

        si_x = tabla_x + col_num + col_pregunta + (col_si / 2)
        no_x = tabla_x + col_num + col_pregunta + col_si + (col_no / 2)
        marca_y = y - (row_h / 2) - 4

        c.setFont("Helvetica-Bold", 12)
        if respuesta == "Sí":
            c.drawCentredString(si_x, marca_y, "X")
        elif respuesta == "No":
            c.drawCentredString(no_x, marca_y, "X")

        y -= row_h

    y -= 18


    c.setFont("Helvetica-Bold", 7.5)
    nota = (
        "Nota: Una respuesta positiva a cualquiera de estas preguntas es sugestiva "
        "de que la persona está siendo afectada por alguna forma de violencia."
    )
    c.drawString(margen, y, nota)

    y -= 30


    c.setFont("Helvetica-Bold", 8)
    c.drawString(margen, y, "Observaciones:")

    obs_x = margen + 85
    obs_w = ancho - 85
    c.line(obs_x, y - 2, margen + ancho, y - 2)

    c.setFont("Helvetica", 8)
    obs_lineas = wrap(datos.get("observaciones", ""), 105)[:2]


    linea_y = y - 2
    for i, linea in enumerate(obs_lineas):
        actual_line_y = linea_y - (i * 14)
        c.drawString(obs_x + 3, actual_line_y + 3, cortar(linea, 115))
        if i > 0:
            c.line(obs_x, actual_line_y, margen + ancho, actual_line_y)



    dibujar_firma_medico_responsable(
        c,
        datos,
        page_w,
        page_h,
        margen,
        y_linea=28,
        etiqueta_nombre="NOMBRE DEL MÉDICO RESPONSABLE",
        etiqueta_firma="FIRMA Y SELLO DEL MÉDICO RESPONSABLE",
        fallback_texto=datos.get("nombre_cargo_firma_sello", ""),
        firma_w_max=125,
        firma_h=22,
        firma_y_offset=3,
        nombre_y_offset=24,
        area_y_offset=14
    )

    c.save()
    return ruta

def encabezado_subsecuente(c, pagina):
    x = MARGIN
    y = 10
    box(c, x, y, CONTENT_W, 48)

    logo = ruta_recurso(os.path.join("img", "logo_demo.png"))
    if os.path.exists(logo):
        try:
            c.drawImage(
                logo,
                x + 8,
                PAGE_H - y - 40,
                width=115,
                height=30,
                preserveAspectRatio=True,
                mask="auto"
            )
        except Exception:
            c.setFont("Helvetica-Bold", 18)
            c.drawString(x + 20, PAGE_H - y - 28, "DEMO")
    else:
        c.setFont("Helvetica-Bold", 18)
        c.drawString(x + 20, PAGE_H - y - 28, "DEMO")

    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(PAGE_W / 2, PAGE_H - y - 12, "CENTRO DE SALUD DEMOSTRATIVO")
    c.drawCentredString(PAGE_W / 2, PAGE_H - y - 26, "GERENCIA DE SALUD")
    c.setFont("Helvetica-Bold", 9)
    c.drawCentredString(PAGE_W / 2, PAGE_H - y - 40, "HOJA DE CONTROL SUBSECUENTE ATENCIÓN ADOLESCENTES")

    box(c, PAGE_W - 155, y, 130, 48)
    draw_text(c, PAGE_W - 148, y + 16, "Centro de atención", bold=True, size=6)


def encabezado_subsecuente(c, pagina):
    x = MARGIN
    y = 10
    box(c, x, y, CONTENT_W, 48)

    logo = ruta_recurso(os.path.join("img", "logo_demo.png"))
    if os.path.exists(logo):
        try:
            c.drawImage(
                logo,
                x + 8,
                PAGE_H - y - 40,
                width=115,
                height=30,
                preserveAspectRatio=True,
                mask="auto"
            )
        except Exception:
            c.setFont("Helvetica-Bold", 18)
            c.drawString(x + 20, PAGE_H - y - 28, "DEMO")
    else:
        c.setFont("Helvetica-Bold", 18)
        c.drawString(x + 20, PAGE_H - y - 28, "DEMO")

    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(PAGE_W / 2, PAGE_H - y - 12, "CENTRO DE SALUD DEMOSTRATIVO")
    c.drawCentredString(PAGE_W / 2, PAGE_H - y - 26, "GERENCIA DE SALUD")
    c.setFont("Helvetica-Bold", 9)
    c.drawCentredString(PAGE_W / 2, PAGE_H - y - 40, "HOJA DE CONTROL SUBSECUENTE ATENCIÓN ADOLESCENTES")

    box(c, PAGE_W - 155, y, 130, 48)
    draw_text(c, PAGE_W - 148, y + 16, "Centro de atención", bold=True, size=6)


def generar_pdf_subsecuente(datos):
    os.makedirs("pdf", exist_ok=True)

    nombre = limpiar_nombre_archivo(datos.get("nombre_adolescente", "") or "subsecuente")
    fecha_archivo = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta = os.path.join("pdf", f"subsecuente_{nombre}_{fecha_archivo}.pdf")

    c = canvas.Canvas(ruta, pagesize=PAGE_SIZE)

    pagina_subsecuente_1(c, datos)
    c.showPage()
    pagina_subsecuente_2(c, datos)

    c.save()
    return ruta


def pagina_subsecuente_1(c, d):
    global DRAW_SCALE, FONT_SCALE
    DRAW_SCALE = 0.88
    FONT_SCALE = 0.84

    encabezado_subsecuente(c, "1 de 2")
    y = 62

    y = subsecuente_datos_generales(c, d, y)
    y = subsecuente_datos_consulta(c, d, y)
    y = subsecuente_educacion_trabajo(c, d, y)
    y = subsecuente_gineco_urologico(c, d, y)
    y = subsecuente_sexualidad(c, d, y)

    pie(c, "1 de 2")


def pagina_subsecuente_2(c, d):
    global DRAW_SCALE, FONT_SCALE
    DRAW_SCALE = 0.82
    FONT_SCALE = 0.82

    y = 16
    y = subsecuente_examen_fisico(c, d, y)
    y = subsecuente_impresion_plan_referencias(c, d, y)
    dibujar_firma_medico_responsable(c, d, PAGE_W, PAGE_H, MARGIN, y_linea=28)

    pie(c, "2 de 2")


def subsecuente_datos_generales(c, d, y):
    x = MARGIN
    w = CONTENT_W
    title(c, x, y, w, "DATOS GENERALES")
    y += 10

    row_h = 15
    cell(c, x, y, 382, row_h, "Nombre del adolescente", v(d, "nombre_adolescente"))
    cell(c, x + 382, y, 110, row_h, "Carnet", v(d, "carnet"))
    cell(c, x + 492, y, 120, row_h, "# Afiliación", v(d, "afiliacion"))
    opts(c, x + 612, y, 140, row_h, "Sexo", ["M", "F"], v(d, "sexo"), cols=2, ox=52, oy=9)
    y += row_h

    opts(c, x, y, 300, row_h, "Tipo derechohabiente", ["Cotizante", "Beneficiario", "Otro"], v(d, "tipo_derechohabiente"), otro=v(d, "tipo_derechohabiente_otro"), cols=3, ox=70, oy=9)
    cell(c, x + 300, y, 145, row_h, "Fecha nacimiento", v(d, "fecha_nacimiento"))
    cell(c, x + 445, y, 65, row_h, "Edad", v(d, "edad"))
    cell(c, x + 510, y, 242, row_h, "Lugar de nacimiento", v(d, "lugar_nacimiento"))
    y += row_h

    cell(c, x, y, 300, row_h, "Dirección", v(d, "direccion"))
    opts(c, x + 300, y, 160, row_h, "Zona", ["Urbano", "Rural"], v(d, "zona"), cols=2, ox=50, oy=9, start_x=55, start_y=9)
    opts(c, x + 460, y, 292, row_h, "Estado civil", ["Soltero", "Casado", "Acompañado", "Separado"], v(d, "estado_civil"), cols=4, ox=58, oy=9, start_x=65, start_y=9)
    y += row_h

    cell(c, x, y, 190, row_h, "Municipio", v(d, "municipio"))
    cell(c, x + 190, y, 190, row_h, "Departamento", v(d, "departamento"))
    cell(c, x + 380, y, 186, row_h, "Teléfono casa", v(d, "telefono_casa"))
    cell(c, x + 566, y, 186, row_h, "Teléfono celular", v(d, "telefono_celular"))
    y += row_h

    cell(c, x, y, w, row_h, "Correo electrónico", v(d, "correo"))
    y += row_h

    return y + 4


def subsecuente_datos_consulta(c, d, y):
    x = MARGIN
    w = CONTENT_W
    title(c, x, y, w, "DATOS DE LA CONSULTA")
    y += 10

    cell(c, x, y, 170, 15, "Fecha y hora consulta", v(d, "fecha_hora_consulta"))
    opts(c, x + 170, y, 330, 15, "Tipo consulta", ["Inscripción", "Subsecuente", "Morbilidad", "Referida"], v(d, "tipo_consulta"), cols=4, ox=62, oy=9)
    opts(c, x + 500, y, 252, 15, "Especialidad", ["General", "Familiar", "Pediatra", "Otro"], v(d, "especialidad"), otro=v(d, "especialidad_otro"), cols=4, ox=48, oy=9)
    y += 15

    cell(c, x, y, 260, 15, "Médico consultante", v(d, "medico_consultante"))
    cell(c, x + 260, y, 492, 15, "Consulta por", v(d, "consulta_por"))
    y += 15

    opts(c, x, y, 145, 46, "¿Adolescente viene acompañado?", ["Sí", "No"], v(d, "viene_acompanado"), cols=1, ox=0, oy=8, start_x=92, start_y=14)
    opts(c, x + 145, y, 135, 46, 'Si respuesta es "Sí"', ["Madre", "Padre", "Pareja", "Otro"], v(d, "acompanante"), otro=v(d, "acompanante_otro"), cols=1, ox=0, oy=8, start_x=10, start_y=16)
    textarea(c, x + 280, y, 472, 46, "Descripción del motivo de consulta", v(d, "motivo_consulta"), lines=4)
    y += 46

    return y + 4


def subsecuente_educacion_trabajo(c, d, y):
    x = MARGIN
    w = CONTENT_W
    title(c, x, y, w, "EDUCACIÓN Y TRABAJO")
    y += 10

    opts(c, x, y, 150, 15, "Estudia", ["Sí", "No"], v(d, "estudia"), cols=2, ox=38, oy=8, start_x=65, start_y=8)
    cell(c, x + 150, y, 300, 15, 'Si "Sí", centro al que asiste', v(d, "centro_estudio"))
    cell(c, x + 450, y, 302, 15, 'Si "No", motivo', v(d, "motivo_no_estudia"))
    y += 15

    opts(c, x, y, 275, 15, "Nivel escolar actual", ["Ninguno", "Básico", "Superior"], v(d, "nivel_escolar"), cols=3, ox=55, oy=8, start_x=85, start_y=8)
    opts(c, x + 275, y, 155, 15, "Educación no formal", ["Sí", "No"], v(d, "educacion_no_formal"), cols=2, ox=38, oy=8, start_x=110, start_y=8)
    cell(c, x + 430, y, 130, 15, "Grado actual", v(d, "grado_actual"))
    opts(c, x + 560, y, 192, 15, "¿Ha repetido años?", ["Sí", "No"], v(d, "repetido_anios"), cols=2, ox=38, oy=8, start_x=95, start_y=8)
    y += 15

    cell(c, x, y, 210, 15, "Causa repetición", v(d, "causa_repetido"))
    opts(c, x + 210, y, 160, 15, "Deserción/Exclusión", ["Sí", "No"], v(d, "desercion"), cols=2, ox=38, oy=8, start_x=100, start_y=8)
    cell(c, x + 370, y, 180, 15, "Causa", v(d, "causa_desercion"))
    opts(c, x + 550, y, 202, 15, "Problemas escuela", ["Sí", "No"], v(d, "problemas_escuela"), cols=2, ox=38, oy=8, start_x=98, start_y=8)
    y += 15

    opts(c, x, y, 330, 17, 'Si respondió "Sí"', ["Violencia", "Falta aceptación", "Falta adaptación", "Otro"], v(d, "tipo_problema_escuela"), otro=v(d, "tipo_problema_escuela_otro"), cols=4, ox=58, oy=8, start_x=86, start_y=9)
    opts(c, x + 330, y, 85, 35, "Trabaja", ["Sí", "No"], v(d, "trabaja"), cols=1, ox=0, oy=11, start_x=48, start_y=12)
    cell(c, x + 415, y, 110, 17, "Edad inicio", v(d, "edad_inicio_trabajo"))
    opts(c, x + 525, y, 227, 17, "Días trabajo", ["Todos", "Lun-Vie", "Fin semana", "Otro"], v(d, "dias_trabajo"), otro=v(d, "dias_trabajo_otro"), cols=4, ox=43, oy=8, start_x=70, start_y=9)

    cell(c, x, y + 17, 330, 18, "Observaciones educación", v(d, "observaciones_educacion_trabajo"), value_lines=1)
    cell(c, x + 415, y + 17, 110, 18, "Horas semana", v(d, "horas_trabajo_semana"))
    opts(c, x + 525, y + 17, 227, 18, "Horario", ["Mañana", "Tarde", "Noche", "Otro"], v(d, "horario_trabajo"), otro=v(d, "horario_trabajo_otro"), cols=4, ox=43, oy=8, start_x=52, start_y=10)
    y += 35

    opts(c, x, y, 250, 17, "Trabajo legalizado", ["Sí", "No"], v(d, "trabajo_legalizado"), cols=2, ox=40, oy=8, start_x=105, start_y=9)
    cell(c, x + 250, y, 235, 17, 'Si "No", explique', v(d, "explica_no_legalizado"))
    opts(c, x + 485, y, 267, 17, "Razón trabajo", ["Subsistencia", "Autonomía", "Obligado", "Otro"], v(d, "razon_trabajo"), otro=v(d, "razon_trabajo_otro"), cols=2, ox=80, oy=8, start_x=75, start_y=8)
    y += 17

    return y + 4


def subsecuente_gineco_urologico(c, d, y):
    x = MARGIN
    w = CONTENT_W
    title(c, x, y, w, "GINECO-UROLÓGICO")
    y += 10


    row_h = 24
    cell(c, x, y, 155, row_h, "Fecha última regla", v(d, "fecha_ultima_regla"))
    opts(c, x + 155, y, 155, row_h, "Ciclos regulares", ["Sí", "No"], v(d, "ciclos_regulares"), cols=2, ox=42, oy=8, start_x=92, start_y=15)
    opts(c, x + 310, y, 145, row_h, "Dismenorrea", ["Sí", "No"], v(d, "dismenorrea"), cols=2, ox=42, oy=8, start_x=82, start_y=15)
    opts(c, x + 455, y, 150, row_h, "Flujo patológico", ["Sí", "No"], v(d, "flujo_patologico"), cols=2, ox=42, oy=8, start_x=92, start_y=15)
    opts(c, x + 605, y, 147, row_h, "Infecciones", ["Sí", "No"], v(d, "infecciones"), cols=2, ox=42, oy=8, start_x=78, start_y=15)
    y += row_h

    opts(c, x, y, 150, row_h, "Tratamiento", ["Sí", "No"], v(d, "tratamiento"), cols=2, ox=42, oy=8, start_x=80, start_y=15)
    cell(c, x + 150, y, 245, row_h, "¿Cuál tratamiento?", v(d, "cual_tratamiento"))
    opts(c, x + 395, y, 120, row_h, "Embarazos", ["Sí", "No"], v(d, "embarazos"), cols=2, ox=42, oy=8, start_x=70, start_y=15)
    opts(c, x + 515, y, 105, row_h, "Hijos", ["Sí", "No"], v(d, "hijos"), cols=2, ox=42, oy=8, start_x=48, start_y=15)
    opts(c, x + 620, y, 132, row_h, "Abortos", ["Sí", "No"], v(d, "abortos"), cols=2, ox=42, oy=8, start_x=62, start_y=15)
    y += row_h

    opts(c, x, y, 190, row_h, "Secreción peneana", ["Sí", "No"], v(d, "secrecion_peneana"), cols=2, ox=42, oy=8, start_x=105, start_y=15)
    textarea(c, x + 190, y, w - 190, row_h, "Observaciones", v(d, "observaciones_gineco"), lines=1)
    y += row_h

    return y + 4


def subsecuente_sexualidad(c, d, y):
    x = MARGIN
    w = CONTENT_W
    title(c, x, y, w, "SEXUALIDAD / PAREJA SEXUAL")
    y += 10


    opts(c, x, y, 190, 42, "Pareja sexual", ["Pareja única", "Más de una pareja", "No"], v(d, "pareja_sexual"), cols=1, ox=0, oy=9, start_x=10, start_y=17)
    cell(c, x + 190, y, 145, 42, "Edad inicio relaciones", v(d, "edad_inicio_relaciones"))
    opts(c, x + 335, y, 205, 42, "Dificultades relación sexual", ["Sí", "No"], v(d, "dificultades_relacion"), cols=2, ox=50, oy=8, start_x=120, start_y=26)
    cell(c, x + 540, y, 212, 42, "Inicio métodos anticonceptivos", v(d, "inicio_metodos_anticonceptivos"), value_lines=2)
    y += 42

    opts(c, x, y, 170, 30, "Consejería", ["Sí", "No"], v(d, "consejeria"), cols=2, ox=50, oy=8, start_x=88, start_y=18)
    textarea(c, x + 170, y, w - 170, 30, "Métodos anticonceptivos que utiliza", v(d, "metodo_anticonceptivo"), lines=2)
    y += 30

    opts(c, x, y, 170, 28, "Uso de condón", ["Sí", "No"], v(d, "uso_condon"), cols=2, ox=50, oy=8, start_x=90, start_y=17)
    opts(c, x + 170, y, 170, 28, "ACO emergencia", ["Sí", "No"], v(d, "aco_emergencia"), cols=2, ox=50, oy=8, start_x=92, start_y=17)
    opts(c, x + 340, y, 210, 28, "Alto riesgo reproductivo", ["Sí", "No"], v(d, "alto_riesgo_reproductivo"), cols=2, ox=50, oy=8, start_x=125, start_y=17)
    cell(c, x + 550, y, 202, 28, "Explique", v(d, "explica_alto_riesgo"), value_lines=1)
    y += 28

    opts(c, x, y, 330, 28, "Referencia clínica alto riesgo reproductivo", ["Sí", "No"], v(d, "referencia_clinica_riesgo"), cols=2, ox=50, oy=8, start_x=210, start_y=17)
    cell(c, x + 330, y, w - 330, 28, 'Si es "No", explique', v(d, "explica_no_referencia"), value_lines=1)
    y += 28

    textarea(c, x, y, w, 26, "Observaciones", v(d, "observaciones_pareja"), lines=1)
    y += 26

    return y + 4


def subsecuente_examen_fisico(c, d, y):
    x = MARGIN
    w = CONTENT_W
    title(c, x, y, w, "EXAMEN FÍSICO")
    y += 10

    cell(c, x, y, 70, 32, "Peso", v(d, "peso"))
    cell(c, x + 70, y, 70, 32, "Talla", v(d, "talla"))
    cell(c, x + 140, y, 62, 32, "IMC", v(d, "imc"))
    opts(c, x + 202, y, 235, 32, "Estado nutricional", ["Obesidad", "Sobrepeso", "Normal", "Delgadez", "Delgadez severa"], v(d, "estado_nutricional"), cols=2, ox=86, oy=8, start_x=112, start_y=10)
    opts(c, x + 437, y, 165, 32, "Talla para edad", ["Alta", "Normal", "Retardo", "Retardo severo"], v(d, "talla_edad"), cols=2, ox=72, oy=8, start_x=85, start_y=10)
    cell(c, x + 602, y, 55, 32, "Presión", v(d, "presion_arterial"))
    cell(c, x + 657, y, 47, 32, "FC", v(d, "frecuencia_cardiaca"))
    cell(c, x + 704, y, 48, 32, "Temp.", v(d, "temperatura"))
    y += 32

    partes = [
        ("(1) Cabeza", "cabeza"),
        ("(2) Agudeza visual", "agudeza_visual_ojos"),
        ("(3) Oídos", "oidos"),
        ("(4) Boca y dientes", "boca_y_dientes"),
        ("(5) Cuello/tiroides", "cuello_y_tiroides"),
        ("(6) Tórax/mamas", "torax_y_mamas"),
        ("(7) Cardiopulmonar", "cardiopulmonar"),
        ("(8) Abdomen", "abdomen"),
        ("(9) Genitourinario", "genitourinario"),
        ("(10) Columna", "columna"),
        ("(11) Ext. superiores", "extremidades_superiores"),
        ("(12) Ext. inferiores", "extremidades_inferiores"),
        ("(13) Neurológico", "neurologico"),
        ("(14) Sist. tegumentario", "sistema_tegumentario"),
    ]

    col_w = w / 2
    row_h = 13
    for i, (label, key) in enumerate(partes):
        col = i // 7
        row = i % 7
        cx = x + col * col_w
        cy = y + row * row_h
        valor = v(d, f"examen_{key}")
        explique = v(d, f"explique_{key}")
        box(c, cx, cy, col_w, row_h)
        draw_text(c, cx + 3, cy + 8, cortar(label, 24), bold=True, size=4.7)
        option_marks(c, cx + 92, cy + 8, ["Normal", "Anormal"], valor, cols=2, ox=55, oy=7, size=4.4)
        draw_text(c, cx + 205, cy + 8, cortar(explique, 34), size=4.4)

    y += row_h * 7

    cell(c, x, y, 90, 17, "Tanner mamas", v(d, "tanner_mamas"))
    cell(c, x + 90, y, 90, 17, "Genitales", v(d, "tanner_genitales"))
    cell(c, x + 180, y, 90, 17, "Vello púbico", v(d, "tanner_vello_pubico"))
    opts(c, x + 270, y, 180, 17, "Signos violencia", ["Sí", "No"], v(d, "signos_violencia"), cols=2, ox=38, oy=8, start_x=105, start_y=9)
    cell(c, x + 450, y, 150, 17, 'Si "Sí", explique', v(d, "explica_violencia"))
    opts(c, x + 600, y, 152, 17, "Reporte juntas", ["Sí", "No"], v(d, "reporte_juntas"), cols=2, ox=38, oy=8, start_x=92, start_y=9)
    y += 17

    cell(c, x, y, 260, 17, 'Si reporte es "No", explique', v(d, "explica_no_reporte_juntas"))
    textarea(c, x + 260, y, 492, 17, "Observaciones", v(d, "observaciones_examen_fisico"), lines=1)
    y += 17

    return y + 4


def subsecuente_impresion_plan_referencias(c, d, y):
    x = MARGIN
    w = CONTENT_W

    title(c, x, y, w, "IMPRESIÓN DIAGNÓSTICA")
    y += 10
    textarea(c, x, y, w, 24, "Impresión diagnóstica", v(d, "impresion_diagnostica"), lines=2)
    y += 24

    title(c, x, y, w, "FACTORES DE RIESGO PSICOSOCIALES")
    y += 10
    textarea(c, x, y, 310, 24, "Componentes de historia clínica", v(d, "componentes_historia_clinica"), lines=2)
    textarea(c, x + 310, y, 442, 24, "Factores de riesgo identificados", v(d, "factores_riesgo_identificados"), lines=2)
    y += 24

    textarea(c, x, y, 376, 24, "Prescripciones", v(d, "prescripciones"), lines=2)
    textarea(c, x + 376, y, 376, 24, "Plan", v(d, "plan"), lines=2)
    y += 24

    title(c, x, y, w, "REFERENCIAS Y REMISIONES")
    y += 10
    cell(c, x, y, 180, 15, "Referencias", v(d, "referencias"))
    cell(c, x + 180, y, 145, 15, "Centro de salud", v(d, "isss_centro"))
    cell(c, x + 325, y, 145, 15, "Especialidad", v(d, "isss_especialidad"))
    cell(c, x + 470, y, 145, 15, "Centro externo", v(d, "minsal_centro"))
    cell(c, x + 615, y, 137, 15, "Especialidad", v(d, "minsal_especialidad"))
    y += 15

    cell(c, x, y, 160, 15, "Próxima cita", v(d, "proxima_cita"))
    y += 15

    return y + 2