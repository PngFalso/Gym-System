class Usuario:
    def __init__(self, nome, data_nascimento, telefone, genero, email, cpf, senha):
        self.nome = nome
        self.data_nascimento = data_nascimento
        self.telefone = telefone
        self.genero = genero
        self.email = email
        self.cpf = cpf
        self.senha = senha

    def obter_dados(self):
        return {
            "nome": self.nome,
            "data_nascimento": self.data_nascimento,
            "telefone": self.telefone,
            "genero": self.genero,
            "email": self.email,
            "cpf": self.cpf,
            "senha": self.senha
        }

