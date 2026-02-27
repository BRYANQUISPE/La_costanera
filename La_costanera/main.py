from fastapi import FastAPI, status, Depends, HTTPException
from routes import cliente
from config.conexionDB import get_conexion, app
app.include_router(cliente.router, prefix="/cliente")

from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)