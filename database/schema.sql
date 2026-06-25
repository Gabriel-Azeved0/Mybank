-- ATENÇÃO: BLOCO DE RESET COMPLETO DO BANCO
-- Use somente quando quiser apagar TODAS as tabelas e recriar do zero.
-- No DBeaver, selecione apenas este bloco, remova os comentários "--"
-- das linhas DROP TABLE e execute antes dos CREATE TABLE.
--
 DROP TABLE IF EXISTS movimentacao CASCADE;
 DROP TABLE IF EXISTS orcamento_mensal CASCADE;
 DROP TABLE IF EXISTS conta_recorrente CASCADE;
 DROP TABLE IF EXISTS parcelamento CASCADE;
 DROP TABLE IF EXISTS meta CASCADE;
 DROP TABLE IF EXISTS carteira_parcelamento CASCADE;
 DROP TABLE IF EXISTS carteira_meta CASCADE;
 DROP TABLE IF EXISTS carteira_cliente CASCADE;
 DROP TABLE IF EXISTS categoria CASCADE;
 DROP TABLE IF EXISTS cliente CASCADE;
-- ==========================================================

BEGIN;

-- ==========================================================
-- TABELA: cliente
-- ==========================================================
CREATE TABLE cliente (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    senha_hash VARCHAR(255) NOT NULL,
    telefone VARCHAR(20),
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ==========================================================
-- TABELA: categoria
-- Cada cliente pode ter suas próprias categorias.
-- O mesmo nome/tipo pode existir para clientes diferentes.
-- ==========================================================
CREATE TABLE categoria (
    id SERIAL PRIMARY KEY,
    cliente_id INTEGER NOT NULL,
    nome VARCHAR(100) NOT NULL,
    tipo VARCHAR(20) NOT NULL,

    CONSTRAINT fk_categoria_cliente
        FOREIGN KEY (cliente_id)
        REFERENCES cliente(id)
        ON DELETE CASCADE,

    CONSTRAINT chk_tipo_categoria
        CHECK (tipo IN ('receita', 'despesa')),

    CONSTRAINT uk_categoria_cliente_nome_tipo
        UNIQUE (cliente_id, nome, tipo)
);

-- ==========================================================
-- TABELAS DE CARTEIRAS
-- Cada cliente possui uma carteira principal, uma de metas
-- e uma de parcelamentos.
-- ==========================================================
CREATE TABLE carteira_cliente (
    id SERIAL PRIMARY KEY,
    cliente_id INTEGER NOT NULL UNIQUE,
    nome VARCHAR(100) DEFAULT 'Carteira Principal',
    saldo NUMERIC(12,2) DEFAULT 0,

    CONSTRAINT fk_carteira_cliente_cliente
        FOREIGN KEY (cliente_id)
        REFERENCES cliente(id)
        ON DELETE CASCADE
);

CREATE TABLE carteira_meta (
    id SERIAL PRIMARY KEY,
    cliente_id INTEGER NOT NULL UNIQUE,
    nome VARCHAR(100) DEFAULT 'Carteira de Metas',
    saldo NUMERIC(12,2) DEFAULT 0,

    CONSTRAINT fk_carteira_meta_cliente
        FOREIGN KEY (cliente_id)
        REFERENCES cliente(id)
        ON DELETE CASCADE
);

CREATE TABLE carteira_parcelamento (
    id SERIAL PRIMARY KEY,
    cliente_id INTEGER NOT NULL UNIQUE,
    nome VARCHAR(100) DEFAULT 'Carteira de Parcelamentos',
    saldo NUMERIC(12,2) DEFAULT 0,

    CONSTRAINT fk_carteira_parcelamento_cliente
        FOREIGN KEY (cliente_id)
        REFERENCES cliente(id)
        ON DELETE CASCADE
);

-- ==========================================================
-- TABELA: meta
-- Guarda objetivos financeiros do cliente.
-- ==========================================================
CREATE TABLE meta (
    id SERIAL PRIMARY KEY,
    cliente_id INTEGER NOT NULL,
    nome VARCHAR(100) NOT NULL,
    descricao TEXT,
    valor_alvo NUMERIC(12,2) NOT NULL,
    valor_atual NUMERIC(12,2) DEFAULT 0,
    data_inicio DATE,
    data_fim DATE,
    recorrencia BOOLEAN DEFAULT FALSE,

    CONSTRAINT fk_meta_cliente
        FOREIGN KEY (cliente_id)
        REFERENCES cliente(id)
        ON DELETE CASCADE,

    CONSTRAINT chk_meta_valor_alvo_positivo
        CHECK (valor_alvo > 0),

    CONSTRAINT chk_meta_valor_atual_nao_negativo
        CHECK (valor_atual >= 0)
);

-- ==========================================================
-- TABELA: parcelamento
-- Guarda o cabeçalho da compra parcelada.
-- As parcelas individuais são registradas em movimentacao.
-- ==========================================================
CREATE TABLE parcelamento (
    id SERIAL PRIMARY KEY,
    cliente_id INTEGER NOT NULL,
    nome VARCHAR(100) NOT NULL,
    descricao TEXT,
    valor_total NUMERIC(12,2) NOT NULL,
    qtd_parcelas INTEGER NOT NULL,
    valor_parcela NUMERIC(12,2) NOT NULL,
    data_inicio DATE,
    recorrencia BOOLEAN DEFAULT FALSE,

    CONSTRAINT fk_parcelamento_cliente
        FOREIGN KEY (cliente_id)
        REFERENCES cliente(id)
        ON DELETE CASCADE,

    CONSTRAINT chk_parcelamento_valor_total_positivo
        CHECK (valor_total > 0),

    CONSTRAINT chk_parcelamento_qtd_parcelas_positiva
        CHECK (qtd_parcelas > 0),

    CONSTRAINT chk_parcelamento_valor_parcela_positivo
        CHECK (valor_parcela > 0)
);

-- ==========================================================
-- TABELA: movimentacao
-- Registra receitas, despesas, aportes/retiradas de metas
-- e parcelas geradas por parcelamentos.
-- Regra central: cada movimentação pertence a exatamente uma carteira.
-- ==========================================================
CREATE TABLE movimentacao (
    id SERIAL PRIMARY KEY,

    cliente_id INTEGER NOT NULL,
    categoria_id INTEGER,
    meta_id INTEGER,
    parcelamento_id INTEGER,

    carteira_cliente_id INTEGER,
    carteira_meta_id INTEGER,
    carteira_parcelamento_id INTEGER,

    valor NUMERIC(12,2) NOT NULL,

    tipo VARCHAR(30) NOT NULL,

    nome VARCHAR(100),
    referencia VARCHAR(100),
    data_movimentacao DATE NOT NULL,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_movimentacao_cliente
        FOREIGN KEY (cliente_id)
        REFERENCES cliente(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_movimentacao_categoria
        FOREIGN KEY (categoria_id)
        REFERENCES categoria(id),

    CONSTRAINT fk_movimentacao_meta
        FOREIGN KEY (meta_id)
        REFERENCES meta(id),

    CONSTRAINT fk_movimentacao_parcelamento
        FOREIGN KEY (parcelamento_id)
        REFERENCES parcelamento(id),

    CONSTRAINT fk_movimentacao_carteira_cliente
        FOREIGN KEY (carteira_cliente_id)
        REFERENCES carteira_cliente(id),

    CONSTRAINT fk_movimentacao_carteira_meta
        FOREIGN KEY (carteira_meta_id)
        REFERENCES carteira_meta(id),

    CONSTRAINT fk_movimentacao_carteira_parcelamento
        FOREIGN KEY (carteira_parcelamento_id)
        REFERENCES carteira_parcelamento(id),

    CONSTRAINT chk_movimentacao_valor_positivo
        CHECK (valor > 0),

    CONSTRAINT chk_movimentacao_tipo
        CHECK (tipo IN (
            'receita',
            'despesa',
            'aporte_meta',
            'retirada_meta',
            'parcela'
        )),

    CONSTRAINT chk_apenas_uma_carteira
        CHECK (
            (
                (carteira_cliente_id IS NOT NULL)::INTEGER +
                (carteira_meta_id IS NOT NULL)::INTEGER +
                (carteira_parcelamento_id IS NOT NULL)::INTEGER
            ) = 1
        )
);

-- ==========================================================
-- TABELA: conta_recorrente
-- Guarda despesas recorrentes previstas.
-- ==========================================================
CREATE TABLE conta_recorrente (
    id SERIAL PRIMARY KEY,
    cliente_id INTEGER NOT NULL,
    categoria_id INTEGER,
    nome VARCHAR(100) NOT NULL,
    descricao TEXT,
    valor_estimado NUMERIC(12,2) NOT NULL,
    dia_vencimento INTEGER NOT NULL,
    data_inicio DATE,
    data_fim DATE,
    ativa BOOLEAN DEFAULT TRUE,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_conta_recorrente_cliente
        FOREIGN KEY (cliente_id)
        REFERENCES cliente(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_conta_recorrente_categoria
        FOREIGN KEY (categoria_id)
        REFERENCES categoria(id),

    CONSTRAINT chk_conta_recorrente_valor_estimado_positivo
        CHECK (valor_estimado > 0),

    CONSTRAINT chk_conta_recorrente_dia_vencimento
        CHECK (dia_vencimento BETWEEN 1 AND 31)
);

-- ==========================================================
-- TABELA: orcamento_mensal
-- Guarda o valor planejado por categoria, mês e ano.
-- ==========================================================
CREATE TABLE orcamento_mensal (
    id SERIAL PRIMARY KEY,
    cliente_id INTEGER NOT NULL,
    categoria_id INTEGER NOT NULL,
    mes INTEGER NOT NULL,
    ano INTEGER NOT NULL,
    valor_planejado NUMERIC(12,2) NOT NULL,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_orcamento_cliente
        FOREIGN KEY (cliente_id)
        REFERENCES cliente(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_orcamento_categoria
        FOREIGN KEY (categoria_id)
        REFERENCES categoria(id),

    CONSTRAINT chk_orcamento_mes
        CHECK (mes BETWEEN 1 AND 12),

    CONSTRAINT chk_orcamento_ano
        CHECK (ano >= 2000),

    CONSTRAINT chk_orcamento_valor_planejado_nao_negativo
        CHECK (valor_planejado >= 0),

    CONSTRAINT uk_orcamento_cliente_categoria_mes_ano
        UNIQUE (cliente_id, categoria_id, mes, ano)
);

COMMIT;
