from fastapi import APIRouter, HTTPException, status
from typing import List
from DB.models.user import User, UserDb
from DB.client import db_client 
from DB.schema.user import user_schema 
from bson import ObjectId 
from passlib.context import CryptContext # Importamos la herramienta de encriptación

router = APIRouter(
    prefix="/userdb", 
    tags=["usersdb"],
    responses={404: {"message": "No encontrado"}}
)

# Definimos el algoritmo de encriptación (BCRYPT es el estándar)
crypt = CryptContext(schemes=["bcrypt"], deprecated="auto")

# --- OPERACIONES CRUD ---

@router.get("/", response_model=List[User]) # response_model=User asegura que no se envíen contraseñas
async def get_my_users():
    # Buscamos todos los documentos en la colección 'users'
    users_cursor = db_client.users.find()
    # Traducimos cada documento de Mongo a un formato legible por Python
    return [user_schema(user) for user in users_cursor]

@router.get("/user/{username}") # Cambiamos el prefijo para evitar choques con el de email
async def get_my_user_by_username(username: str):
    # Buscamos por el campo string 'username'
    user = db_client.users.find_one({"username": username})
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return user_schema(user)

@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_my_user(user: UserDb): # Recibimos UserDb porque trae la contraseña
    # 1. Verificamos si ya existe el nombre o el email (Seguridad de duplicados)
    if db_client.users.find_one({"$or": [{"username": user.username}, {"email": user.email}]}):
        raise HTTPException(status_code=400, detail="El usuario o email ya existe")

    # 2. Preparamos el diccionario para MongoDB
    user_dict = dict(user)
    
    # 3. ENCRIPTAMOS: Cambiamos la clave real por el HASH (el código secreto)
    user_dict["password"] = crypt.hash(user.password)
    
    # 4. Quitamos el ID manual para que Atlas genere el suyo propio (_id)
    if "id" in user_dict:
        del user_dict["id"]
    
    # 5. Insertamos y recuperamos el nuevo ID creado
    id = db_client.users.insert_one(user_dict).inserted_id
    
    # 6. Buscamos el usuario recién creado y lo devolvemos limpio (sin pass)
    new_user_raw = db_client.users.find_one({"_id": id})
    return {"message": "Usuario creado", "user": user_schema(new_user_raw)}

@router.put("/{id}")
async def update_my_user(id: str, updated_user: User): # Aquí usamos User (sin pass) para actualizar datos básicos
    # Convertimos los datos nuevos a diccionario
    user_dict = dict(updated_user)
    if "id" in user_dict:
        del user_dict["id"] # El ID nunca se debe cambiar
    
    try:
        # Buscamos por ID de Mongo y reemplazamos todo el contenido
        result = db_client.users.find_one_and_replace(
            {"_id": ObjectId(id)}, 
            user_dict
        )
        if not result:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        return {"message": "Usuario actualizado correctamente"}
    except:
        raise HTTPException(status_code=400, detail="Formato de ID inválido")

@router.delete("/{id}")
async def delete_user(id: str):
    try:
        # Buscamos por ID y borramos el documento de un golpe
        found = db_client.users.find_one_and_delete({"_id": ObjectId(id)})
        if not found:
            raise HTTPException(status_code=404, detail="No se pudo eliminar: No existe")
        return {"message": "Usuario eliminado exitosamente"}
    except:
        raise HTTPException(status_code=400, detail="Error en el proceso de borrado")