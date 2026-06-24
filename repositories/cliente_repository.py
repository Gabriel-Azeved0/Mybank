from database.connection import get_connection


def criar_cliente(nome, email, senha):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO cliente (nome, email, senha_hash)
            VALUES (%s, %s, %s)
            RETURNING id;
            """,
            (nome, email, senha)
        )

        cliente_id = cursor.fetchone()[0]

        cursor.execute(
            """
            INSERT INTO carteira_cliente (cliente_id)
            VALUES (%s);
            """,
            (cliente_id,)
        )

        cursor.execute(
            """
            INSERT INTO carteira_meta (cliente_id)
            VALUES (%s);
            """,
            (cliente_id,)
        )

        cursor.execute(
            """
            INSERT INTO carteira_parcelamento (cliente_id)
            VALUES (%s);
            """,
            (cliente_id,)
        )

        conn.commit()
        return cliente_id

    except Exception as error:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def buscar_cliente_por_email(email):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT id, nome, email, senha_hash
            FROM cliente
            WHERE email = %s;
            """,
            (email,)
        )

        return cursor.fetchone()

    finally:
        cursor.close()
        conn.close()

def buscar_cliente_por_id(cliente_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT id, nome, email, telefone
            FROM cliente
            WHERE id = %s
        """, (cliente_id,))

        return cursor.fetchone()

    except Exception as erro:
        print("Erro ao buscar cliente por ID:", erro)
        return None

    finally:
        cursor.close()
        conn.close()