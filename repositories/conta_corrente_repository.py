from database.connection import get_connection
from decimal import Decimal

def criar_conta_recorrente(
    cliente_id,
    categoria_id,
    nome,
    descricao,
    valor_estimado,
    dia_vencimento,
    data_inicio=None,
    data_fim=None,
    ativa=True
):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        valor_estimado = Decimal(str(valor_estimado))

        cursor.execute(
            """
            INSERT INTO conta_recorrente (
                cliente_id,
                categoria_id,
                nome,
                descricao,
                valor_estimado,
                dia_vencimento,
                data_inicio,
                data_fim,
                ativa
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id;
            """,
            (
                cliente_id,
                categoria_id,
                nome,
                descricao,
                valor_estimado,
                dia_vencimento,
                data_inicio,
                data_fim,
                ativa
            )
        )

        conta_id = cursor.fetchone()[0]

        conn.commit()
        return conta_id

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def listar_contas_recorrentes_cliente(cliente_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT
                cr.id,
                cr.nome,
                cr.descricao,
                cr.valor_estimado,
                cr.dia_vencimento,
                cr.data_inicio,
                cr.data_fim,
                cr.ativa,
                c.nome AS categoria,
                c.tipo AS tipo_categoria
            FROM conta_recorrente cr
            LEFT JOIN categoria c
                ON c.id = cr.categoria_id
            WHERE cr.cliente_id = %s
            ORDER BY cr.ativa DESC, cr.dia_vencimento, cr.nome;
            """,
            (cliente_id,)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


def listar_contas_recorrentes_ativas(cliente_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT
                cr.id,
                cr.nome,
                cr.valor_estimado,
                cr.dia_vencimento,
                c.nome AS categoria
            FROM conta_recorrente cr
            LEFT JOIN categoria c
                ON c.id = cr.categoria_id
            WHERE cr.cliente_id = %s
              AND cr.ativa = TRUE
            ORDER BY cr.dia_vencimento, cr.nome;
            """,
            (cliente_id,)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


def atualizar_conta_recorrente(
    conta_id,
    nome,
    descricao,
    valor_estimado,
    dia_vencimento,
    data_inicio=None,
    data_fim=None,
    ativa=True
):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        valor_estimado = Decimal(str(valor_estimado))

        cursor.execute(
            """
            UPDATE conta_recorrente
            SET nome = %s,
                descricao = %s,
                valor_estimado = %s,
                dia_vencimento = %s,
                data_inicio = %s,
                data_fim = %s,
                ativa = %s
            WHERE id = %s;
            """,
            (
                nome,
                descricao,
                valor_estimado,
                dia_vencimento,
                data_inicio,
                data_fim,
                ativa,
                conta_id
            )
        )

        conn.commit()
        return cursor.rowcount

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def desativar_conta_recorrente(conta_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            UPDATE conta_recorrente
            SET ativa = FALSE
            WHERE id = %s;
            """,
            (conta_id,)
        )

        conn.commit()
        return cursor.rowcount

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def excluir_conta_recorrente(conta_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            DELETE FROM conta_recorrente
            WHERE id = %s;
            """,
            (conta_id,)
        )

        conn.commit()
        return cursor.rowcount

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()