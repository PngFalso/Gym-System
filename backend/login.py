from flask import Blueprint, request, jsonify
from werkzeug.security import check_password_hash
import mysql.connector
from database import conectar_banco

login_bp = Blueprint("login", __name__)

@login_bp.route("/login", methods=["POST"])
def realizar_login():
    dados = request.get_json(silent=True)

    if not dados:
        return jsonify({"erro": "Dados não informados."}), 400

    email = dados.get("email", "").strip().lower()
    senha = dados.get("senha", "")
    tipo = dados.get("tipo", "")

    tabelas = {
        "aluno": "alunos",
        "professor": "professores",
        "funcionario": "funcionarios"
    }

    if not email or not senha or tipo not in tabelas:
        return jsonify({"erro": "Dados de login inválidos."}), 400

    conexao = None
    cursor = None

    try:
        conexao = conectar_banco()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute(
            "SELECT id_usuario, nome, email, senha FROM usuarios WHERE email = %s",
            (email,)
        )

        usuario = cursor.fetchone()

        if not usuario or not check_password_hash(usuario["senha"], senha):
            return jsonify({"erro": "E-mail ou senha incorretos."}), 401

        tabela = tabelas[tipo]

        cursor.execute(
            f"SELECT id_usuario FROM {tabela} WHERE id_usuario = %s",
            (usuario["id_usuario"],)
        )

        if not cursor.fetchone():
            return jsonify({"erro": "Usuário não pertence a esta categoria."}), 401

        return jsonify({
            "mensagem": "Login realizado com sucesso.",
            "id_usuario": usuario["id_usuario"],
            "nome": usuario["nome"],
            "tipo": tipo
        }), 200

    except mysql.connector.Error as erro:
        print("Erro MySQL no login:", erro)
        return jsonify({"erro": "Não foi possível acessar o banco de dados."}), 500

    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()
