from app import app


def setup_function():
    app.config["TESTING"] = True


def test_rota_inicial():
    resposta = app.test_client().get("/")
    assert resposta.status_code == 200
    assert resposta.get_json()["mensagem"] == "Backend do Gym-System em funcionamento"


def test_login_sem_dados():
    resposta = app.test_client().post("/login", json={})
    assert resposta.status_code == 400


def test_login_com_tipo_invalido():
    resposta = app.test_client().post(
        "/login",
        json={"email": "teste@example.com", "senha": "123", "tipo": "outro"}
    )
    assert resposta.status_code == 400


def test_cadastro_aluno_com_campos_vazios():
    resposta = app.test_client().post("/cadastro/aluno", data={})
    assert resposta.status_code == 400


def test_cadastro_professor_com_campos_vazios():
    resposta = app.test_client().post("/cadastro/professor", data={})
    assert resposta.status_code == 400


def test_cadastro_exercicio_com_campos_vazios():
    resposta = app.test_client().post("/cadastro/exercicio", data={})
    assert resposta.status_code == 400


def test_cadastro_treino_sem_json():
    resposta = app.test_client().post("/treinos", json={})
    assert resposta.status_code == 400


def test_edicao_treino_sem_json():
    resposta = app.test_client().put("/treinos/1", json={})
    assert resposta.status_code == 400


def test_disponibilidade_com_periodo_invalido():
    resposta = app.test_client().get(
        "/agenda/disponibilidade?inicio=20-05-2030&fim=21-05-2030"
    )
    assert resposta.status_code == 400


def test_bloqueio_agenda_sem_dados():
    resposta = app.test_client().post("/agenda/professor/disponibilidade", json={})
    assert resposta.status_code == 400


def test_agendamento_com_data_e_hora_invalidas():
    resposta = app.test_client().post(
        "/agenda/aluno/1",
        json={
            "id_treino": 1,
            "data_treino": "data-errada",
            "horario": "hora-errada"
        }
    )
    assert resposta.status_code == 400


def test_cadastro_aluno_com_cpf_invalido():
    resposta = app.test_client().post(
        "/cadastro/aluno",
        data={
            "nome": "Teste",
            "data_nascimento": "2000-01-01",
            "telefone": "44999999999",
            "genero": "Não informado",
            "email": "teste@example.com",
            "cpf": "123",
            "senha": "123456"
        }
    )
    assert resposta.status_code == 400
    assert resposta.get_json()["mensagem"] == "CPF inválido."
