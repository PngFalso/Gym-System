import pytest

from models.usuario import Usuario
from models.aluno import Aluno
from models.professor import Professor
from factories.usuario_creator import UsuarioCreator
from factories.aluno_creator import AlunoCreator
from factories.professor_creator import ProfessorCreator


DADOS = {
    "nome": "Pessoa Teste",
    "data_nascimento": "2000-01-01",
    "telefone": "44999999999",
    "genero": "Não informado",
    "email": "teste@example.com",
    "cpf": "12345678900",
    "senha": "senha-hash"
}


def test_usuario_guarda_e_retoma_dados():
    usuario = Usuario(**DADOS)
    assert usuario.obter_dados() == DADOS


def test_aluno_herda_usuario():
    aluno = Aluno(**DADOS)
    assert isinstance(aluno, Usuario)
    assert aluno.tipo == "aluno"
    assert aluno.obter_dados() == DADOS


def test_professor_herda_usuario():
    professor = Professor(**DADOS)
    assert isinstance(professor, Usuario)
    assert professor.tipo == "professor"
    assert professor.obter_dados() == DADOS


def test_usuario_creator_e_abstrato():
    with pytest.raises(TypeError):
        UsuarioCreator()


def test_aluno_creator_cria_aluno():
    aluno = AlunoCreator().criar_usuario(DADOS)
    assert type(aluno) is Aluno
    assert aluno.tipo == "aluno"


def test_professor_creator_cria_professor():
    professor = ProfessorCreator().criar_usuario(DADOS)
    assert type(professor) is Professor
    assert professor.tipo == "professor"


def test_factory_usa_genero_opcional():
    dados = {chave: valor for chave, valor in DADOS.items() if chave != "genero"}
    assert AlunoCreator().criar_usuario(dados).genero is None
    assert ProfessorCreator().criar_usuario(dados).genero is None
