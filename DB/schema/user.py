# --- 1. EL TRADUCTOR (SCHEMA) ---
# ¿Por qué existe esto? MongoDB devuelve un campo '_id' de tipo ObjectId.
# FastAPI no sabe enviar 'ObjectId' al navegador, así que lo convertimos a string.
def user_schema(user) -> dict:
    return {
        "id": str(user["_id"]), # Transformamos el ID raro en texto
        "username": user["username"],
        "email": user["email"],
        "full_name": user.get("full_name", "") # .get evita errores si el campo no existe
    }
