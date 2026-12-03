from datetime import date, datetime

import mysql.connector
from flask import Blueprint, jsonify, request

from database import conectar_banco

agenda_bp = Blueprint("agenda", __name__)


def _data_valida(valor):
    try:
        return datetime.strptime(valor, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def _hora_valida(valor):
    try:
        return datetime.strptime(valor, "%H:%M").time()
    except (TypeError, ValueError):
        return None


def _professor_existe(cursor, professor_id):
    cursor.execute(
        "SELECT id_usuario FROM professores WHERE id_usuario = %s",
        (professor_id,)
    )
    return cursor.fetchone() is not None


def _aluno_existe(cursor, aluno_id):
    cursor.execute(
        "SELECT id_usuario FROM alunos WHERE id_usuario = %s",
        (aluno_id,)
    )
    return cursor.fetchone() is not None


def _consultar_agendamentos(cursor, condicao, parametros):
    cursor.execute(f"""
        SELECT
            ag.id_agendamento,
            ag.id_aluno,
            ag.id_treino,
            DATE_FORMAT(ag.data_treino, '%Y-%m-%d') AS data_treino,
            TIME_FORMAT(ag.horario, '%H:%i') AS horario,
            ag.status_presenca,
            u.nome AS aluno_nome,
            t.nome AS treino_nome,
            e.nome AS exercicio_nome,
            e.maquina AS maquina,
            te.series,
            te.repeticoes
        FROM agenda_treinos ag
        INNER JOIN usuarios u
            ON u.id_usuario = ag.id_aluno
        INNER JOIN treinos t
            ON t.id_treino = ag.id_treino
        LEFT JOIN treino_exercicios te
            ON te.id_treino = t.id_treino
        LEFT JOIN exercicios e
            ON e.id_exercicio = te.id_exercicio
        WHERE {condicao}
        ORDER BY ag.data_treino, ag.horario, u.nome, te.id_exercicio
    """, parametros)

    resultados = cursor.fetchall()
    agendamentos = {}

    for linha in resultados:
        id_agendamento = linha["id_agendamento"]

        if id_agendamento not in agendamentos:
            agendamentos[id_agendamento] = {
                "id_agendamento": id_agendamento,
                "id_aluno": linha["id_aluno"],
                "id_treino": linha["id_treino"],
                "data_treino": linha["data_treino"],
                "horario": linha["horario"],
                "status_presenca": linha["status_presenca"],
                "aluno_nome": linha["aluno_nome"],
                "treino_nome": linha["treino_nome"],
                "exercicios": []
            }

        if linha["exercicio_nome"]:
            agendamentos[id_agendamento]["exercicios"].append({
                "nome": linha["exercicio_nome"],
                "maquina": linha["maquina"],
                "series": linha["series"],
                "repeticoes": linha["repeticoes"]
            })

    return list(agendamentos.values())




@agenda_bp.route("/agenda/disponibilidade", methods=["GET"])
def listar_disponibilidade():
    inicio = request.args.get("inicio")
    fim = request.args.get("fim")
    data_inicio = _data_valida(inicio)
    data_fim = _data_valida(fim)

    if not data_inicio or not data_fim or data_inicio > data_fim:
        return jsonify({"mensagem": "Informe um período válido."}), 400

    conexao = None
    cursor = None
    try:
        conexao = conectar_banco()
        cursor = conexao.cursor(dictionary=True)
        cursor.execute("""
            SELECT DATE_FORMAT(data_agenda, '%Y-%m-%d') AS data,
                   TRUE AS bloqueado
            FROM agenda_disponibilidade
            WHERE data_agenda BETWEEN %s AND %s
              AND disponivel = FALSE
        """, (inicio, fim))
        return jsonify(cursor.fetchall()), 200
    except mysql.connector.Error as erro:
        print("Erro MySQL ao consultar disponibilidade:", erro)
        return jsonify({"mensagem": "Erro ao consultar os dias disponíveis."}), 500
    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()


@agenda_bp.route("/agenda/professor/disponibilidade", methods=["POST"])
def definir_disponibilidade():
    dados = request.get_json(silent=True) or {}
    try:
        professor_id = int(dados.get("professor_id"))
    except (TypeError, ValueError):
        professor_id = 0

    data_agenda = dados.get("data")
    bloqueado = dados.get("bloqueado")
    data_convertida = _data_valida(data_agenda)

    if not professor_id or not data_convertida or not isinstance(bloqueado, bool):
        return jsonify({"mensagem": "Informe professor, data e se o dia será bloqueado."}), 400

    conexao = None
    cursor = None
    try:
        conexao = conectar_banco()
        cursor = conexao.cursor(dictionary=True)

        if not _professor_existe(cursor, professor_id):
            return jsonify({"mensagem": "Professor não encontrado."}), 403

        if bloqueado:
            cursor.execute("""
                INSERT INTO agenda_disponibilidade (data_agenda, disponivel, id_professor)
                VALUES (%s, FALSE, %s)
                ON DUPLICATE KEY UPDATE
                    disponivel = FALSE,
                    id_professor = VALUES(id_professor)
            """, (data_convertida, professor_id))
            mensagem = "Dia bloqueado com sucesso."
        else:
            cursor.execute("""
                DELETE FROM agenda_disponibilidade
                WHERE data_agenda = %s
            """, (data_convertida,))
            mensagem = "Dia desbloqueado com sucesso."

        conexao.commit()
        return jsonify({
            "mensagem": mensagem,
            "data": data_agenda,
            "bloqueado": bloqueado
        }), 200
    except mysql.connector.Error as erro:
        if conexao:
            conexao.rollback()
        print("Erro MySQL ao alterar bloqueio da agenda:", erro)
        return jsonify({"mensagem": "Erro ao alterar o bloqueio do dia."}), 500
    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()


@agenda_bp.route("/agenda/aluno/<int:id_aluno>", methods=["GET"])
def listar_agenda_aluno(id_aluno):
    inicio = request.args.get("inicio")
    fim = request.args.get("fim")

    if bool(inicio) != bool(fim):
        return jsonify({"mensagem": "Informe as duas datas do período."}), 400

    if inicio and fim:
        data_inicio = _data_valida(inicio)
        data_fim = _data_valida(fim)
        if not data_inicio or not data_fim or data_inicio > data_fim:
            return jsonify({"mensagem": "Período de datas inválido."}), 400
        condicao = "ag.id_aluno = %s AND ag.data_treino BETWEEN %s AND %s"
        parametros = (id_aluno, inicio, fim)
    else:
        condicao = "ag.id_aluno = %s"
        parametros = (id_aluno,)

    conexao = None
    cursor = None
    try:
        conexao = conectar_banco()
        cursor = conexao.cursor(dictionary=True)

        if not _aluno_existe(cursor, id_aluno):
            return jsonify({"mensagem": "Aluno não encontrado."}), 404

        return jsonify(_consultar_agendamentos(cursor, condicao, parametros)), 200

    except mysql.connector.Error as erro:
        print("Erro MySQL ao consultar agenda do aluno:", erro)
        return jsonify({"mensagem": "Erro ao consultar a agenda."}), 500
    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()


@agenda_bp.route("/agenda/aluno/<int:id_aluno>", methods=["POST"])
def cadastrar_disponibilidade_aluno(id_aluno):
    dados = request.get_json(silent=True) or {}
    try:
        id_treino = int(dados.get("id_treino"))
    except (TypeError, ValueError):
        id_treino = 0
    data_treino = dados.get("data_treino")
    horario = dados.get("horario")

    data_convertida = _data_valida(data_treino)
    hora_convertida = _hora_valida(horario)

    if id_treino < 1 or not data_convertida or not hora_convertida:
        return jsonify({
            "mensagem": "Informe um treino, uma data válida e um horário válido (HH:MM)."
        }), 400

    if data_convertida < date.today():
        return jsonify({"mensagem": "Não é possível agendar um treino em uma data passada."}), 400

    conexao = None
    cursor = None
    try:
        conexao = conectar_banco()
        cursor = conexao.cursor(dictionary=True)

        if not _aluno_existe(cursor, id_aluno):
            return jsonify({"mensagem": "Aluno não encontrado."}), 404

        cursor.execute("""
            SELECT data_agenda
            FROM agenda_disponibilidade
            WHERE data_agenda = %s AND disponivel = FALSE
        """, (data_convertida,))
        dia_bloqueado = cursor.fetchone()

        if dia_bloqueado:
            return jsonify({
                "mensagem": "A academia estará fechada nesta data. Não é possível agendar."
            }), 403

        cursor.execute("""
            SELECT id_treino
            FROM treinos
            WHERE id_treino = %s AND id_aluno = %s
        """, (id_treino, id_aluno))

        if not cursor.fetchone():
            return jsonify({
                "mensagem": "O treino selecionado não pertence a este aluno."
            }), 404

        cursor.execute("""
            INSERT INTO agenda_treinos
                (id_aluno, id_treino, data_treino, horario)
            VALUES (%s, %s, %s, %s)
        """, (id_aluno, id_treino, data_convertida, hora_convertida))

        id_agendamento = cursor.lastrowid
        conexao.commit()

        return jsonify({
            "mensagem": "Treino agendado com sucesso.",
            "id_agendamento": id_agendamento
        }), 201

    except mysql.connector.IntegrityError:
        if conexao:
            conexao.rollback()
        return jsonify({
            "mensagem": "Você já possui um treino marcado nesse dia e horário."
        }), 409
    except mysql.connector.Error as erro:
        if conexao:
            conexao.rollback()
        print("Erro MySQL ao registrar disponibilidade:", erro)
        return jsonify({"mensagem": "Erro ao registrar a disponibilidade."}), 500
    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()


@agenda_bp.route("/agenda/professor", methods=["GET"])
def listar_agenda_professor():
    professor_id = request.args.get("professor_id", type=int)
    data_consulta = request.args.get("data") or date.today().isoformat()

    if not professor_id or not _data_valida(data_consulta):
        return jsonify({"mensagem": "Informe um professor e uma data válida."}), 400

    conexao = None
    cursor = None
    try:
        conexao = conectar_banco()
        cursor = conexao.cursor(dictionary=True)

        if not _professor_existe(cursor, professor_id):
            return jsonify({"mensagem": "Professor não encontrado."}), 403

        agendamentos = _consultar_agendamentos(
            cursor,
            "ag.data_treino = %s",
            (data_consulta,)
        )
        return jsonify(agendamentos), 200

    except mysql.connector.Error as erro:
        print("Erro MySQL ao consultar agenda do professor:", erro)
        return jsonify({"mensagem": "Erro ao consultar a agenda."}), 500
    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()
