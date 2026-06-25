# MyBank

O **MyBank** é uma aplicação web desenvolvida em Python para controle financeiro pessoal. O sistema permite cadastrar usuários, registrar receitas e despesas, organizar categorias, acompanhar metas financeiras, controlar parcelamentos, cadastrar contas recorrentes, planejar orçamentos mensais e visualizar relatórios.

## Tecnologias utilizadas

- Python
- Streamlit
- PostgreSQL
- psycopg2
- pandas
- plotly
- python-dotenv

## Funcionalidades principais

- Cadastro e login de cliente
- Criação automática das carteiras do cliente no momento do cadastro
- Cadastro, consulta, alteração e exclusão de categorias
- Cadastro, consulta, alteração e exclusão de movimentações manuais
- Cadastro e acompanhamento de metas financeiras
- Cadastro e projeção de parcelamentos
- Cadastro de contas recorrentes
- Cadastro e controle de orçamento mensal
- Relatórios de receitas x despesas
- Relatórios de gastos por categoria
- Comparação entre orçamento planejado e realizado
- Projeção de compromissos futuros

## Pré-requisitos

Antes de executar o projeto, é necessário ter instalado:

- Python 3.10 ou superior
- PostgreSQL, ou acesso a um banco PostgreSQL remoto
- Git

## Como executar o projeto

### 1. Clonar o repositório

```bash
git clone https://github.com/Gabriel-Azeved0/Mybank.git
```

### 2. Acessar a pasta do projeto

```bash
cd Mybank
```

### 3. Criar o ambiente virtual

```bash
python -m venv venv
```

### 4. Ativar o ambiente virtual

No Windows:

```bash
venv\Scripts\activate
```

No Linux ou macOS:

```bash
source venv/bin/activate
```

### 5. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 6. Configurar o banco de dados

Crie um arquivo chamado `.env` na raiz do projeto e configure os dados de conexão com o PostgreSQL.

Exemplo:

```env
DB_HOST=seu_host
DB_NAME=seu_banco
DB_USER=seu_usuario
DB_PASSWORD=sua_senha
DB_PORT=5432
```

> Atenção: o arquivo `.env` não deve ser enviado ao GitHub, pois contém dados sensíveis de conexão com o banco.

### 7. Criar as tabelas no banco

Antes de executar a aplicação, é necessário criar a estrutura do banco de dados no PostgreSQL.

O script de criação das tabelas está localizado em:

```text
database/schema.sql
```

Execute o script no banco configurado no arquivo `.env`.

Exemplo genérico usando `psql`:

```bash
psql -h seu_host -p sua_porta -U seu_usuario -d seu_banco -f database/schema.sql
```

No Windows PowerShell, caso o comando `psql` não esteja configurado no PATH, é possível usar o caminho completo do executável:

```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -h seu_host -p sua_porta -U seu_usuario -d seu_banco -f database\schema.sql
```

Caso o banco PostgreSQL remoto exija conexão com SSL, execute antes:

```powershell
$env:PGSSLMODE="require"
```

Depois rode o comando com o `psql`.

Também é possível executar o script diretamente por uma ferramenta gráfica, como DBeaver ou pgAdmin.

> Atenção: caso o bloco de `DROP TABLE` esteja descomentado no início do arquivo `database/schema.sql`, todas as tabelas existentes serão apagadas e recriadas. Use essa opção apenas quando desejar zerar o banco de dados.

### 8. Executar a aplicação

```bash
python -m streamlit run app.py
```

Após executar o comando, o Streamlit abrirá a aplicação no navegador.

## Estrutura básica do projeto

```text
Mybank/
├── app.py
├── requirements.txt
├── .gitignore
├── database/
│   ├── connection.py
│   └── schema.sql
└── repositories/
    ├── cliente_repository.py
    ├── categoria_repository.py
    ├── movimentacao_repository.py
    ├── meta_repository.py
    ├── parcelamento_repository.py
    ├── conta_recorrente_repository.py
    ├── orcamento_repository.py
    └── relatorio_repository.py
```

## Observações

O projeto utiliza conexão com banco de dados PostgreSQL. Para executar corretamente, é necessário configurar as variáveis de ambiente de acordo com o banco utilizado.

O arquivo `database/schema.sql` centraliza a criação da estrutura do banco. O bloco de limpeza com `DROP TABLE` deve permanecer comentado durante o uso normal da aplicação e só deve ser descomentado quando for necessário reinicializar completamente o banco.

Caso o executável do Streamlit esteja bloqueado no Windows, utilize:

```bash
python -m streamlit run app.py
```
