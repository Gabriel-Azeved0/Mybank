from repositories.cliente_repository import registrar_cliente, autenticar_cliente


try:
    cliente_id = registrar_cliente(
        nome="Cliente Teste Limpo",
        email="cliente.limpo@email.com",
        senha="123456",
        telefone="27999999999"
    )

    print("Cliente criado com ID:", cliente_id)

    cliente = autenticar_cliente(
        email="cliente.limpo@email.com",
        senha="123456"
    )

    print("Cliente autenticado:", cliente)

except Exception as erro:
    print("Erro:", erro)