# Gym-System

Sistema web para gerenciamento de uma academia, desenvolvido como projeto acadêmico. O sistema permite que alunos consultem e organizem seus treinos, enquanto professores gerenciam exercícios, treinos e a agenda da academia.

## Sumário

- [Sobre o projeto](#sobre-o-projeto)
- [Objetivos](#objetivos)
- [Funcionalidades](#funcionalidades)
- [Tecnologias utilizadas](#tecnologias-utilizadas)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Requisitos para execução](#requisitos-para-execução)
- [Configuração do banco de dados](#configuração-do-banco-de-dados)
- [Configuração do backend](#configuração-do-backend)
- [Execução do sistema](#execução-do-sistema)
- [Rotas da API](#rotas-da-api)
- [Padrão de projeto](#padrão-de-projeto)
- [Testes](#testes)
- [Observações](#observações)

## Sobre o projeto

O Gym-System foi desenvolvido para centralizar algumas das atividades de uma academia em um único sistema. A aplicação possui dois tipos de usuários: **aluno** e **professor**.

O aluno pode acessar sua conta, consultar exercícios e treinos, montar seus próprios treinos e realizar agendamentos nos dias disponíveis. O professor pode acessar sua área, cadastrar exercícios, consultar alunos, criar e editar treinos e bloquear datas em que a academia estará fechada.

## Objetivos

- Facilitar o gerenciamento de alunos, professores, exercícios e treinos.
- Permitir que o aluno consulte e organize seus treinos.
- Permitir que o professor acompanhe os alunos e gerencie os treinos.
- Organizar os agendamentos por data e horário.
- Impedir agendamentos em datas bloqueadas pelo professor.

## Funcionalidades

### Aluno

- Cadastro de conta e login.
- Consulta dos exercícios disponíveis.
- Consulta dos próprios treinos.
- Montagem de treino com exercícios, séries e repetições.
- Consulta da agenda.
- Agendamento de treino em uma data e horário disponíveis.

### Professor

- Cadastro de conta e login.
- Cadastro e consulta de exercícios.
- Consulta dos alunos cadastrados.
- Criação e edição de treinos para os alunos.
- Consulta da agenda de agendamentos.
- Bloqueio e desbloqueio de datas em que a academia estará fechada.

### Funcionamento da agenda

A academia é considerada aberta por padrão. Quando necessário, o professor bloqueia uma data para indicar que a academia estará fechada. O aluno pode agendar seus treinos somente em datas que não estejam bloqueadas. Essa regra também é verificada pelo backend.

## Tecnologias utilizadas

| Parte | Tecnologia |
|---|---|
| Frontend | HTML, CSS e JavaScript |
| Backend | Python e Flask |
| Banco de dados | MySQL |
| Conexão com o banco | MySQL Connector/Python |
| Configurações locais | python-dotenv |
| Testes | pytest |

## Estrutura do projeto

```text
Gym-System/
├── backend/
│   ├── app.py
│   ├── login.py
│   ├── cadastro.py
│   ├── agenda.py
│   ├── database.py
│   ├── requirements.txt
│   ├── requirements-test.txt
│   ├── .env.example
│   ├── models/
│   │   ├── usuario.py
│   │   ├── aluno.py
│   │   └── professor.py
│   ├── factories/
│   │   ├── usuario_creator.py
│   │   ├── aluno_creator.py
│   │   └── professor_creator.py
│   └── tests/
│       ├── conftest.py
│       ├── test_models_factory.py
│       ├── test_validacoes.py
│       ├── test_validacoes_api.py
│       └── test_e2e.py
├── database/
│   └── bd_sistemgym.sql
├── frontend/
│   ├── entrada.html
│   ├── cadas_usuario.html
│   ├── cadas_prof.html
│   ├── login_usuario.html
│   ├── login_prof.html
│   ├── tela-aluno.html
│   ├── tela_prof.html
│   └── cadas_treino.html
├── .gitignore
└── README.md
```

### Organização das pastas

- `frontend/`: páginas HTML, estilos e scripts da interface.
- `backend/`: aplicação Flask, rotas da API e conexão com o banco de dados.
- `backend/models/`: classes que representam os usuários do sistema.
- `backend/factories/`: classes responsáveis pela criação dos tipos de usuário.
- `backend/tests/`: testes unitários e teste de integração ponta a ponta (E2E).
- `database/`: script SQL para criação do banco e de suas tabelas.

## Requisitos para execução

Antes de iniciar, tenha instalado:

- Python 3.
- MySQL Server.
- MySQL Workbench (recomendado para executar o script SQL).
- Um navegador web.
- Visual Studio Code com a extensão Live Server (recomendado para abrir o frontend).

## Configuração do banco de dados

1. Inicie o MySQL Server.
2. Abra o MySQL Workbench e conecte-se ao servidor.
3. Abra o arquivo `database/bd_sistemgym.sql`.
4. Execute o script SQL.
5. Confirme que o banco `sistema_gym` e suas tabelas foram criados.

O script cria as tabelas utilizadas pelo sistema, incluindo usuários, alunos, professores, exercícios, treinos, exercícios dos treinos e agenda.

## Configuração do backend

1. Abra a pasta `backend` no terminal.
2. Crie um ambiente virtual (recomendado):

   ```bash
   python -m venv .venv
   ```

3. Ative o ambiente virtual.

   **Windows:**

   ```bash
   .venv\Scripts\activate
   ```

   **Linux/macOS:**

   ```bash
   source .venv/bin/activate
   ```

4. Instale as dependências:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Crie um arquivo chamado `.env` dentro da pasta `backend`, usando o arquivo `.env.example` como referência.
6. Preencha os dados de conexão com o MySQL:

   ```env
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=sua_senha
   ```

   Substitua `sua_senha` pela senha configurada no seu MySQL. Se o usuário não tiver senha, deixe o valor vazio depois do sinal de igual.

> **Importante:** o arquivo `.env` contém dados locais de acesso ao banco e não deve ser enviado ao GitHub. O `.gitignore` já está configurado para ignorá-lo.

## Execução do sistema

### 1. Iniciar o backend

Com o ambiente virtual ativado e o terminal dentro da pasta `backend`, execute:

```bash
python app.py
```

O servidor será iniciado em:

```text
http://127.0.0.1:5000
```

Para verificar se o backend está funcionando, acesse esse endereço no navegador. A resposta esperada é:

```json
{
  "mensagem": "Backend do Gym-System em funcionamento"
}
```

### 2. Iniciar o frontend

1. Abra a pasta `frontend` no Visual Studio Code.
2. Abra o arquivo `entrada.html`.
3. Inicie o Live Server pela extensão do VS Code.
4. A página inicial será aberta no navegador.

O backend precisa continuar em execução enquanto o frontend estiver sendo utilizado. As páginas atuais fazem as requisições para `http://127.0.0.1:5000`.

## Rotas da API

As principais rotas disponíveis no backend são:

| Método | Rota | Descrição |
|---|---|---|
| `POST` | `/login` | Realiza o login de aluno ou professor. |
| `POST` | `/cadastro/aluno` | Cadastra um aluno. |
| `POST` | `/cadastro/professor` | Cadastra um professor. |
| `POST` | `/cadastro/exercicio` | Cadastra um exercício. |
| `GET` | `/exercicios` | Lista os exercícios cadastrados. |
| `GET` | `/alunos` | Lista os alunos cadastrados. |
| `POST` | `/treinos` | Cria um treino para um aluno. |
| `GET` | `/treinos/<id_aluno>` | Consulta os treinos de um aluno. |
| `PUT` | `/treinos/<id_treino>` | Edita um treino. |
| `GET` | `/agenda/disponibilidade` | Consulta as datas bloqueadas em um período. |
| `POST` | `/agenda/professor/disponibilidade` | Bloqueia ou desbloqueia uma data. |
| `GET` | `/agenda/aluno/<id_aluno>` | Consulta os agendamentos de um aluno. |
| `POST` | `/agenda/aluno/<id_aluno>` | Agenda um treino para um aluno. |
| `GET` | `/agenda/professor` | Consulta os agendamentos da agenda do professor. |

## Padrão de projeto

O projeto utiliza o padrão de criação **Factory Method** para criar os diferentes tipos de usuário.

A classe abstrata `UsuarioCreator` declara o método `criar_usuario()`. As classes `AlunoCreator` e `ProfessorCreator` implementam esse método e criam, respectivamente, objetos `Aluno` e `Professor`.

As classes `Aluno` e `Professor` herdam da classe base `Usuario`, que reúne os dados comuns dos usuários.

Essa organização permite separar a lógica de criação de cada tipo de usuário e facilita a inclusão de novos tipos no futuro.

## Testes

Os testes estão localizados em `backend/tests/` e utilizam `pytest`.

Para instalar as dependências de teste, abra o terminal dentro da pasta `backend` e execute:

```bash
python -m pip install -r requirements-test.txt
```

### Executar todos os testes

```bash
python -m pytest -v
```

### Executar os testes unitários

```bash
python -m pytest -v tests/test_models_factory.py tests/test_validacoes.py tests/test_validacoes_api.py
```

### Executar o teste E2E

Antes de executar o E2E, deixe o MySQL ligado e confira as configurações do arquivo `.env`. Depois, execute:

```bash
python -m pytest -v tests/test_e2e.py
```

O teste E2E simula o fluxo principal pela API, incluindo cadastro de professor e aluno, login, cadastro de exercício, criação e edição de treino, bloqueio de data e agendamento.

> **Atenção:** o teste E2E cria e remove automaticamente um banco separado chamado `sistema_gym_test`. O usuário do MySQL configurado no `.env` precisa ter permissão para criar e apagar bancos. Não utilize esse banco para guardar dados importantes.

## Observações

- Este projeto foi desenvolvido para fins acadêmicos e execução local.
- O endereço da API configurado nas páginas frontend é `http://127.0.0.1:5000`.
- O arquivo `.env` deve ser criado localmente e não deve ser versionado.
- Para que o sistema funcione, o MySQL e o backend precisam estar ativos.
