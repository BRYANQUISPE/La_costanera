# Ejemplo de procesos asincronicos
from typing import Optional

from fastapi import FastAPI, APIRouter, status, Depends, HTTPException
from pydantic import BaseModel
from datetime import date
from psycopg import errors as pg_errors
from config.conexionDB import get_conexion, app

router=APIRouter()

# BaseModel clase fundamental para definir modelos
class Cliente(BaseModel):
    nombres:str
    apellidos:str
    ci:int
    telefono:int
    email:str
  

class ClienteOut(Cliente):
    cliente_id:int

@router.get("/")
async def listar_o_buscar(cliente_id: Optional[int] = None, conn = Depends(get_conexion)):
    try:
        async with conn.cursor() as cursor:
            if cliente_id:
                await cursor.execute("SELECT * FROM cliente WHERE cliente_id = %s", (cliente_id,))
                res = await cursor.fetchone()
                return res if res else HTTPException(status_code=404, detail="No encontrado")
            else:
                await cursor.execute("SELECT * FROM cliente")
                return await cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error: {e}")


from fastapi import HTTPException, status, Depends
from psycopg import errors as pg_errors


@router.post("/", response_model=ClienteOut, status_code=status.HTTP_201_CREATED)
async def crear_cliente(data: Cliente, conn = Depends(get_conexion)):
    sql = """
        INSERT INTO cliente (nombres, apellidos, ci, telefono, email)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING cliente_id, nombres, apellidos, ci, telefono, email
    """
    params = (data.nombres, data.apellidos, data.ci, data.telefono, data.email)
    try:
        async with conn.cursor() as cur:
            await cur.execute(sql, params)
            row = await cur.fetchone()
            await conn.commit()
            return row  
    except pg_errors.UniqueViolation:
        await conn.rollback()
        raise HTTPException(status_code=409, detail="Conflicto: violación de unicidad.")
    except Exception as e:
        print(f"Error imprevisto al crear: {e}")
        await conn.rollback()
        raise HTTPException(status_code=400, detail="La creación no se efectuó; consulte con su Administrador.")
