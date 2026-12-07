import os
from pathlib import Path

import mysql.connector
import pytest
from werkzeug.security import check_password_hash

import cadastro
import login
import agenda
from app import app


BACKEND = Path(__file__).resolve().parents[1]
SQL_FILE = BACKEND.parent / "database" / "bd_sistemgym.sql"
BANCO_TESTE = "sistema_gym_test"


def _config_mysql():
    host = os.getenv("DB_HOST")
    usuario = os.getenv("DB_USER")
    senha = os.getenv("DB_PASSWORD")
    if not host or not usuario or senha is None:
        pytest.fail("Configure DB_HOST, DB_USER e DB_PASSWORD no backend/.env.")
    return {"host": host, "user": usuario, "password": senha}


def _conectar_banco_teste():
    return mysql.connector.connect(**_config_mysql(), database=BANCO_TESTE)


@pytest.fixture(scope="module")
def banco_de_teste():
    config = _config_mysql()
    conexao_admin = mysql.connector.connect(**config)
    cursor_admin = conexao_admin.cursor()
    cursor_admin.execute(f"DROP DATABASE IF EXISTS {BANCO_TESTE}")
    cursor_admin.execute(f"CREATE DATABASE {BANCO_TESTE}")
    conexao_admin.commit()
    cursor_admin.close()
    conexao_admin.close()

    sql = SQL_FILE.read_text(encoding="utf-8").replace(
        "sistema_gym", BANCO_TESTE
    )
    conexao = mysql.connector.connect(**config, database=BANCO_TESTE)
    cursor = conexao.cursor()
    for comando in sql.split(";"):
        comando = comando.strip()
        if comando:
            cursor.execute(comando)
    conexao.commit()
    cursor.close()
    conexao.close()

    yield

    conexao_admin = mysql.connector.connect(**config)
    cursor_admin = conexao_admin.cursor()
    cursor_admin.execute(f"DROP DATABASE IF EXISTS {BANCO_TESTE}")
    conexao_admin.commit()
    cursor_admin.close()
    conexao_admin.close()


@pytest.fixture
def cliente(monkeypatch, banco_de_teste):
    monkeypatch.setattr(cadastro, "conectar_banco", _conectar_banco_teste)
    monkeypatch.setattr(login, "conectar_banco", _conectar_banco_teste)
    monkeypatch.setattr(agenda, "conectar_banco", _conectar_banco_teste)
    app.config["TESTING"] = True
    return app.test_client()


def _id_usuario(email):
    conexao = _conectar_banco_teste()
    cursor = conexao.cursor()
    cursor.execute("SELECT id_usuario FROM usuarios WHERE email = %s", (email,))
    resultado = cursor.fetchone()
    cursor.close()
    conexao.close()
    return resultado[0]


