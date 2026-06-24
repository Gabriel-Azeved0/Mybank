from repositories.categoria_repository import criar_categoria
from repositories.conta_corrente_repository import (
    criar_conta_recorrente,
    listar_contas_recorrentes_cliente,
    listar_contas_recorrentes_ativas,
    atualizar_conta_recorrente,
    desativar_conta_recorrente
)


cliente_id = 1

categoria_id = criar_categoria("Moradia Junho", "despesa")

conta_id = criar_conta_recorrente(
    cliente_id=cliente_id,
    categoria_id=categoria_id,
    nome="Aluguel",
    descricao="Conta recorrente mensal de aluguel",
    valor_estimado=1500,
    dia_vencimento=5,
    data_inicio="2026-06-01",
    ativa=True
)

print("Conta recorrente criada com ID:", conta_id)

print("\nContas recorrentes do cliente:")
for conta in listar_contas_recorrentes_cliente(cliente_id):
    print(conta)

linhas = atualizar_conta_recorrente(
    conta_id=conta_id,
    nome="Aluguel Residencial",
    descricao="Conta recorrente mensal de aluguel",
    valor_estimado=1550,
    dia_vencimento=5,
    data_inicio="2026-06-01",
    ativa=True
)

print("\nLinhas atualizadas:", linhas)

print("\nContas ativas:")
for conta in listar_contas_recorrentes_ativas(cliente_id):
    print(conta)

linhas = desativar_conta_recorrente(conta_id)

print("\nLinhas desativadas:", linhas)

print("\nContas recorrentes após desativar:")
for conta in listar_contas_recorrentes_cliente(cliente_id):
    print(conta)