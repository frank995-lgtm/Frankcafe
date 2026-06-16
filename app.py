from flask import Flask, request, render_template, redirect, url_for

app = Flask(__name__)

# Base de datos local de productos
PRODUCTOS_CAFETERIA = [
    {
        "nombre": "Espresso Intenso",
        "categoria": "Café Caliente",
        "descripcion": "Extracción pura de granos seleccionados con un toque sutil de avellana.",
        "precio": 2.50,
        "disponible": True,
        "imagen": "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?q=80&w=400"
    },
    {
        "nombre": "Iced Caramel Macchiato",
        "categoria": "Café Frío",
        "descripcion": "Espresso con leche fría, hielo y un delicioso espiral de jarabe de caramelo.",
        "precio": 4.20,
        "disponible": True,
        "imagen": "https://images.unsplash.com/photo-1461023058943-07fcbe16d735?q=80&w=400"
    },
    {
        "nombre": "Cappuccino Vainilla",
        "categoria": "Café Caliente",
        "descripcion": "Cremosa espuma de leche con nuestro espresso de la casa y esencia de vainilla.",
        "precio": 3.80,
        "disponible": True,
        "imagen": "https://images.unsplash.com/photo-1534778101976-62847782c213?q=80&w=400"
    },
    {
        "nombre": "Iced Matcha Latte",
        "categoria": "Café Frío",
        "descripcion": "Té matcha japonés premium batido con leche fría de tu elección y un toque de miel.",
        "precio": 4.50,
        "disponible": True,
        "imagen": "https://images.unsplash.com/photo-1536256263959-770b48d82b0a?q=80&w=400"
    },
    {
        "nombre": "Cold Brew Tonic",
        "categoria": "Café Frío",
        "descripcion": "Café extraído en frío por 18 horas, mezclado con agua tónica premium y una rodaja de limón.",
        "precio": 4.50,
        "disponible": True,
        "imagen": "https://images.unsplash.com/photo-1517701604599-bb29b565090c?q=80&w=400"
    },
    {
        "nombre": "Cheesecake de Frutos Rojos",
        "categoria": "Postres",
        "descripcion": "Base crujiente de galleta con crema de queso horneada, cubierta de coulis artesanal de fresas y moras.",
        "precio": 4.80,
        "disponible": True,
        "imagen": "https://images.unsplash.com/photo-1533134242443-d4fd215305ad?q=80&w=400"
    }
]

@app.route("/", methods=["GET", "POST"])
def inicio():
    mensaje = ""
    if request.method == "POST":
        codigo = request.form.get("codigo", "")
        nombres = request.form.get("nombres", "")
        apellidos = request.form.get("apellidos", "")
        
        if codigo and nombres:
            with open("personas.txt", "a", encoding="utf-8") as archivo:
                archivo.write(f"{codigo},{nombres},{apellidos}\n")
            mensaje = "Registro almacenado correctamente."
            
    return render_template("index.html", productos=PRODUCTOS_CAFETERIA, mensaje=mensaje)

@app.route("/cambiar_disponibilidad/<nombre>", methods=["GET"])
def cambiar_disponibilidad(nombre):
    # Buscamos el producto por su nombre en la lista global
    for prod in PRODUCTOS_CAFETERIA:
        if prod["nombre"] == nombre:
            # Invertimos el valor booleano (si era True pasa a False, y viceversa)
            prod["disponible"] = not prod["disponible"]
            break
            
    # Redirigimos de vuelta al panel de administración manteniendo el acceso concedido
    return redirect(url_for("admin", acceso="concedido"))


# NUEVA RUTA: Procesar el inicio de sesión del Administrador
@app.route("/login_admin", methods=["POST"])
def login_admin():
    correo = request.form.get("correo")
    password = request.form.get("password")
    
    # Validamos las credenciales exactas que me pediste
    if correo == "admin" and password == "12345678":
        # Credenciales correctas -> Redirige al panel con un pase seguro
        return redirect(url_for("admin", acceso="concedido"))
    else:
        # Credenciales incorrectas -> Regresa a la tienda con un aviso de error
        return "<h3>Error: Usuario o contraseña de administrador incorrectos. <a href='/'>Volver a intentar</a></h3>"


# RUTA MODIFICADA: Panel de Administración protegido
@app.route("/admin", methods=["GET", "POST"])
def admin():
    # Verificamos si viene con el pase "concedido" desde el login
    acceso = request.args.get("acceso")
    
    if request.method == "GET" and acceso != "concedido":
        return "<h3>Acceso Denegado: No tienes permisos para ver este panel. Inicia sesión como administrador.</h3>", 403

    if request.method == "POST":
        # Capturar datos del formulario de nuevo producto
        nombre = request.form.get("nombre")
        categoria = request.form.get("categoria")
        descripcion = request.form.get("description") # Ajustado a tu HTML
        precio = float(request.form.get("precio", 0))
        imagen = request.form.get("imagen")
        
        if nombre and categoria and precio:
            nuevo_producto = {
                "nombre": nombre,
                "categoria": categoria,
                "descripcion": descripcion if descripcion else "Sin descripción.",
                "precio": precio,
                "disponible": True,
                "imagen": imagen if imagen else "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?q=80&w=400"
            }
            PRODUCTOS_CAFETERIA.append(nuevo_producto)
            
            # Al recargar, mantenemos el pase concedido para que no lo bote de la sesión
            return redirect(url_for("admin", acceso="concedido"))

    total_productos = len(PRODUCTOS_CAFETERIA)
    disponibles = sum(1 for p in PRODUCTOS_CAFETERIA if p["disponible"])
    no_disponibles = total_productos - disponibles
    valor_inventario = sum(p["precio"] for p in PRODUCTOS_CAFETERIA)

    return render_template("admin.html", productos=PRODUCTOS_CAFETERIA,
                           total_productos=total_productos,
                           disponibles=disponibles,
                           no_disponibles=no_disponibles,
                           valor_inventario=valor_inventario)
@app.route("/eliminar_producto/<nombre>", methods=["GET"])
def eliminar_producto(nombre):
    global PRODUCTOS_CAFETERIA
    
    # Filtramos la lista para mantener todos los productos EXCEPTO el que queremos eliminar
    PRODUCTOS_CAFETERIA = [prod for prod in PRODUCTOS_CAFETERIA if prod["nombre"] != nombre]
            
    # Redirigimos de vuelta al panel de administración manteniendo el acceso concedido
    return redirect(url_for("admin", acceso="concedido"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)