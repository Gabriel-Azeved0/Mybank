from datetime import datetime, date
from decimal import Decimal, ROUND_HALF_UP
import calendar

from database.connection import get_connection


def adicionar_meses(data_base, meses):
    mes = data_base.month - 1 + meses
    ano = data_base.year + mes // 12
    mes = mes % 12 + 1

    ultimo_dia_mes = calendar.monthrange(ano, mes)[1]
    dia = min(data_base.day, ultimo_dia_mes)

    return date(ano, mes, dia)


def converter_para_data(valor):
    if isinstance(valor, date):
        return valor

    return datetime.strptime(valor, "%Y-%m-%d").date()


def criar_parcelamento(
    cliente_id,
    categoria_id,
    nome,
    descricao,
    valor_total,
    qtd_parcelas,
    data_inicio,
    recorrencia=False
):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        if qtd_parcelas <= 0:
            raise ValueError("A quantidade de parcelas deve ser maior que zero.")
        
        cursor.execute(
            """
            SELECT id
            FROM carteira_parcelamento
            WHERE cliente_id = %s;
            """,
            [cliente_id]
        )

        carteira_parcelamento = cursor.fetchone()

        if not carteira_parcelamento:
            raise ValueError("Carteira de parcelamentos não encontrada para este cliente.")

        carteira_parcelamento_id = carteira_parcelamento[0]

        valor_total = Decimal(str(valor_total)).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        data_inicio = converter_para_data(data_inicio)

        valor_parcela = (valor_total / Decimal(qtd_parcelas)).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        cursor.execute(
            """
            SELECT id
            FROM carteira_parcelamento
            WHERE cliente_id = %s;
            """,
            (cliente_id,)
        )

        carteira_parcelamento = cursor.fetchone()

        if carteira_parcelamento is None:
            raise ValueError("Carteira de parcelamentos do cliente não encontrada.")

        carteira_parcelamento_id = carteira_parcelamento[0]

        cursor.execute(
            """
            INSERT INTO parcelamento (
                cliente_id,
                nome,
                descricao,
                valor_total,
                qtd_parcelas,
                valor_parcela,
                data_inicio,
                recorrencia
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id;
            """,
            (
                cliente_id,
                nome,
                descricao,
                valor_total,
                qtd_parcelas,
                valor_parcela,
                data_inicio,
                recorrencia
            )
        )

        parcelamento_id = cursor.fetchone()[0]

        cursor.execute(
            """
            UPDATE carteira_parcelamento
            SET saldo = saldo + %s
            WHERE id = %s;
            """,
            (valor_total, carteira_parcelamento_id)
        )

        movimentacoes_ids = []
        soma_parcelas = Decimal("0.00")

        for numero_parcela in range(1, qtd_parcelas + 1):
            data_parcela = adicionar_meses(data_inicio, numero_parcela - 1)

            if numero_parcela == qtd_parcelas:
                valor_da_parcela = valor_total - soma_parcelas
            else:
                valor_da_parcela = valor_parcela
                soma_parcelas += valor_da_parcela

            nome_parcela = f"{nome} - Parcela {numero_parcela}/{qtd_parcelas}"
            referencia = f"{numero_parcela}/{qtd_parcelas}"
            cursor.execute(
                """
                INSERT INTO movimentacao (
                    cliente_id,
                    categoria_id,
                    parcelamento_id,
                    carteira_parcelamento_id,
                    valor,
                    tipo,
                    nome,
                    data_movimentacao,
                    referencia
                )
                VALUES (%s, %s, %s, %s, %s, 'parcela', %s, %s, %s)
                RETURNING id;
                """,
                [   
                    cliente_id,
                    categoria_id,
                    parcelamento_id,
                    carteira_parcelamento_id,
                    valor_da_parcela,
                    nome_parcela,
                    data_parcela,
                    referencia 
                ]
            )

            movimentacao_id = cursor.fetchone()[0]
            movimentacoes_ids.append(movimentacao_id)

        conn.commit()

        return {
            "parcelamento_id": parcelamento_id,
            "movimentacoes_ids": movimentacoes_ids
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def listar_parcelamentos_cliente(cliente_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT
                id,
                nome,
                descricao,
                valor_total,
                qtd_parcelas,
                valor_parcela,
                data_inicio,
                recorrencia
            FROM parcelamento
            WHERE cliente_id = %s
            ORDER BY id DESC;
            """,
            (cliente_id,)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()

def listar_projecao_parcelas_cliente(cliente_id):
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