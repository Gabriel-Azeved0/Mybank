from database.connection import get_connection


def buscar_saldos_cliente(cliente_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT 
                cc.saldo AS saldo_livre,
                cm.saldo AS saldo_meta,
                cp.saldo AS saldo_parcelamento
            FROM cliente c
            LEFT JOIN carteira_cliente cc 
                ON cc.cliente_id = c.id
            LEFT JOIN carteira_meta cm 
                ON cm.cliente_id = c.id
            LEFT JOIN carteira_parcelamento cp 
                ON cp.cliente_id = c.id
            WHERE c.id = %s;
            """,
            (cliente_id,)
        )

        return cursor.fetchone()

    finally:
        cursor.close()
        conn.close()


def atualizar_saldo_carteira(tabela, cliente_id, valor):
    tabelas_permitidas = [
        "carteira_cliente",
        "carteira_meta",
        "carteira_parcelamento"
    ]

    if tabela not in tabelas_permitidas:
        raise ValueError("Tabela de carteira inválida.")

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            f"""
            UPDATE {tabela}
            SET saldo = saldo + %s
            WHERE cliente_id = %s;
            """,
            (valor, cliente_id)
        )

        conn.commit()
        return cursor.rowcount

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()

