from repositories.categoria_repository import (
    criar_categoria,
    buscar_categoria_por_nome_tipo
)

from repositories.orcamento_repository import (
    criar_orcamento,
    listar_orcamentos_cliente,
    buscar_orcamento_por_categoria_mes,
    atualizar_orcamento,
    excluir_orcamento
)


cliente_id = 1

categoria = buscar_categoria_por_nome_tipo("Mercado Orçamento Junho", "despesa")

if categoria is None:
    categoria_id = criar_categoria("Mercado Orçamento Junho", "despesa")
else:
    categoria_id = categoria[0]

orcamento_id = criar_orcamento(
    cliente_id=cliente_id,
    categoria_id=categoria_id,
    mes=6,
    ano=2026,
    valor_planejado=800
)

print("Orçamento criado com ID:", orcamento_id)

print("\nOrçamentos do cliente:")
for orcamento in listar_orcamentos_cliente(cliente_id):
    print(orcamento)

orcamento_encontrado = buscar_orcamento_por_categoria_mes(
    cliente_id=cliente_id,
    categoria_id=categoria_id,
    mes=6,
    ano=2026
)

print("\nOrçamento encontrado:")
print(orcamento_encontrado)

linhas_atualizadas = atualizar_orcamento(
    orcamento_id=orcamento_id,
    valor_planejado=950
)

print("\nLinhas atualizadas:", linhas_atualizadas)

print("\nOrçamentos após atualização:")
for orcamento in listar_orcamentos_cliente(cliente_id):
    print(orcamento)

linhas_excluidas = excluir_orcamento(orcamento_id)

print("\nLinhas excluídas:", linhas_excluidas)

print("\nOrçamentos após exclusão:")
for orcamento in listar_orcamentos_cliente(cliente_id):
    print(orcamento)