from repositories.carteira_repository import (
    buscar_saldos_cliente,
    atualizar_saldo_carteira
)

cliente_id = 1

saldos = buscar_saldos_cliente(cliente_id)
print("Saldos iniciais:", saldos)

atualizar_saldo_carteira("carteira_cliente", cliente_id, 100)

saldos = buscar_saldos_cliente(cliente_id)
print("Saldos após adicionar 100:", saldos)

atualizar_saldo_carteira("carteira_cliente", cliente_id, -50)

saldos = buscar_saldos_cliente(cliente_id)
print("Saldos após retirar 50:", saldos)