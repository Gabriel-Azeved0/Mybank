from repositories.cliente_repository import criar_cliente, buscar_cliente_por_email

cliente_id = criar_cliente(
    nome="Gabriel Teste",
    email="gabriel.teste@email.com",
    senha="123456"
)

print("Cliente criado com ID:", cliente_id)

cliente = buscar_cliente_por_email("gabriel.teste@email.com")
print("Cliente encontrado:", cliente)