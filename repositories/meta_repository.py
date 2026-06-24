from database.connection import get_connection
from decimal import Decimal

def criar_meta(cliente_id, nome, descricao, valor_alvo, data_inicio=None, data_fim=None, recorrencia=False):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        valor_alvo = Decimal(str(valor_alvo))

        cursor.execute(
            """
            INSERT INTO meta (
                cliente_id,
                nome,
                descricao,
                valor_alvo,
                valor_atual,
                data_inicio,
                data_fim,
                recorrencia
            )
            VALUES (%s, %s, %s, %s, 0, %s, %s, %s)
            RETURNING id;
            """,
            (
                cliente_id,
                nome,
                descricao,
                valor_alvo,
                data_inicio,
                data_fim,
                recorrencia
            )
        )

        meta_id = cursor.fetchone()[0]

        conn.commit()
        return meta_id

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def listar_metas_cliente(cliente_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT
                id,
                nome,
                descricao,
                valor_alvo,
                valor_atual,
                data_inicio,
                data_fim,
                recorrencia
            FROM meta
            WHERE cliente_id = %s
            ORDER BY id DESC;
            """,
            (cliente_id,)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


def aportar_valor_meta(cliente_id, meta_id, valor, nome="Aporte para meta", data_movimentacao=None):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        valor = Decimal(str(valor))

        if data_movimentacao is None:
            cursor.execute("SELECT CURRENT_DATE;")
            data_movimentacao = cursor.fetchone()[0]

        # 1. Buscar a meta primeiro
        cursor.execute(
            """
            SELECT valor_alvo, valor_atual
            FROM meta
            WHERE id = %s
              AND cliente_id = %s;
            """,
            (meta_id, cliente_id)
        )

        meta = cursor.fetchone()

        if meta is None:
            raise ValueError("Meta não encontrada para este cliente.")

        valor_alvo, valor_atual = meta

        # 2. Validar se o aporte ultrapassa o valor alvo
        if valor_atual + valor > valor_alvo:
            raise ValueError("Aporte excede o valor alvo da meta.")

        # 3. Buscar carteira principal
        cursor.execute(
            """
            SELECT id, saldo
            FROM carteira_cliente
            WHERE cliente_id = %s;
            """,
            (cliente_id,)
        )

        carteira_cliente = cursor.fetchone()

        if carteira_cliente is None:
            raise ValueError("Carteira principal do cliente não encontrada.")

        carteira_cliente_id, saldo_livre = carteira_cliente

        # 4. Validar se há saldo disponível
        if saldo_livre < valor:
            raise ValueError("Saldo insuficiente na carteira principal.")

        # 5. Buscar carteira de metas
        cursor.execute(
            """
            SELECT id
            FROM carteira_meta
            WHERE cliente_id = %s;
            """,
            (cliente_id,)
        )

        carteira_meta = cursor.fetchone()

        if carteira_meta is None:
            raise ValueError("Carteira de metas do cliente não encontrada.")

        carteira_meta_id = carteira_meta[0]

        # 6. Atualizar carteira principal
        cursor.execute(
            """
            UPDATE carteira_cliente
            SET saldo = saldo - %s
            WHERE id = %s;
            """,
            (valor, carteira_cliente_id)
        )

        # 7. Atualizar carteira de metas
        cursor.execute(
            """
            UPDATE carteira_meta
            SET saldo = saldo + %s
            WHERE id = %s;
            """,
            (valor, carteira_meta_id)
        )

        # 8. Atualizar valor atual da meta
        cursor.execute(
            """
            UPDATE meta
            SET valor_atual = valor_atual + %s
            WHERE id = %s;
            """,
            (valor, meta_id)
        )

        # 9. Registrar movimentação
        cursor.execute(
            """
            INSERT INTO movimentacao (
                cliente_id,
                meta_id,
                carteira_meta_id,
                valor,
                tipo,
                nome,
                data_movimentacao
            )
            VALUES (%s, %s, %s, %s, 'aporte_meta', %s, %s)
            RETURNING id;
            """,
            (
                cliente_id,
                meta_id,
                carteira_meta_id,
                valor,
                nome,
                data_movimentacao
            )
        )

        movimentacao_id = cursor.fetchone()[0]

        conn.commit()
        return movimentacao_id

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def retirar_valor_meta(cliente_id, meta_id, valor, nome="Retirada da meta", data_movimentacao=None):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        valor = Decimal(str(valor))
        
        if data_movimentacao is None:
            cursor.execute("SELECT CURRENT_DATE;")
            data_movimentacao = cursor.fetchone()[0]

        cursor.execute(
            """
            SELECT id
            FROM carteira_cliente
            WHERE cliente_id = %s;
            """,
            (cliente_id,)
        )

        carteira_cliente = cursor.fetchone()

        if carteira_cliente is None:
            raise ValueError("Carteira principal do cliente não encontrada.")

        carteira_cliente_id = carteira_cliente[0]

        cursor.execute(
            """
            SELECT id, saldo
            FROM carteira_meta
            WHERE cliente_id = %s;
            """,
            (cliente_id,)
        )

        carteira_meta = cursor.fetchone()

        if carteira_meta is None:
            raise ValueError("Carteira de metas do cliente não encontrada.")

        carteira_meta_id, saldo_meta = carteira_meta

        cursor.execute(
            """
            SELECT valor_atual
            FROM meta
            WHERE id = %s
              AND cliente_id = %s;
            """,
            (meta_id, cliente_id)
        )

        meta = cursor.fetchone()

        if meta is None:
            raise ValueError("Meta não encontrada para este cliente.")

        valor_atual = meta[0]

        if valor_atual < valor:
            raise ValueError("Valor de retirada maior que o valor disponível na meta.")

        if saldo_meta < valor:
            raise ValueError("Saldo insuficiente na carteira de metas.")

        cursor.execute(
            """
            UPDATE carteira_cliente
            SET saldo = saldo + %s
            WHERE id = %s;
            """,
            (valor, carteira_cliente_id)
        )

        cursor.execute(
            """
            UPDATE carteira_meta
            SET saldo = saldo - %s
            WHERE id = %s;
            """,
            (valor, carteira_meta_id)
        )

        cursor.execute(
            """
            UPDATE meta
            SET valor_atual = valor_atual - %s
            WHERE id = %s;
            """,
            (valor, meta_id)
        )

        cursor.execute(
            """
            INSERT INTO movimentacao (
                cliente_id,
                meta_id,
                carteira_meta_id,
                valor,
                tipo,
                nome,
                data_movimentacao
            )
            VALUES (%s, %s, %s, %s, 'retirada_meta', %s, %s)
            RETURNING id;
            """,
            (
                cliente_id,
                meta_id,
                carteira_meta_id,
                valor,
                nome,
                data_movimentacao
            )
        )

        movimentacao_id = cursor.fetchone()[0]

        conn.commit()
        return movimentacao_id

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()