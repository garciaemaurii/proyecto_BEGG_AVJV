
# ==========================================
# 1. IMPORTACION DE LIBRERIAS
# ==========================================

import os
import sqlite3
from functools import wraps

# Importamos las herramientas necesarias de Flask
from flask import Flask, render_template, request, redirect, url_for, session, flash

# Importamos funciones para proteger y verificar contraseñas
from werkzeug.security import generate_password_hash, check_password_hash

# Importamos las herramientas para conectar con MongoDB
from pymongo import MongoClient
from bson.objectid import ObjectId
from pymongo.errors import PyMongoError
import re

# ==========================================
# 2. CONFIGURACION DE FLASK
# ==========================================

# Creamos la aplicacion web
app = Flask(__name__)

# Establecemos la clave para proteger las sesiones
app.secret_key = os.getenv("SECRET_KEY", "cambia-esta-clave-para-produccion")

# Obtenemos la ubicacion de la carpeta del proyecto
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Establecemos la ubicacion de la base de datos SQLite
DB_PATH = os.path.join(BASE_DIR, "database.db")


# ==========================================
# 3. CONEXION CON SQLITE
# ==========================================

# Creamos una funcion para conectar con la base de datos
def get_sqlite_connection():
    conn = sqlite3.connect(DB_PATH)

    # Permite acceder a los datos mediante el nombre de las columnas
    conn.row_factory = sqlite3.Row

    # Regresamos la conexion
    return conn


# ==========================================
# 4. INICIALIZACION DE SQLITE
# ==========================================

# Creamos la tabla de usuarios y el administrador inicial
def init_sqlite():
    with get_sqlite_connection() as conn:

        # Creamos la tabla si todavia no existe
        conn.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)

        # Comprobamos si ya existe el administrador
        existe = conn.execute(
            "SELECT id FROM usuarios WHERE usuario = ?", ("admin",)
        ).fetchone()

        # Si no existe, creamos la cuenta de administrador
        if not existe:
            conn.execute(
                "INSERT INTO usuarios (usuario, password) VALUES (?, ?)",
                ("admin", generate_password_hash("sazon123"))
            )


# ==========================================
# 5. CONEXION CON MONGODB
# ==========================================

# Establecemos la direccion de conexion con MongoDB
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")

# Creamos la conexion con MongoDB
mongo_client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2500)

# Seleccionamos la base de datos de la tienda
db = mongo_client["sazon_express"]

# Seleccionamos la coleccion donde se guardan los productos
productos = db["productos"]


# ==========================================
# 6. PRODUCTOS INICIALES
# ==========================================

# Creamos una lista con los productos que apareceran al inicio
PRODUCTOS_INICIALES = [
    {
        "nombre": "Tacos de bistec",
        "categoria": "Tacos",
        "descripcion": "Tres tacos de bistec con cilantro y cebolla.",
        "precio": 65.0,
        "imagen": "https://images.unsplash.com/photo-1551504734-5ee1c4a1479b"
    },
    {
        "nombre": "Hamburguesa clásica",
        "categoria": "Hamburguesas",
        "descripcion": "Carne, queso, lechuga, jitomate y papas.",
        "precio": 89.0,
        "imagen": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd"
    },
    {
        "nombre": "Quesadillas",
        "categoria": "Antojitos",
        "descripcion": "Dos quesadillas de queso con salsa de la casa.",
        "precio": 55.0,
        "imagen": "https://images.unsplash.com/photo-1618040996337-56904b7850b9"
    },
    {
        "nombre": "Agua de horchata",
        "categoria": "Bebidas",
        "descripcion": "Agua fresca de horchata, 500 ml.",
        "precio": 25.0,
        "imagen": "https://images.unsplash.com/photo-1543255006-d6395b6f1171"
    }
]


# ==========================================
# 7. INSERTAR PRODUCTOS INICIALES
# ==========================================

# Comprobamos si la coleccion esta vacia
def asegurar_productos_iniciales():

    # Si no hay productos, agregamos los iniciales
    if productos.count_documents({}) == 0:
        productos.insert_many(PRODUCTOS_INICIALES)


# ==========================================
# 8. COMPROBAR CONEXION CON MONGODB
# ==========================================

# Verificamos si MongoDB esta disponible
def mongo_disponible():
    try:

        # Enviamos una comprobacion al servidor
        mongo_client.admin.command("ping")

        # Si funciona, regresamos verdadero
        return True

    except PyMongoError:

        # Si ocurre un error, regresamos falso
        return False


# ==========================================
# 9. PROTEGER EL ADMINISTRADOR
# ==========================================

# Creamos un decorador para proteger las rutas del administrador
def admin_requerido(func):

    @wraps(func)
    def decorada(*args, **kwargs):

        # Comprobamos si el usuario inicio sesion
        if "usuario" not in session:

            # Mostramos un mensaje de advertencia
            flash("Inicia sesión para entrar al administrador.", "warning")

            # Enviamos al usuario a la pagina de inicio de sesion
            return redirect(url_for("login"))

        # Si inicio sesion, permitimos entrar
        return func(*args, **kwargs)

    return decorada


