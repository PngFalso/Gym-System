from models.usuario import Usuario


class Aluno(Usuario):
    tipo = "aluno"

    def __init__(self, nome, data_nascimento, telefone, genero, email, cpf, senha):
        super().__init__(
            nome,
            data_nascimento,
            telefone,
            genero,
            email,
            cpf,
            senha
        )
