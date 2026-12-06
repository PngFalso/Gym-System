CREATE DATABASE IF NOT EXISTS sistema_gym;

USE sistema_gym;

CREATE TABLE IF NOT EXISTS usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    cpf VARCHAR(14) NOT NULL UNIQUE,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    data_nascimento DATE NOT NULL,
    telefone VARCHAR(18) NOT NULL,
    genero VARCHAR(50),
    senha VARCHAR(255) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS alunos (
    id_usuario INT PRIMARY KEY,
    CONSTRAINT fk_alunos_usuario FOREIGN KEY (id_usuario)
        REFERENCES usuarios(id_usuario)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS professores (
    id_usuario INT PRIMARY KEY,
    CONSTRAINT fk_professores_usuario FOREIGN KEY (id_usuario)
        REFERENCES usuarios(id_usuario)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS funcionarios (
    id_usuario INT PRIMARY KEY,
    CONSTRAINT fk_funcionarios_usuario FOREIGN KEY (id_usuario)
        REFERENCES usuarios(id_usuario)
) ENGINE=InnoDB;

-- O nome e os campos desta tabela seguem os nomes utilizados pelo backend.
CREATE TABLE IF NOT EXISTS exercicios (
    id_exercicio INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(200) NOT NULL UNIQUE,
    maquina VARCHAR(200),
    descricao TEXT
) ENGINE=InnoDB;

-- Cada treino pertence a um aluno, conforme as rotas existentes em cadastro.py.
CREATE TABLE IF NOT EXISTS treinos (
    id_treino INT AUTO_INCREMENT PRIMARY KEY,
    id_aluno INT NOT NULL,
    nome VARCHAR(100) NOT NULL,
    descricao TEXT,
    objetivo VARCHAR(100),
    CONSTRAINT fk_treinos_aluno FOREIGN KEY (id_aluno)
        REFERENCES alunos(id_usuario)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS treino_exercicios (
    id_treino INT NOT NULL,
    id_exercicio INT NOT NULL,
    ordem INT NOT NULL DEFAULT 1,
    series INT NOT NULL,
    repeticoes INT NOT NULL,
    PRIMARY KEY (id_treino, id_exercicio),
    CONSTRAINT fk_treino_exercicios_treino FOREIGN KEY (id_treino)
        REFERENCES treinos(id_treino),
    CONSTRAINT fk_treino_exercicios_exercicio FOREIGN KEY (id_exercicio)
        REFERENCES exercicios(id_exercicio)
) ENGINE=InnoDB;

-- Uma linha representa a disponibilidade de um aluno para um treino em um horário.
-- Registra os treinos escolhidos pelos alunos nos dias liberados.
CREATE TABLE IF NOT EXISTS agenda_treinos (
    id_agendamento INT AUTO_INCREMENT PRIMARY KEY,
    id_aluno INT NOT NULL,
    id_treino INT NOT NULL,
    data_treino DATE NOT NULL,
    horario TIME NOT NULL,
    status_presenca ENUM('pendente', 'presente', 'ausente') NOT NULL DEFAULT 'pendente',
    criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_agenda_aluno FOREIGN KEY (id_aluno)
        REFERENCES alunos(id_usuario),
    CONSTRAINT fk_agenda_treino FOREIGN KEY (id_treino)
        REFERENCES treinos(id_treino),
    CONSTRAINT uk_agenda_aluno_data_horario UNIQUE (id_aluno, data_treino, horario),
    INDEX idx_agenda_data_horario (data_treino, horario),
    INDEX idx_agenda_aluno_data (id_aluno, data_treino)
) ENGINE=InnoDB;

-- Datas bloqueadas pelo professor. Datas sem registro ficam abertas para agendamento.
CREATE TABLE IF NOT EXISTS agenda_disponibilidade (
    data_agenda DATE PRIMARY KEY,
    disponivel BOOLEAN NOT NULL DEFAULT FALSE,
    id_professor INT NOT NULL,
    atualizado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_agenda_disponibilidade_professor
        FOREIGN KEY (id_professor) REFERENCES professores(id_usuario)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS agenda_disponibilidade (
    data_agenda DATE PRIMARY KEY,
    disponivel BOOLEAN NOT NULL DEFAULT FALSE,
    id_professor INT NOT NULL,
    atualizado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_agenda_disponibilidade_professor
        FOREIGN KEY (id_professor) REFERENCES professores(id_usuario)
) ENGINE=InnoDB;
