from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import jwt, JWTError
from passlib.context import CryptContext
from datetime import datetime, timedelta
from DB.models.user import User, UserDb
from DB.schema.user import user_schema
from DB.client import db_client 

# --- 1. CONFIGURACIÓN ---
ALGORITHM = "HS256" # Algoritmo de firma
ACCESS_TOKEN_EXPIRE_MINUTES = 30 # Tiempo de validez del token
SECRET = "0p89mNb2a3s4d5f6g7h8j9k0l1q2w3e4r5t6y7u8i9o0p" # Tu llave secreta maestra

router = APIRouter(prefix="/auth_jwt", tags=["auth_jwt"])
# Esta línea le dice a FastAPI dónde está la ruta de login para pedir el token
oauth2 = OAuth2PasswordBearer(tokenUrl="auth_jwt/login")
# El mismo encriptador que usamos en db_users
crypt = CryptContext(schemes=["bcrypt"], deprecated="auto")

# --- 2. FUNCIONES DE APOYO ---

def search_user_db(username: str):
    # Buscamos el usuario tal cual está en Mongo
    user_raw = db_client.users.find_one({"username": username})
    
    if user_raw:
        # 1. Creamos un diccionario con los datos
        user_dict = dict(user_raw)
        
        # 2. IMPORTANTE: Convertimos el '_id' de Mongo a un 'id' que entienda Pydantic
        user_dict["id"] = str(user_raw["_id"])
        
        # 3. Retornamos el modelo completo (incluyendo la contraseña)
        return UserDb(**user_dict)
    
    return None
async def current_user(token: str = Depends(oauth2)):
    # Esta función se ejecuta cada vez que alguien quiere entrar a una ruta protegida
    exception_auth = HTTPException(status_code=401, detail="Token inválido")
    try:
        # Abrimos el token usando nuestra llave SECRET
        payload = jwt.decode(token, SECRET, algorithms=[ALGORITHM])
        username: str = payload.get("sub") # Extraemos el nombre del usuario
        if username is None:
            raise exception_auth
    except JWTError:
        raise exception_auth
    
    # Verificamos que el usuario del token siga existiendo en la base de datos
    user = search_user_db(username)
    if not user:
        raise exception_auth
    return user

# --- 3. RUTAS ---

@router.post("/login")
async def login(form: OAuth2PasswordRequestForm = Depends()):
    # 1. Buscamos al usuario que intenta loguearse
    user = search_user_db(form.username)
    
    # 2. VERIFICACIÓN CRÍTICA:
    # crypt.verify compara la clave que el usuario escribió (form.password) 
    # con el hash que guardó db_users.py (user.password)
    if not user or not crypt.verify(form.password, user.password):
        raise HTTPException(status_code=400, detail="Credenciales incorrectas")
    
    # 3. Si todo es correcto, calculamos el tiempo de expiración
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # 4. Creamos el "pago" (payload) con el nombre de usuario
    token_data = {"sub": user.username, "exp": expire}
    
    # 5. Firmamos el token
    token = jwt.encode(token_data, SECRET, algorithm=ALGORITHM)
    
    return {"access_token": token, "token_type": "bearer"}

@router.get("/jwt/me", response_model=User) 
async def me(user: User = Depends(current_user)):
    # Si current_user no lanza error, esta ruta devuelve los datos del usuario logueado
    # response_model=User filtra la contraseña para que no se vea en el resultado
    return user