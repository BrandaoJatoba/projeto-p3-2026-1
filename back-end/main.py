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
from app.alerts.routers import prazo, alerta, historico_alerta
from app.alerts.routers import gatilho
from app.milestones.routers import (
                                    extension, 
                                    dissertation_defense, 
                                    dissertation_proposal, 
                                    dissertation, 
                                    language_proficiency, 
                                    academic_transcript,
                                    paper_submission,
                                    teaching_internship,
                                    )
from app.automation import importacao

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
app.include_router(language_proficiency.router)
app.include_router(extension.router)
app.include_router(dissertation_defense.router)
app.include_router(dissertation_proposal.router)
app.include_router(dissertation.router)
app.include_router(academic_transcript.router)
app.include_router(paper_submission.router)
app.include_router(teaching_internship.router)
app.include_router(alerta.router)
app.include_router(historico_alerta.router)
app.include_router(importacao.router)




