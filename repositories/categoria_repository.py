from database.connection import get_connection


def criar_categoria(cliente_id, nome, tipo):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO categoria (cliente_id, nome, tipo)
            VALUES (%s, %s, %s)
            RETURNING id;
            """,
            (cliente_id, nome, tipo)
        )

        categoria_id = cursor.fetchone()[0]

        conn.commit()
        return categoria_id

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def listar_categorias(cliente_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT id, nome, tipo
            FROM categoria
            WHERE cliente_id = %s
            ORDER BY tipo, nome;
            """,
            (cliente_id,)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


def listar_categorias_por_tipo(cliente_id, tipo):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT id, nome, tipo
            FROM categoria
            WHERE cliente_id = %s
              AND tipo = %s
            ORDER BY nome;
            """,
            (cliente_id, tipo)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


def atualizar_categoria(cliente_id, id_categoria, nome, tipo):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            UPDATE categoria
            SET nome = %s,
                tipo = %s
            WHERE id = %s
              AND cliente_id = %s;
            """,
            (nome, tipo, id_categoria, cliente_id)
        )

        conn.commit()
        return cursor.rowcount

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def excluir_categoria(cliente_id, id_categoria):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            DELETE FROM categoria
            WHERE id = %s
              AND cliente_id = %s;
            """,
            (id_categoria, cliente_id)
        )

        conn.commit()
        return cursor.rowcount

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def buscar_categoria_por_nome_tipo(cliente_id, nome, tipo):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT id, nome, tipo
            FROM categoria
            WHERE cliente_id = %s
              AND nome = %s
              AND tipo = %s;
            """,
            (cliente_id, nome, tipo)
        )

        return cursor.fetchone()

    finally:
        cursor.close()
        conn.close()


def listar_movimentacoes_por_categoria(cliente_id, categoria_id):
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
                m.referencia
            FROM movimentacao m
            INNER JOIN categoria c
                ON c.id = m.categoria_id
            WHERE m.cliente_id = %s
              AND m.categoria_id = %s
              AND c.cliente_id = %s
            ORDER BY m.data_movimentacao DESC, m.id DESC;
            """,
            (cliente_id, categoria_id, cliente_id)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()