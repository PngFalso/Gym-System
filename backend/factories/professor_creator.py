from factories.usuario_creator import UsuarioCreator
from models.professor import Professor


class ProfessorCreator(UsuarioCreator):

    def criar_usuario(self, dados):
        return Professor(
            nome=dados["nome"],
            data_nascimento=dados["data_nascimento"],
            telefone=dados["telefone"],
            genero=dados.get("genero"),
            email=dados["email"],
            cpf=dados["cpf"],
            senha=dados["senha"]
        )