# ==========================================
# 10. PAGINA PRINCIPAL
# ==========================================

# Creamos la ruta de inicio
@app.route("/")
def inicio():

    # Creamos una lista vacia para los productos destacados
    lista = []

    # Comprobamos si MongoDB esta disponible
    if mongo_disponible():

        # Insertamos los productos iniciales si hacen falta
        asegurar_productos_iniciales()

        # Obtenemos solamente los primeros tres productos
        lista = list(productos.find().limit(3))

    # Mostramos la pagina principal y enviamos los productos
    return render_template("index.html", destacados=lista)


# ==========================================
# 11. PAGINA DEL MENU
# ==========================================

# Creamos la ruta del menu
@app.route("/menu")
def menu():

    # Creamos una lista vacia
    lista = []

    # Verificamos la conexion con MongoDB
    if mongo_disponible():

        # Comprobamos que existan los productos iniciales
        asegurar_productos_iniciales()

        # Obtenemos todos los productos ordenados por nombre
        lista = list(productos.find().sort("nombre", 1))

    else:

        # Mostramos una advertencia si no hay conexion
        flash("No se pudo conectar con MongoDB. Inicia el servidor de MongoDB.", "warning")

    # Mostramos el menu con los productos obtenidos
    return render_template("menu.html", productos=lista)


# ==========================================
# 12. PAGINA DE CONTACTO
# ==========================================

# Creamos la ruta de contacto y permitimos GET y POST
@app.route("/contacto", methods=["GET", "POST"])
def contacto():

    # Comprobamos si el formulario fue enviado
    if request.method == "POST":

        # Obtenemos los datos del formulario y eliminamos espacios
        nombre = request.form.get("nombre", "").strip()
        correo = request.form.get("correo", "").strip()
        telefono = request.form.get("telefono", "").strip()
        asunto = request.form.get("asunto", "").strip()
        mensaje = request.form.get("mensaje", "").strip()

        # Comprobamos que todos los campos tengan informacion
        if all([nombre, correo, telefono, asunto, mensaje]):

            # Mostramos un mensaje de confirmacion
            flash("¡Gracias! Tu mensaje fue recibido (demostración escolar).", "success")

            # Regresamos a la pagina de contacto
            return redirect(url_for("contacto"))

        # Si falta algun dato, mostramos una advertencia
        flash("Completa todos los campos del formulario.", "warning")

    # Mostramos el formulario de contacto
    return render_template("contacto.html")


# ==========================================
# 13. INICIO DE SESION
# ==========================================

# Creamos la ruta para iniciar sesion
@app.route("/login", methods=["GET", "POST"])
def login():

    # Comprobamos si se enviaron los datos
    if request.method == "POST":

        # Obtenemos el usuario y la contraseña
        usuario = request.form.get("usuario", "").strip()
        password = request.form.get("password", "")

        # Buscamos la cuenta en la base de datos SQLite
        with get_sqlite_connection() as conn:
            cuenta = conn.execute(
                "SELECT * FROM usuarios WHERE usuario = ?", (usuario,)
            ).fetchone()

        # Verificamos que exista la cuenta y que la contraseña coincida
        if cuenta and check_password_hash(cuenta["password"], password):

            # Guardamos el usuario en la sesion
            session["usuario"] = cuenta["usuario"]

            # Mostramos un mensaje de confirmacion
            flash("Sesión iniciada correctamente.", "success")

            # Enviamos al administrador
            return redirect(url_for("admin"))

        # Si los datos son incorrectos, mostramos un error
        flash("Usuario o contraseña incorrectos.", "danger")

    # Mostramos la pagina de inicio de sesion
    return render_template("login.html")


# ==========================================
# 14. CERRAR SESION
# ==========================================

# Creamos la ruta para cerrar sesion
@app.route("/salir")
def salir():

    # Eliminamos los datos de la sesion
    session.clear()

    # Mostramos un mensaje de confirmacion
    flash("Sesión cerrada.", "success")

    # Regresamos a la pagina principal
    return redirect(url_for("inicio"))


# ==========================================
# 15. PANEL DE ADMINISTRACION
# ==========================================

# Creamos la ruta del administrador y la protegemos
@app.route("/admin")
@admin_requerido
def admin():

    # Creamos una lista vacia
    lista = []

    # Comprobamos si MongoDB esta disponible
    if mongo_disponible():

        # Insertamos los productos iniciales si hacen falta
        asegurar_productos_iniciales()

        # Obtenemos todos los productos ordenados por nombre
        lista = list(productos.find().sort("nombre", 1))

    else:

        # Mostramos una advertencia si MongoDB no funciona
        flash("MongoDB no está disponible. Revisa que el servicio esté iniciado.", "warning")

    # Mostramos el panel y enviamos la lista de productos
    return render_template("admin.html", productos=lista)


# ==========================================
# 16. AGREGAR PRODUCTOS
# ==========================================

