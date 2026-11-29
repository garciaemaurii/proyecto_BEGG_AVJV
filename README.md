Sazón Express 🍔

Descripción del proyecto
Sazón Express es una página web de una tienda de comida, creada para mostrar un menú de productos y facilitar su administración.
En la página principal se pueden visualizar los productos destacados y en el menú se pueden consultar y buscar diferentes comidas.
También cuenta con un apartado de administración donde se pueden agregar, editar y eliminar productos.

Objetivo
Desarrollar una página web que permita mostrar los productos de una tienda de comida y administrar su información mediante una aplicación web.

Tecnologías utilizadas
* Python: lenguaje utilizado para programar las funciones del sistema.
* Flask: herramienta utilizada para crear la aplicación web.
* HTML: utilizado para crear la estructura de las páginas.
* CSS: utilizado para dar diseño y estilo a la página.
* JavaScript: utilizado para agregar algunas funciones interactivas.
* SQLite: base de datos utilizada para guardar los usuarios.
* MongoDB: base de datos utilizada para almacenar los productos.

Funciones del sistema
1. Mostrar la página principal.
2. Visualizar el menú de comidas.
3. Buscar productos por su nombre.
4. Iniciar sesión como administrador.
5. Agregar nuevos productos.
6. Editar los productos existentes.
7. Eliminar productos.
8. Consultar la información de los productos.
9. Mostrar la página de contacto.
10. Cerrar sesión.

Organización del proyecto
* app.py: contiene las rutas, conexiones a las bases de datos y funciones principales.
* templates/: contiene las páginas HTML del proyecto.
* index.html: página principal.
* menu.html: muestra el menú y el buscador de comidas.
* admin.html: panel para administrar los productos.
* editar.html: formulario para modificar productos.
* login.html: página para iniciar sesión.
* contacto.html: formulario de contacto.
* base.html: estructura principal compartida por las páginas.
* static/css/estilos.css: contiene los estilos de la página.
* static/img/: carpeta para las imágenes.
* static/video/: carpeta para los videos.
* database.db: base de datos SQLite.

Instalación y ejecución
1. Instalar las librerías
Abrir la terminal de Visual Studio Code y ejecutar:
pip install -r requirements.txt
2. Iniciar MongoDB
Es necesario tener MongoDB instalado y el servicio iniciado para que la aplicación pueda consultar y guardar productos.
3. Ejecutar el proyecto
En la terminal escribir:
python app.py
4. Abrir la página
Entrar desde el navegador a:
http://127.0.0.1:5000
Acceso al administrador
°Usuario: admin
°Contraseña: sazon123
Bases de datos
SQLite: almacena la información de los usuarios y las cuentas de acceso.
MongoDB: almacena los productos de la tienda, incluyendo su nombre, categoría, descripción, precio e imagen.

Conclusión
Con este proyecto se desarrolló una tienda de comida en línea que permite consultar y administrar productos. También se pusieron en práctica conocimientos de programación con Python, Flask, HTML, CSS y el uso de bases de datos como SQLite y MongoDB.
