"""
from repositories.categoria_repository import criar_categoria, listar_categorias

categoria = criar_categoria(
    nome = "Mercado",
    tipo = "despesa"
)

categorias = listar_categorias
for categoria in categorias:
    print(categoria)"""

from repositories.categoria_repository import (
    criar_categoria,
    listar_categorias,
    atualizar_categoria,
    excluir_categoria
)

"""
categoria_id = criar_categoria("Salário", "receita")
print("Categoria criada com ID:", categoria_id)

categorias = listar_categorias()
print("Categorias:")
for categoria in categorias:
    print(categoria)

linhas_atualizadas = atualizar_categoria(categoria_id, "Salário Mensal", "receita")
print("Linhas atualizadas:", linhas_atualizadas)

categorias = listar_categorias()
print("Categorias após atualização:")
for categoria in categorias:
    print(categoria)

linhas_excluidas = excluir_categoria(categoria_id)
print("Linhas excluídas:", linhas_excluidas)
"""
categoria_1 = criar_categoria("Mercado", "despesa")
print("Categoria 1 criada:", categoria_1)

categoria_2 = criar_categoria("Mercado", "despesa")
print("Categoria 2 criada:", categoria_2)