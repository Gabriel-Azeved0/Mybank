from repositories.meta_repository import (
    criar_meta,
    listar_metas_cliente,
    aportar_valor_meta,
    retirar_valor_meta
)

from repositories.carteira_repository import buscar_saldos_cliente
from repositories.movimentacao_repository import listar_movimentacoes

"""
cliente_id = 1

print("Saldo inicial:")
print(buscar_saldos_cliente(cliente_id))


# 1. Criar meta
meta_id = criar_meta(
    cliente_id=cliente_id,
    nome="Comprar Notebook",
    descricao="Meta para comprar um notebook novo",
    valor_alvo=2000,
    data_inicio="2026-06-24",
    data_fim="2026-12-31",
    recorrencia=False
)

print("\nMeta criada com ID:", meta_id)


# 2. Listar metas
print("\nMetas do cliente:")
for meta in listar_metas_cliente(cliente_id):
    print(meta)


# 3. Aportar valor na meta
mov_aporte = aportar_valor_meta(
    cliente_id=cliente_id,
    meta_id=meta_id,
    valor=500,
    nome="Primeiro aporte notebook",
    data_movimentacao="2026-06-24"
)

print("\nMovimentação de aporte criada:", mov_aporte)

print("\nSaldo após aporte:")
print(buscar_saldos_cliente(cliente_id))


print("\nMetas após aporte:")
for meta in listar_metas_cliente(cliente_id):
    print(meta)


# 4. Tentar aportar acima do valor alvo
print("\nTentando aportar acima do valor alvo...")

try:
    aportar_valor_meta(
        cliente_id=cliente_id,
        meta_id=meta_id,
        valor=2000,
        nome="Aporte acima do alvo",
        data_movimentacao="2026-06-24"
    )
except ValueError as erro:
    print("Erro esperado:", erro)


print("\nSaldo após tentativa inválida:")
print(buscar_saldos_cliente(cliente_id))


# 5. Retirar valor da meta
mov_retirada = retirar_valor_meta(
    cliente_id=cliente_id,
    meta_id=meta_id,
    valor=200,
    nome="Retirada parcial da meta",
    data_movimentacao="2026-06-24"
)

print("\nMovimentação de retirada criada:", mov_retirada)

print("\nSaldo após retirada:")
print(buscar_saldos_cliente(cliente_id))


print("\nMetas após retirada:")
for meta in listar_metas_cliente(cliente_id):
    print(meta)


# 6. Listar movimentações
print("\nMovimentações:")
for movimentacao in listar_movimentacoes(cliente_id):
    print(movimentacao)"""

cliente_id = 1
meta_id = 1

print("Saldo antes da tentativa:")
print(buscar_saldos_cliente(cliente_id))

print("\nMeta antes da tentativa:")
for meta in listar_metas_cliente(cliente_id):
    print(meta)

print("\nTentando aportar valor acima do alvo...")

try:
    aportar_valor_meta(
        cliente_id=cliente_id,
        meta_id=meta_id,
        valor=1800,
        nome="Teste aporte acima do alvo",
        data_movimentacao="2026-06-24"
    )
except ValueError as erro:
    print("Erro esperado:", erro)

print("\nSaldo após tentativa inválida:")
print(buscar_saldos_cliente(cliente_id))

print("\nMeta após tentativa inválida:")
for meta in listar_metas_cliente(cliente_id):
    print(meta)