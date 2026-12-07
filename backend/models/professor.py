from models.usuario import Usuario


class Professor(Usuario):
    tipo = "professor"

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
