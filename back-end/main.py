from pathlib import Path
from dotenv import load_dotenv
import os
# Carrega o back-end/.env antes de importar qualquer módulo que leia variáveis de ambiente.
load_dotenv(Path(__file__).parent / ".env")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.auth.routers import auth
from app.calendar.routers import semester
from app.calendar.routers import suspension
from app.auth.routers import logout
from app.people.routers import student, professor
from app.curriculum.routers import course
from app.eligibility import aptidao
from app.alerts import prazo
from app.alerts import gatilho
from app.milestones.routers import prorrogacoes, defesa, qualificacao, dissertacao 

app = FastAPI(title="API PPGI")

# Libera o acesso para o Vue.js (Front-End)
origins = [
    url for url in [
        os.getenv("FRONTEND_URL_LOCAL"),
        os.getenv("FRONTEND_URL_LOCAL_2"),
    ]
    if url  # Remove automaticamente qualquer None ou string vazia ""
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# diz ao FastAPI que a função abaixo é responsável por tratar as
# requisições que vão para: o path / usando uma operação get
@app.get("/")
def home():
    return {"status": "API PPGI rodando com sucesso!"}

# Inclui o roteador de rotas
app.include_router(auth.router)
app.include_router(logout.router)
app.include_router(semester.router)
app.include_router(suspension.router)
app.include_router(prazo.router)
app.include_router(gatilho.router)
app.include_router(student.router)
app.include_router(professor.router)
app.include_router(course.router)
app.include_router(aptidao.router)
app.include_router(proficiencia.router)
app.include_router(prorrogacoes.router)
app.include_router(estagio.router)
app.include_router(artigo.router)
app.include_router(defesa.router)
app.include_router(qualificacao.router)
app.include_router(dissertacao.router)
app.include_router(historicodisciplina.router)
app.include_router(alerta.router)
app.include_router(historico_alerta.router)
app.include_router(importacao.router)




