from database.connection import get_connection


def inserir_movimentacao_manual(cliente_id, categoria_id, valor, tipo, nome, data_movimentacao):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT id
            FROM carteira_cliente
            WHERE cliente_id = %s;
            """,
            (cliente_id,)
        )

        carteira = cursor.fetchone()

        if carteira is None:
            raise ValueError("Carteira principal do cliente não encontrada.")

        carteira_cliente_id = carteira[0]

        cursor.execute(
            """
            INSERT INTO movimentacao (
                cliente_id,
                categoria_id,
                carteira_cliente_id,
                valor,
                tipo,
                nome,
                data_movimentacao
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id;
            """,
            (
                cliente_id,
                categoria_id,
                carteira_cliente_id,
                valor,
                tipo,
                nome,
                data_movimentacao
            )
        )

        movimentacao_id = cursor.fetchone()[0]

        if tipo == "receita":
            valor_saldo = valor
        elif tipo == "despesa":
            valor_saldo = -valor
        else:
            raise ValueError("Tipo inválido para movimentação manual.")

        cursor.execute(
            """
            UPDATE carteira_cliente
            SET saldo = saldo + %s
            WHERE id = %s;
            """,
            (valor_saldo, carteira_cliente_id)
        )

        conn.commit()
        return movimentacao_id

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def listar_movimentacoes(cliente_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT 
                m.id,
                m.nome,
                m.tipo,
                m.valor,
                m.data_movimentacao,
                c.nome AS categoria
            FROM movimentacao m
            LEFT JOIN categoria c
                ON c.id = m.categoria_id
            WHERE m.cliente_id = %s
            ORDER BY m.data_movimentacao DESC, m.id DESC;
            """,
            (cliente_id,)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


def excluir_movimentacao(movimentacao_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT 
                id,
                carteira_cliente_id,
                valor,
                tipo
            FROM movimentacao
            WHERE id = %s;
            """,
            (movimentacao_id,)
        )

        movimentacao = cursor.fetchone()

        if movimentacao is None:
            raise ValueError("Movimentação não encontrada.")

        _, carteira_cliente_id, valor, tipo = movimentacao

        if carteira_cliente_id is None:
            raise ValueError("Só é possível excluir movimentações manuais da carteira principal por enquanto.")

        if tipo == "receita":
            valor_estorno = -valor
        elif tipo == "despesa":
            valor_estorno = valor
        else:
            raise ValueError("Tipo inválido para exclusão manual.")

        cursor.execute(
            """
            UPDATE carteira_cliente
            SET saldo = saldo + %s
            WHERE id = %s;
            """,
            (valor_estorno, carteira_cliente_id)
        )

        cursor.execute(
            """
            DELETE FROM movimentacao
            WHERE id = %s;
            """,
            (movimentacao_id,)
        )

        conn.commit()
        return cursor.rowcount

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()