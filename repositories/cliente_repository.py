from database.connection import get_connection
import hashlib

def gerar_hash_senha(senha):
    return hashlib.sha256(senha.encode("utf-8")).hexdigest()

def registrar_cliente(nome, email, senha, telefone=None):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        if not nome or not nome.strip():
            raise ValueError("O nome do cliente é obrigatório.")

        if not email or not email.strip():
            raise ValueError("O e-mail do cliente é obrigatório.")

        if not senha or len(senha) < 6:
            raise ValueError("A senha deve ter pelo menos 6 caracteres.")

        senha_hash = gerar_hash_senha(senha)
        email_normalizado = email.strip().lower()

        # Verificar se o e-mail já está cadastrado
        cursor.execute(
            """
            SELECT id
            FROM cliente
            WHERE email = %s;
            """,
            (email_normalizado,)
        )

        cliente_existente = cursor.fetchone()

        if cliente_existente:
            raise ValueError("Este e-mail já está cadastrado. Tente fazer login ou use outro e-mail.")

        # 1. Criar cliente
        cursor.execute(
            """
            INSERT INTO cliente (
                nome,
                email,
                senha_hash,
                telefone
            )
            VALUES (%s, %s, %s, %s)
            RETURNING id;
            """,
            (
                nome.strip(),
                email_normalizado,
                senha_hash,
                telefone
            )
        )

        cliente_id = cursor.fetchone()[0]

        # 2. Criar carteira principal
        cursor.execute(
            """
            INSERT INTO carteira_cliente (
                cliente_id,
                nome,
                saldo
            )
            VALUES (%s, 'Carteira Principal', 0);
            """,
            (cliente_id,)
        )

        # 3. Criar carteira de metas
        cursor.execute(
            """
            INSERT INTO carteira_meta (
                cliente_id,
                nome,
                saldo
            )
            VALUES (%s, 'Carteira de Metas', 0);
            """,
            (cliente_id,)
        )

        # 4. Criar carteira de parcelamentos
        cursor.execute(
            """
            INSERT INTO carteira_parcelamento (
                cliente_id,
                nome,
                saldo
            )
            VALUES (%s, 'Carteira de Parcelamentos', 0);
            """,
            (cliente_id,)
        )

        categorias_padrao = [
            ("Salário", "receita"),
            ("Freelance", "receita"),
            ("Reembolso", "receita"),
            ("Outros recebimentos", "receita"),

            ("Mercado", "despesa"),
            ("Transporte", "despesa"),
            ("Moradia", "despesa"),
            ("Luz", "despesa"),
            ("Internet", "despesa"),
            ("Saúde", "despesa"),
            ("Educação", "despesa"),
            ("Lazer", "despesa"),
            ("Academia", "despesa"),
            ("Compras", "despesa"),
            ("Assinaturas", "despesa"),
            ("Outras despesas", "despesa"),
        ]

        for nome_categoria, tipo_categoria in categorias_padrao:
            cursor.execute(
                """
                INSERT INTO categoria (
                    cliente_id,
                    nome,
                    tipo
                )
                VALUES (%s, %s, %s);
                """,
                (
                    cliente_id,
                    nome_categoria,
                    tipo_categoria
                )
            )

        conn.commit()
        return cliente_id

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()

def autenticar_cliente(email, senha):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        senha_hash = gerar_hash_senha(senha)

        cursor.execute(
            """
            SELECT id, nome, email
            FROM cliente
            WHERE email = %s
              AND senha_hash = %s;
            """,
            (
                email.strip().lower(),
                senha_hash
            )
        )

        return cursor.fetchone()

    finally:
        cursor.close()
        conn.close()

def criar_cliente(nome, email, senha):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO cliente (nome, email, senha_hash)
            VALUES (%s, %s, %s)
            RETURNING id;
            """,
            (nome, email, senha)
        )

        cliente_id = cursor.fetchone()[0]

        cursor.execute(
            """
            INSERT INTO carteira_cliente (cliente_id)
            VALUES (%s);
            """,
            (cliente_id,)
        )

        cursor.execute(
            """
            INSERT INTO carteira_meta (cliente_id)
            VALUES (%s);
            """,
            (cliente_id,)
        )

        cursor.execute(
            """
            INSERT INTO carteira_parcelamento (cliente_id)
            VALUES (%s);
            """,
            (cliente_id,)
        )

        conn.commit()
        return cliente_id

    except Exception as error:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def buscar_cliente_por_email(email):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT id, nome, email, senha_hash
            FROM cliente
            WHERE email = %s;
            """,
            (email,)
        )

        return cursor.fetchone()

    finally:
        cursor.close()
        conn.close()

def buscar_cliente_por_id(cliente_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT id, nome, email, telefone
            FROM cliente
            WHERE id = %s
        """, (cliente_id,))

        return cursor.fetchone()

    except Exception as erro:
        print("Erro ao buscar cliente por ID:", erro)
        return None

    finally:
        cursor.close()
        conn.close()