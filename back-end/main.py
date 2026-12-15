import os
from pathlib import Path

from dotenv import load_dotenv

# Carrega o back-end/.env antes de importar qualquer módulo que leia variáveis de ambiente.
load_dotenv(Path(__file__).parent / ".env")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.alerts.routers import alerta, gatilho, historico_alerta, prazo
from app.auth.routers import auth, logout
from app.automation.routers import importacao
from app.calendar.routers import semester, suspension
from app.curriculum.routers import course
from app.eligibility.routers import aptidao
from app.milestones.routers import (
    academic_transcript,
    dissertation,
    dissertation_defense,
    dissertation_proposal,
    extension,
    language_proficiency,
    paper_submission,
    teaching_internship,
)
from app.people.routers import professor, student

app = FastAPI(title="API PPGI")

# Libera o acesso para o Vue.js (Front-End)
origins = [
    url
    for url in [
        os.getenv("FRONTEND_URL"),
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


@app.get("/")
def home():
    return {"status": "API PPGI rodando com sucesso!"}


# Inclui os roteadores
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
