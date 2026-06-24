from repositories.categoria_repository import criar_categoria
from repositories.movimentacao_repository import (
    inserir_movimentacao_manual,
    listar_movimentacoes,
    excluir_movimentacao
)
from repositories.carteira_repository import buscar_saldos_cliente


cliente_id = 1

# Criar categorias para teste
categoria_receita = criar_categoria("Salário Junho", "receita")
categoria_despesa = criar_categoria("Mercado Junho", "despesa")

print("Categoria receita:", categoria_receita)
print("Categoria despesa:", categoria_despesa)

# Saldo inicial
print("\nSaldo inicial:")
print(buscar_saldos_cliente(cliente_id))

# Receita
mov_receita = inserir_movimentacao_manual(
    cliente_id=cliente_id,
    categoria_id=categoria_receita,
    valor=1000,
    tipo="receita",
    nome="Pagamento",
    data_movimentacao="2026-06-24"
)

print("\nMovimentação receita:", mov_receita)

print("\nSaldo após receita:")
print(buscar_saldos_cliente(cliente_id))

# Despesa
mov_despesa = inserir_movimentacao_manual(
    cliente_id=cliente_id,
    categoria_id=categoria_despesa,
    valor=300,
    tipo="despesa",
    nome="Compra Mercado",
    data_movimentacao="2026-06-24"
)

print("\nMovimentação despesa:", mov_despesa)

print("\nSaldo após despesa:")
print(buscar_saldos_cliente(cliente_id))

# Listagem
print("\nMovimentações:")
for mov in listar_movimentacoes(cliente_id):
    print(mov)

# Exclusão da despesa
excluir_movimentacao(mov_despesa)

print("\nSaldo após excluir despesa:")
print(buscar_saldos_cliente(cliente_id))

print("\nMovimentações finais:")
for mov in listar_movimentacoes(cliente_id):
    print(mov)