def test_fluxo_completo_aluno_professor_treino_e_agenda(cliente):
    professor_email = "professor.e2e@example.com"
    aluno_email = "aluno.e2e@example.com"
    senha = "SenhaTeste123"

    dados_professor = {
        "nome": "Professor E2E",
        "data_nascimento": "1990-01-01",
        "telefone": "44999990001",
        "genero": "Não informado",
        "email": professor_email,
        "cpf": "11111111111",
        "senha": senha
    }
    resposta = cliente.post("/cadastro/professor", data=dados_professor)
    assert resposta.status_code == 201

    resposta = cliente.post("/cadastro/professor", data=dados_professor)
    assert resposta.status_code == 409

    dados_aluno = {
        "nome": "Aluno E2E",
        "data_nascimento": "2000-01-01",
        "telefone": "44999990002",
        "genero": "Não informado",
        "email": aluno_email,
        "cpf": "22222222222",
        "senha": senha
    }
    resposta = cliente.post("/cadastro/aluno", data=dados_aluno)
    assert resposta.status_code == 201

    professor_id = _id_usuario(professor_email)
    aluno_id = _id_usuario(aluno_email)

    conexao = _conectar_banco_teste()
    cursor = conexao.cursor()
    cursor.execute("SELECT senha FROM usuarios WHERE email = %s", (aluno_email,))
    senha_salva = cursor.fetchone()[0]
    cursor.close()
    conexao.close()
    assert check_password_hash(senha_salva, senha)

    resposta = cliente.post(
        "/login",
        json={"email": professor_email, "senha": senha, "tipo": "professor"}
    )
    assert resposta.status_code == 200
    assert resposta.get_json()["tipo"] == "professor"

    resposta = cliente.post(
        "/login",
        json={"email": aluno_email, "senha": senha, "tipo": "aluno"}
    )
    assert resposta.status_code == 200
    assert resposta.get_json()["tipo"] == "aluno"

    resposta = cliente.post(
        "/login",
        json={"email": aluno_email, "senha": senha, "tipo": "professor"}
    )
    assert resposta.status_code == 401

    resposta = cliente.get("/alunos")
    assert resposta.status_code == 200
    assert any(aluno["id_usuario"] == aluno_id for aluno in resposta.get_json())

    resposta = cliente.post(
        "/cadastro/exercicio",
        data={
            "nome": "Exercicio E2E",
            "maquina": "Máquina de teste",
            "descricao": "Exercício criado pelo teste E2E"
        }
    )
    assert resposta.status_code == 201

    resposta = cliente.get("/exercicios")
    assert resposta.status_code == 200
    exercicio = next(
        item for item in resposta.get_json()
        if item["nome"] == "Exercicio E2E"
    )

    resposta = cliente.post(
        "/treinos",
        json={
            "id_aluno": aluno_id,
            "nome": "Treino E2E",
            "descricao": "Treino criado pelo teste",
            "exercicios": [{
                "id_exercicio": exercicio["id_exercicio"],
                "series": 3,
                "repeticoes": 10
            }]
        }
    )
    assert resposta.status_code == 201
    treino_id = resposta.get_json()["id_treino"]

    resposta = cliente.get(f"/treinos/{aluno_id}")
    assert resposta.status_code == 200
    assert any(treino["id_treino"] == treino_id for treino in resposta.get_json())

    resposta = cliente.put(
        f"/treinos/{treino_id}",
        json={
            "nome": "Treino E2E editado",
            "descricao": "Descrição atualizada",
            "exercicios": [{
                "id_exercicio": exercicio["id_exercicio"],
                "series": 4,
                "repeticoes": 12
            }]
        }
    )
    assert resposta.status_code == 200

    data_treino = "2035-05-20"
    resposta = cliente.post(
        "/agenda/professor/disponibilidade",
        json={
            "professor_id": professor_id,
            "data": data_treino,
            "bloqueado": True
        }
    )
    assert resposta.status_code == 200

    resposta = cliente.post(
        f"/agenda/aluno/{aluno_id}",
        json={
            "id_treino": treino_id,
            "data_treino": data_treino,
            "horario": "10:00"
        }
    )
    assert resposta.status_code == 403

    resposta = cliente.post(
        "/agenda/professor/disponibilidade",
        json={
            "professor_id": professor_id,
            "data": data_treino,
            "bloqueado": False
        }
    )
    assert resposta.status_code == 200

    resposta = cliente.post(
        f"/agenda/aluno/{aluno_id}",
        json={
            "id_treino": treino_id,
            "data_treino": data_treino,
            "horario": "10:00"
        }
    )
    assert resposta.status_code == 201

    resposta = cliente.get(
        f"/agenda/professor?professor_id={professor_id}&data={data_treino}"
    )
    assert resposta.status_code == 200
    assert any(
        item["id_treino"] == treino_id
        for item in resposta.get_json()
    )

    resposta = cliente.post(
        f"/agenda/aluno/{aluno_id}",
        json={
            "id_treino": treino_id,
            "data_treino": data_treino,
            "horario": "10:00"
        }
    )
    assert resposta.status_code == 409

    resposta = cliente.get(f"/agenda/aluno/{aluno_id}")
    assert resposta.status_code == 200
    assert any(
        item["id_treino"] == treino_id
        for item in resposta.get_json()
    )