# Creamos la ruta para agregar productos y la protegemos
@app.route("/admin/agregar", methods=["POST"])
@admin_requerido
def agregar_producto():

    # Obtenemos y validamos los datos del producto
    datos = obtener_datos_producto()

    # Comprobamos si los datos son incorrectos o estan incompletos
    if not datos:

        # Mostramos una advertencia
        flash("Revisa los datos: nombre, categoría, descripción y precio son obligatorios.", "warning")

    else:
        try:

            # Guardamos el nuevo producto en MongoDB
            productos.insert_one(datos)

            # Mostramos un mensaje de confirmacion
            flash("Producto agregado correctamente.", "success")

        except PyMongoError:

            # Mostramos un error si no se pudo guardar
            flash("No se pudo guardar. Verifica la conexión con MongoDB.", "danger")

    # Regresamos al panel de administracion
    return redirect(url_for("admin"))


# ==========================================
# 17. EDITAR PRODUCTOS
# ==========================================

# Creamos la ruta para editar un producto
@app.route("/admin/editar/<id>", methods=["GET", "POST"])
@admin_requerido
def editar_producto(id):

    try:

        # Buscamos el producto mediante su identificador
        producto = productos.find_one({"_id": ObjectId(id)})

    except Exception:

        # Si el identificador no es valido, dejamos el producto vacio
        producto = None

    # Comprobamos si el producto existe
    if not producto:

        # Mostramos una advertencia y regresamos al administrador
        flash("No se encontró el producto.", "warning")
        return redirect(url_for("admin"))

    # Comprobamos si se envio el formulario
    if request.method == "POST":

        # Obtenemos los nuevos datos del producto
        datos = obtener_datos_producto()

        # Si los datos son correctos, actualizamos el producto
        if datos:

            # Modificamos la informacion en MongoDB
            productos.update_one(
                {"_id": ObjectId(id)},
                {"$set": datos}
            )

            # Mostramos un mensaje de confirmacion
            flash("Producto actualizado correctamente.", "success")

            # Regresamos al panel
            return redirect(url_for("admin"))

        # Si faltan datos, mostramos una advertencia
        flash("Completa los datos del producto.", "warning")

    # Mostramos el formulario con los datos actuales
    return render_template("editar.html", producto=producto)


# ==========================================
# 18. ELIMINAR PRODUCTOS
# ==========================================

# Creamos la ruta para eliminar productos
@app.route("/admin/eliminar/<id>", methods=["POST"])
@admin_requerido
def eliminar_producto(id):

    try:

        # Eliminamos el producto mediante su identificador
        productos.delete_one({"_id": ObjectId(id)})

        # Mostramos un mensaje de confirmacion
        flash("Producto eliminado.", "success")

    except Exception:

        # Mostramos un mensaje si ocurre algun error
        flash("No se pudo eliminar el producto.", "danger")

    # Regresamos al panel de administracion
    return redirect(url_for("admin"))


# BUSCAR COMIDA EN EL MENU
@app.route("/buscar")
def buscar():

    nombre = request.args.get("nombre", "")

    lista = list(productos.find({
        "nombre": {
            "$regex": re.escape(nombre),
            "$options": "i"
        }
    }))

    mensaje = None

    if not lista:
        mensaje = "No se encontro ninguna comida"

    return render_template(
        "menu.html",
        productos=lista,
        mensaje=mensaje
    )


# ==========================================
# 19. OBTENER Y VALIDAR DATOS DEL PRODUCTO
# ==========================================

# Creamos una funcion para obtener los datos de los formularios
def obtener_datos_producto():

    # Obtenemos los datos y eliminamos espacios innecesarios
    nombre = request.form.get("nombre", "").strip()
    categoria = request.form.get("categoria", "").strip()
    descripcion = request.form.get("descripcion", "").strip()
    imagen = request.form.get("imagen", "").strip()

    try:

        # Convertimos el precio a un numero decimal
        precio = float(request.form.get("precio", ""))

    except ValueError:

        # Si el precio no es valido, regresamos un valor vacio
        return None

    # Comprobamos que los campos obligatorios esten completos
    # Tambien verificamos que el precio no sea negativo
    if not all([nombre, categoria, descripcion]) or precio < 0:
        return None

    # Regresamos los datos organizados para guardarlos en MongoDB
    return {
        "nombre": nombre,
        "categoria": categoria,
        "descripcion": descripcion,
        "precio": precio,
        "imagen": imagen or "https://images.unsplash.com/photo-1540189549336-e6e99c3679fe"
    }


# ==========================================
# 20. DATOS GLOBALES PARA HTML
# ==========================================

# Creamos una funcion para enviar datos a todas las paginas HTML
@app.context_processor
def datos_globales():

    # Enviamos el nombre de la tienda a las plantillas
    return {"nombre_tienda": "Sazón Express"}


# ==========================================
# 21. EJECUCION DEL PROGRAMA
# ==========================================

# Comprobamos que el archivo se ejecute directamente
if __name__ == "__main__":

    # Inicializamos la base de datos SQLite
    init_sqlite()

    # Iniciamos el servidor de Flask en modo de depuracion
    app.run(debug=True)
