from database.connection import get_connection
from decimal import Decimal

def criar_orcamento(cliente_id, categoria_id, mes, ano, valor_planejado):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        valor_planejado = Decimal(str(valor_planejado))

        cursor.execute(
            """
            INSERT INTO orcamento_mensal (
                cliente_id,
                categoria_id,
                mes,
                ano,
                valor_planejado
            )
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id;
            """,
            (
                cliente_id,
                categoria_id,
                mes,
                ano,
                valor_planejado
            )
        )

        orcamento_id = cursor.fetchone()[0]

        conn.commit()
        return orcamento_id

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def listar_orcamentos_cliente(cliente_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT
                o.id,
                o.mes,
                o.ano,
                o.valor_planejado,
                c.id AS categoria_id,
                c.nome AS categoria,
                c.tipo AS tipo_categoria
            FROM orcamento_mensal o
            INNER JOIN categoria c
                ON c.id = o.categoria_id
            WHERE o.cliente_id = %s
            ORDER BY o.ano DESC, o.mes DESC, c.nome;
            """,
            (cliente_id,)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


def buscar_orcamento_por_categoria_mes(cliente_id, categoria_id, mes, ano):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT
                id,
                cliente_id,
                categoria_id,
                mes,
                ano,
                valor_planejado
            FROM orcamento_mensal
            WHERE cliente_id = %s
              AND categoria_id = %s
              AND mes = %s
              AND ano = %s;
            """,
            (
                cliente_id,
                categoria_id,
                mes,
                ano
            )
        )

        return cursor.fetchone()

    finally:
        cursor.close()
        conn.close()


def atualizar_orcamento(orcamento_id, valor_planejado):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            UPDATE orcamento_mensal
            SET valor_planejado = %s
            WHERE id = %s;
            """,
            (
                valor_planejado,
                orcamento_id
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


def excluir_orcamento(orcamento_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            DELETE FROM orcamento_mensal
            WHERE id = %s;
            """,
            (orcamento_id,)
        )

        conn.commit()
        return cursor.rowcount

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()