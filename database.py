import sqlite3
import os
import json

DB_FOLDER = os.path.join(os.path.expanduser("~"), "Atencion adolescentes - Demo portafolio")
DB_PATH = os.path.join(DB_FOLDER, "adolescentes.db")


def conectar():
    os.makedirs(DB_FOLDER, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def crear_tabla():
    conn = conectar()
    cursor = conn.cursor()


    cursor.execute("""
        CREATE TABLE IF NOT EXISTS adolescentes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT,
            afiliacion TEXT,
            edad TEXT,
            sexo TEXT,
            direccion TEXT,
            telefono TEXT,
            responsable TEXT,
            consulta TEXT,
            motivo TEXT,
            antecedentes TEXT,
            vivienda TEXT,
            educacion TEXT,
            trabajo TEXT,
            observaciones TEXT,
            datos_json TEXT
        )
    """)


    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tamizaje_violencia (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_adolescente TEXT,
            nombre TEXT,
            afiliacion TEXT,
            fecha TEXT,
            centro_atencion TEXT,
            observaciones TEXT,
            nombre_cargo_firma_sello TEXT,
            datos_json TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subsecuente_adolescentes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_adolescente TEXT,
            afiliacion TEXT,
            carnet TEXT,
            edad TEXT,
            sexo TEXT,
            fecha_hora_consulta TEXT,
            tipo_consulta TEXT,
            medico_consultante TEXT,
            consulta_por TEXT,
            datos_json TEXT
        )
    """)


    cursor.execute("PRAGMA table_info(adolescentes)")
    columnas_adolescentes = [col[1] for col in cursor.fetchall()]

    if "datos_json" not in columnas_adolescentes:
        cursor.execute("ALTER TABLE adolescentes ADD COLUMN datos_json TEXT")


    cursor.execute("PRAGMA table_info(tamizaje_violencia)")
    columnas_tamizaje = [col[1] for col in cursor.fetchall()]

    columnas_necesarias_tamizaje = {
        "id_adolescente": "TEXT",
        "nombre": "TEXT",
        "afiliacion": "TEXT",
        "fecha": "TEXT",
        "centro_atencion": "TEXT",
        "observaciones": "TEXT",
        "nombre_cargo_firma_sello": "TEXT",
        "datos_json": "TEXT",
    }

    for columna, tipo in columnas_necesarias_tamizaje.items():
        if columna not in columnas_tamizaje:
            cursor.execute(f"ALTER TABLE tamizaje_violencia ADD COLUMN {columna} {tipo}")

    conn.commit()
    conn.close()


def guardar_adolescente(datos):
    """
    Guarda el formulario 1.
    Si recibe un diccionario, guarda todo el formulario en datos_json.
    """
    crear_tabla()

    conn = conectar()
    cursor = conn.cursor()

    if isinstance(datos, dict):
        datos_json = json.dumps(datos, ensure_ascii=False)

        datos_base = (
            datos.get("nombre", ""),
            datos.get("afiliacion", ""),
            datos.get("edad", ""),
            datos.get("sexo", ""),
            datos.get("direccion", ""),
            datos.get("telefono_celular", ""),
            datos.get("acompanante", ""),
            datos.get("tipo_consulta", ""),
            datos.get("motivo_consulta", ""),
            datos.get("familiares_explique", ""),
            datos.get("vivienda", ""),
            datos.get("nivel_escolar", ""),
            datos.get("trabaja", ""),
            datos.get("personales_otros", ""),
            datos_json
        )

        cursor.execute("""
            INSERT INTO adolescentes (
                nombre, afiliacion, edad, sexo, direccion, telefono,
                responsable, consulta, motivo, antecedentes, vivienda,
                educacion, trabajo, observaciones, datos_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, datos_base)

    else:
        cursor.execute("""
            INSERT INTO adolescentes (
                nombre, afiliacion, edad, sexo, direccion, telefono,
                responsable, consulta, motivo, antecedentes, vivienda,
                educacion, trabajo, observaciones
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, datos)

    conn.commit()
    conn.close()


def buscar_adolescentes(nombre="", afiliacion=""):
    crear_tabla()

    conn = conectar()
    cursor = conn.cursor()

    nombre = nombre.strip()
    afiliacion = afiliacion.strip()

    consulta = """
        SELECT id, nombre, afiliacion, edad, sexo, telefono
        FROM adolescentes
        WHERE 1=1
    """

    parametros = []

    if nombre:
        consulta += " AND nombre LIKE ?"
        parametros.append(f"%{nombre}%")

    if afiliacion:
        consulta += " AND afiliacion LIKE ?"
        parametros.append(f"%{afiliacion}%")

    consulta += " ORDER BY id DESC"

    cursor.execute(consulta, parametros)

    resultados = cursor.fetchall()
    conn.close()
    return resultados


def obtener_adolescente_por_id(id_adolescente):
    crear_tabla()

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT datos_json
        FROM adolescentes
        WHERE id = ?
    """, (id_adolescente,))

    fila = cursor.fetchone()
    conn.close()

    if not fila:
        return None

    datos_json = fila[0]

    if not datos_json:
        return None

    try:
        return json.loads(datos_json)
    except Exception:
        return None


def actualizar_adolescente(id_adolescente, datos):
    crear_tabla()

    conn = conectar()
    cursor = conn.cursor()

    datos_json = json.dumps(datos, ensure_ascii=False)

    datos_base = (
        datos.get("nombre", ""),
        datos.get("afiliacion", ""),
        datos.get("edad", ""),
        datos.get("sexo", ""),
        datos.get("direccion", ""),
        datos.get("telefono_celular", ""),
        datos.get("acompanante", ""),
        datos.get("tipo_consulta", ""),
        datos.get("motivo_consulta", ""),
        datos.get("familiares_explique", ""),
        datos.get("vivienda", ""),
        datos.get("nivel_escolar", ""),
        datos.get("trabaja", ""),
        datos.get("personales_otros", ""),
        datos_json,
        id_adolescente
    )

    cursor.execute("""
        UPDATE adolescentes
        SET
            nombre = ?,
            afiliacion = ?,
            edad = ?,
            sexo = ?,
            direccion = ?,
            telefono = ?,
            responsable = ?,
            consulta = ?,
            motivo = ?,
            antecedentes = ?,
            vivienda = ?,
            educacion = ?,
            trabajo = ?,
            observaciones = ?,
            datos_json = ?
        WHERE id = ?
    """, datos_base)

    conn.commit()
    conn.close()






def guardar_tamizaje_violencia(datos, id_adolescente=None):
    """
    Guarda el Formulario 2: Hoja de Tamizaje para detectar violencia en adolescentes.
    """
    crear_tabla()

    conn = conectar()
    cursor = conn.cursor()

    datos_json = json.dumps(datos, ensure_ascii=False)

    cursor.execute("""
        INSERT INTO tamizaje_violencia (
            id_adolescente,
            nombre,
            afiliacion,
            fecha,
            centro_atencion,
            observaciones,
            nombre_cargo_firma_sello,
            datos_json
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        id_adolescente,
        datos.get("nombre", ""),
        datos.get("afiliacion", ""),
        datos.get("fecha", ""),
        datos.get("centro_atencion", ""),
        datos.get("observaciones", ""),
        datos.get("nombre_cargo_firma_sello", ""),
        datos_json
    ))

    conn.commit()
    conn.close()


def buscar_tamizajes_violencia(nombre="", afiliacion=""):
    """
    Busca registros guardados del Formulario 2.
    """
    crear_tabla()

    conn = conectar()
    cursor = conn.cursor()

    nombre = nombre.strip()
    afiliacion = afiliacion.strip()

    consulta = """
        SELECT id, nombre, afiliacion, fecha, centro_atencion
        FROM tamizaje_violencia
        WHERE 1=1
    """

    parametros = []

    if nombre:
        consulta += " AND nombre LIKE ?"
        parametros.append(f"%{nombre}%")

    if afiliacion:
        consulta += " AND afiliacion LIKE ?"
        parametros.append(f"%{afiliacion}%")

    consulta += " ORDER BY id DESC"

    cursor.execute(consulta, parametros)

    resultados = cursor.fetchall()
    conn.close()
    return resultados


def obtener_tamizaje_violencia_por_id(id_tamizaje):
    """
    Obtiene un tamizaje guardado por ID.
    """
    crear_tabla()

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT datos_json
        FROM tamizaje_violencia
        WHERE id = ?
    """, (id_tamizaje,))

    fila = cursor.fetchone()
    conn.close()

    if not fila:
        return None

    datos_json = fila[0]

    if not datos_json:
        return None

    try:
        return json.loads(datos_json)
    except Exception:
        return None


def actualizar_tamizaje_violencia(id_tamizaje, datos, id_adolescente=None):
    """
    Actualiza un registro existente del Formulario 2.
    """
    crear_tabla()

    conn = conectar()
    cursor = conn.cursor()

    datos_json = json.dumps(datos, ensure_ascii=False)

    cursor.execute("""
        UPDATE tamizaje_violencia
        SET
            id_adolescente = ?,
            nombre = ?,
            afiliacion = ?,
            fecha = ?,
            centro_atencion = ?,
            observaciones = ?,
            nombre_cargo_firma_sello = ?,
            datos_json = ?
        WHERE id = ?
    """, (
        id_adolescente,
        datos.get("nombre", ""),
        datos.get("afiliacion", ""),
        datos.get("fecha", ""),
        datos.get("centro_atencion", ""),
        datos.get("observaciones", ""),
        datos.get("nombre_cargo_firma_sello", ""),
        datos_json,
        id_tamizaje
    ))

    conn.commit()
    conn.close()






def guardar_subsecuente(datos):
    crear_tabla()

    conn = conectar()
    cursor = conn.cursor()

    datos_json = json.dumps(datos, ensure_ascii=False)

    cursor.execute("""
        INSERT INTO subsecuente_adolescentes (
            nombre_adolescente,
            afiliacion,
            carnet,
            edad,
            sexo,
            fecha_hora_consulta,
            tipo_consulta,
            medico_consultante,
            consulta_por,
            datos_json
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        datos.get("nombre_adolescente", ""),
        datos.get("afiliacion", ""),
        datos.get("carnet", ""),
        datos.get("edad", ""),
        datos.get("sexo", ""),
        datos.get("fecha_hora_consulta", ""),
        datos.get("tipo_consulta", ""),
        datos.get("medico_consultante", ""),
        datos.get("consulta_por", ""),
        datos_json
    ))

    conn.commit()
    conn.close()


def buscar_subsecuentes(nombre_adolescente="", afiliacion=""):
    crear_tabla()

    conn = conectar()
    cursor = conn.cursor()

    nombre_adolescente = nombre_adolescente.strip()
    afiliacion = afiliacion.strip()

    consulta = """
        SELECT id, nombre_adolescente, afiliacion, carnet, edad, sexo, fecha_hora_consulta
        FROM subsecuente_adolescentes
        WHERE 1=1
    """

    parametros = []

    if nombre_adolescente:
        consulta += " AND nombre_adolescente LIKE ?"
        parametros.append(f"%{nombre_adolescente}%")

    if afiliacion:
        consulta += " AND afiliacion LIKE ?"
        parametros.append(f"%{afiliacion}%")

    consulta += " ORDER BY id DESC"

    cursor.execute(consulta, parametros)
    resultados = cursor.fetchall()

    conn.close()
    return resultados


def obtener_subsecuente_por_id(id_subsecuente):
    crear_tabla()

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT datos_json
        FROM subsecuente_adolescentes
        WHERE id = ?
    """, (id_subsecuente,))

    fila = cursor.fetchone()
    conn.close()

    if not fila:
        return None

    try:
        return json.loads(fila[0])
    except Exception:
        return None


def actualizar_subsecuente(id_subsecuente, datos):
    crear_tabla()

    conn = conectar()
    cursor = conn.cursor()

    datos_json = json.dumps(datos, ensure_ascii=False)

    cursor.execute("""
        UPDATE subsecuente_adolescentes
        SET
            nombre_adolescente = ?,
            afiliacion = ?,
            carnet = ?,
            edad = ?,
            sexo = ?,
            fecha_hora_consulta = ?,
            tipo_consulta = ?,
            medico_consultante = ?,
            consulta_por = ?,
            datos_json = ?
        WHERE id = ?
    """, (
        datos.get("nombre_adolescente", ""),
        datos.get("afiliacion", ""),
        datos.get("carnet", ""),
        datos.get("edad", ""),
        datos.get("sexo", ""),
        datos.get("fecha_hora_consulta", ""),
        datos.get("tipo_consulta", ""),
        datos.get("medico_consultante", ""),
        datos.get("consulta_por", ""),
        datos_json,
        id_subsecuente
    ))

    conn.commit()
    conn.close()