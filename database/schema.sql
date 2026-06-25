CREATE TABLE cliente (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    senha_hash VARCHAR(255) NOT NULL,
    telefone VARCHAR(20),
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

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
        ON DELETE CASCADE
);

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
        ON DELETE CASCADE
);

CREATE TABLE movimentacao (
    id SERIAL PRIMARY KEY,

    cliente_id INTEGER NOT NULL,
    categoria_id INTEGER,
    meta_id INTEGER,
    parcelamento_id INTEGER,

    carteira_cliente_id INTEGER,
    carteira_meta_id INTEGER,
    carteira_parcelamento_id INTEGER,

    valor NUMERIC(12,2) NOT NULL CHECK (valor > 0),

    tipo VARCHAR(30) NOT NULL CHECK (
        tipo IN (
            'receita',
            'despesa',
            'aporte_meta',
            'retirada_meta',
            'parcela'
        )
    ),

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

    CONSTRAINT chk_apenas_uma_carteira
        CHECK (
            (
                (carteira_cliente_id IS NOT NULL)::INTEGER +
                (carteira_meta_id IS NOT NULL)::INTEGER +
                (carteira_parcelamento_id IS NOT NULL)::INTEGER
            ) = 1
        )
);

ALTER TABLE categoria
ADD CONSTRAINT uk_categoria_nome_tipo
UNIQUE(nome, tipo);

CREATE TABLE conta_recorrente (
    id SERIAL PRIMARY KEY,
    cliente_id INTEGER NOT NULL,
    categoria_id INTEGER,
    nome VARCHAR(100) NOT NULL,
    descricao TEXT,
    valor_estimado NUMERIC(12,2) NOT NULL CHECK (valor_estimado > 0),
    dia_vencimento INTEGER NOT NULL CHECK (dia_vencimento BETWEEN 1 AND 31),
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
        REFERENCES categoria(id)
);

CREATE TABLE orcamento_mensal (
    id SERIAL PRIMARY KEY,
    cliente_id INTEGER NOT NULL,
    categoria_id INTEGER NOT NULL,
    mes INTEGER NOT NULL CHECK (mes BETWEEN 1 AND 12),
    ano INTEGER NOT NULL CHECK (ano >= 2000),
    valor_planejado NUMERIC(12,2) NOT NULL CHECK (valor_planejado >= 0),
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_orcamento_cliente
        FOREIGN KEY (cliente_id)
        REFERENCES cliente(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_orcamento_categoria
        FOREIGN KEY (categoria_id)
        REFERENCES categoria(id),

    CONSTRAINT uk_orcamento_cliente_categoria_mes_ano
        UNIQUE (cliente_id, categoria_id, mes, ano)
);