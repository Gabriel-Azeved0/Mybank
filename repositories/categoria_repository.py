from database.connection import get_connection


def criar_categoria(nome, tipo):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO categoria (nome, tipo)
            VALUES (%s, %s)
            RETURNING id;
            """,
            (nome, tipo)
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


def listar_categorias():
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT id, nome, tipo
            FROM categoria
            ORDER BY tipo, nome
            """
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


def atualizar_categoria(id_categoria, nome, tipo):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            UPDATE categoria
            SET nome = %s,
                tipo = %s
            WHERE id = %s;
            """,
            (nome, tipo, id_categoria)
        )

        conn.commit()
        return cursor.rowcount

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()

    

def excluir_categoria(id_categoria):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            DELETE FROM categoria
            WHERE id = %s;
            """,
            (id_categoria,)
        )

        conn.commit()
        return cursor.rowcount

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()

def buscar_categoria_por_nome_tipo(nome, tipo):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT id, nome, tipo
            FROM categoria
            WHERE nome = %s
              AND tipo = %s;
            """,
            (nome, tipo)
        )

        return cursor.fetchone()

    finally:
        cursor.close()
        conn.close()

def listar_categorias_por_tipo(tipo):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT id, nome, tipo
            FROM categoria
            WHERE tipo = %s
            ORDER BY nome;
            """,
            (tipo,)
        )

        return cursor.fetchall()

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
            WHERE m.cliente_id = %s
              AND m.categoria_id = %s
            ORDER BY m.data_movimentacao DESC, m.id DESC;
            """,
            (cliente_id, categoria_id)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()