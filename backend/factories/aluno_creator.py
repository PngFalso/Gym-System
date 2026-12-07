from factories.usuario_creator import UsuarioCreator
from models.aluno import Aluno


class AlunoCreator(UsuarioCreator):

    def criar_usuario(self, dados):
        return Aluno(
            nome=dados["nome"],
            data_nascimento=dados["data_nascimento"],
            telefone=dados["telefone"],
            genero=dados.get("genero"),
            email=dados["email"],
            cpf=dados["cpf"],
            senha=dados["senha"]
        )
