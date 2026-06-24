from database.connection import get_connection


def receitas_despesas_por_mes(cliente_id, ano):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT
                EXTRACT(MONTH FROM data_movimentacao)::INTEGER AS mes,
                tipo,
                SUM(valor) AS total
            FROM movimentacao
            WHERE cliente_id = %s
              AND EXTRACT(YEAR FROM data_movimentacao)::INTEGER = %s
              AND tipo IN ('receita', 'despesa')
            GROUP BY mes, tipo
            ORDER BY mes, tipo;
            """,
            (cliente_id, ano)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


def gastos_por_categoria(cliente_id, mes, ano):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT
                c.nome AS categoria,
                SUM(m.valor) AS total
            FROM movimentacao m
            INNER JOIN categoria c
                ON c.id = m.categoria_id
            WHERE m.cliente_id = %s
              AND m.tipo IN ('despesa', 'parcela')
              AND EXTRACT(MONTH FROM m.data_movimentacao)::INTEGER = %s
              AND EXTRACT(YEAR FROM m.data_movimentacao)::INTEGER = %s
            GROUP BY c.nome
            ORDER BY total DESC;
            """,
            (cliente_id, mes, ano)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


def planejado_vs_real(cliente_id, mes, ano):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT
                c.nome AS categoria,
                o.valor_planejado,
                COALESCE(SUM(m.valor), 0) AS valor_real
            FROM orcamento_mensal o
            INNER JOIN categoria c
                ON c.id = o.categoria_id
            LEFT JOIN movimentacao m
                ON m.categoria_id = o.categoria_id
               AND m.cliente_id = o.cliente_id
               AND m.tipo IN ('despesa', 'parcela')
               AND EXTRACT(MONTH FROM m.data_movimentacao)::INTEGER = o.mes
               AND EXTRACT(YEAR FROM m.data_movimentacao)::INTEGER = o.ano
            WHERE o.cliente_id = %s
              AND o.mes = %s
              AND o.ano = %s
            GROUP BY c.nome, o.valor_planejado
            ORDER BY c.nome;
            """,
            (cliente_id, mes, ano)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()

def projecao_parcelas_futuras(cliente_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT
                EXTRACT(YEAR FROM m.data_movimentacao)::INTEGER AS ano,
                EXTRACT(MONTH FROM m.data_movimentacao)::INTEGER AS mes,
                SUM(m.valor) AS total_parcelas
            FROM movimentacao m
            WHERE m.cliente_id = %s
              AND m.tipo = 'parcela'
              AND m.data_movimentacao >= CURRENT_DATE
            GROUP BY ano, mes
            ORDER BY ano, mes;
            """,
            (cliente_id,)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


def total_contas_recorrentes_ativas(cliente_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT
                COALESCE(SUM(valor_estimado), 0) AS total_recorrente
            FROM conta_recorrente
            WHERE cliente_id = %s
              AND ativa = TRUE;
            """,
            (cliente_id,)
        )

        return cursor.fetchone()[0]

    finally:
        cursor.close()
        conn.close()