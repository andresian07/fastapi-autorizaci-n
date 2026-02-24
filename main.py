from fastapi import FastAPI
from routers import auth, users, products, auth_jwt, db_users
from fastapi.staticfiles import StaticFiles

# 1. Creamos la "aplicación" (Es como instanciar una clase)
app = FastAPI()

# 4. Incluimos los routers para organizar mejor el código
#app.include_router(users.router)  # Incluimos el router de usuarios
#app.include_router(products.router)  # Incluimos el router de productos
#app.include_router(auth.router)
app.include_router(auth_jwt.router)
app.include_router(db_users.router)
# route to static elements
app.mount("/static", StaticFiles(directory="static"), name = "static")

# 2. Definimos una ruta (la puerta de entrada a tu servidor)
@app.get("/")
def home():
    return {
        "mensaje": "¡Mi primera API funciona!",
        "estado": "Entorno Virtual Activo",
        "fundamentos": "Dominados"
    }

# 3. Otra ruta para practicar lo que sabes de funciones
@app.get("/robot")
def status_robot():
    return {"nombre": "MarsAlpha", "bateria": 100}