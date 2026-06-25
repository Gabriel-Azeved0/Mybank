import streamlit as st
import pandas as pd
import math
from datetime import date
import plotly.express as px

from repositories.categoria_repository import listar_categorias_por_tipo, criar_categoria, listar_categorias, atualizar_categoria, excluir_categoria, listar_movimentacoes_por_categoria
from repositories.movimentacao_repository import inserir_movimentacao_manual, listar_movimentacoes, excluir_movimentacao_manual, atualizar_movimentacao_manual
from repositories.cliente_repository import buscar_cliente_por_id, registrar_cliente, autenticar_cliente
from repositories.carteira_repository import buscar_saldos_cliente
from repositories.meta_repository import criar_meta, listar_metas_cliente, aportar_valor_meta, retirar_valor_meta
from repositories.parcelamento_repository import criar_parcelamento, listar_parcelamentos_cliente, listar_projecao_parcelas_cliente, adicionar_meses
from repositories.conta_corrente_repository import criar_conta_recorrente, listar_contas_recorrentes_ativas, listar_contas_recorrentes_cliente, atualizar_conta_recorrente, desativar_conta_recorrente, excluir_conta_recorrente
from repositories.orcamento_repository import criar_orcamento, listar_orcamentos_cliente, buscar_orcamento_por_categoria_mes, atualizar_orcamento, excluir_orcamento
from repositories.relatorio_repository import receitas_despesas_por_mes, gastos_por_categoria, planejado_vs_real, projecao_parcelas_futuras, total_contas_recorrentes_ativas


# =========================
# CONFIGURAÇÃO DA PÁGINA
# =========================

st.set_page_config(
    page_title="MyBank",
    page_icon="💰",
    layout="wide"
)

# =========================
# CONTROLE DE SESSÃO
# =========================

if "logado" not in st.session_state:
    st.session_state["logado"] = False

if "cliente_id" not in st.session_state:
    st.session_state["cliente_id"] = None

if "cliente_nome" not in st.session_state:
    st.session_state["cliente_nome"] = None

# =========================
# FUNÇÕES AUXILIARES
# =========================

def formatar_moeda(valor):
    if valor is None:
        valor = 0

    return f"R$ {float(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def carregar_cliente():
    return buscar_cliente_por_id(cliente_id)

def carregar_saldos():
    return buscar_saldos_cliente(cliente_id)

def carregar_movimentacoes():
    return listar_movimentacoes(cliente_id)

def carregar_cliente():
    return buscar_cliente_por_id(cliente_id)

def carregar_saldos():
    return buscar_saldos_cliente(cliente_id)

def carregar_movimentacoes():
    return listar_movimentacoes(cliente_id)

def carregar_metas():
    return listar_metas_cliente(cliente_id)

def carregar_parcelamentos():
    return listar_parcelamentos_cliente(cliente_id)

def carregar_projecao_parcelas():
    return listar_projecao_parcelas_cliente(cliente_id)

def carregar_contas_recorrentes():
    return listar_contas_recorrentes_cliente(cliente_id)

def carregar_contas_recorrentes_ativas():
    return listar_contas_recorrentes_ativas(cliente_id)

def carregar_orcamentos():
    return listar_orcamentos_cliente(cliente_id)

def carregar_categorias():
    return listar_categorias(cliente_id)

def carregar_receitas_despesas_por_mes(ano):
    return receitas_despesas_por_mes(cliente_id, ano)

def carregar_gastos_por_categoria(mes, ano):
    return gastos_por_categoria(cliente_id, mes, ano)

def carregar_planejado_vs_real(mes, ano):
    return planejado_vs_real(cliente_id, mes, ano)

def carregar_projecao_parcelas_futuras():
    return projecao_parcelas_futuras(cliente_id)

def carregar_total_contas_recorrentes_ativas():
    return total_contas_recorrentes_ativas(cliente_id)

def calcular_meses_restantes(data_fim):
    hoje = date.today()

    if data_fim is None:
        return None

    dias_restantes = (data_fim - hoje).days

    if dias_restantes <= 0:
        return 0

    return max(1, math.ceil(dias_restantes / 30))

# =========================
# LOGIN / CADASTRO
# =========================

if not st.session_state["logado"]:
    st.title("MyBank")
    st.caption("Sistema de controle de gastos pessoais")

    aba_login, aba_cadastro = st.tabs(["Login", "Cadastro"])

    with aba_login:
        st.subheader("Entrar na conta")

        with st.form("form_login"):
            email_login = st.text_input(
                "E-mail",
                placeholder="seuemail@email.com"
            )

            senha_login = st.text_input(
                "Senha",
                type="password"
            )

            botao_login = st.form_submit_button("Entrar")

            if botao_login:
                if not email_login.strip():
                    st.error("Informe o e-mail.")

                elif not senha_login:
                    st.error("Informe a senha.")

                else:
                    try:
                        cliente = autenticar_cliente(
                            email=email_login,
                            senha=senha_login
                        )

                        if cliente:
                            st.session_state["logado"] = True
                            st.session_state["cliente_id"] = cliente[0]
                            st.session_state["cliente_nome"] = cliente[1]

                            st.success("Login realizado com sucesso.")
                            st.rerun()

                        else:
                            st.error("E-mail ou senha inválidos.")

                    except Exception:
                        st.error("Erro inesperado ao realizar login. Tente novamente.")

    with aba_cadastro:
        st.subheader("Criar nova conta")

        with st.form("form_cadastro"):
            nome_cadastro = st.text_input(
                "Nome completo",
                placeholder="Ex: Gabriel Azevedo"
            )

            email_cadastro = st.text_input(
                "E-mail",
                placeholder="seuemail@email.com"
            )

            telefone_cadastro = st.text_input(
                "Telefone",
                placeholder="Ex: 27999999999"
            )

            senha_cadastro = st.text_input(
                "Senha",
                type="password"
            )

            confirmar_senha = st.text_input(
                "Confirmar senha",
                type="password"
            )

            botao_cadastrar = st.form_submit_button("Cadastrar")

            if botao_cadastrar:
                if not nome_cadastro.strip():
                    st.error("Informe o nome.")

                elif not email_cadastro.strip():
                    st.error("Informe o e-mail.")

                elif not senha_cadastro:
                    st.error("Informe a senha.")

                elif len(senha_cadastro) < 6:
                    st.error("A senha deve ter pelo menos 6 caracteres.")

                elif senha_cadastro != confirmar_senha:
                    st.error("As senhas não conferem.")

                else:
                    try:
                        novo_cliente_id = registrar_cliente(
                            nome=nome_cadastro,
                            email=email_cadastro,
                            senha=senha_cadastro,
                            telefone=telefone_cadastro
                        )

                        st.session_state["logado"] = True
                        st.session_state["cliente_id"] = novo_cliente_id
                        st.session_state["cliente_nome"] = nome_cadastro

                        st.success("Cadastro realizado com sucesso.")
                        st.rerun()

                    except Exception as erro:
                        st.error(
                            "Erro ao cadastrar cliente. Verifique se este e-mail já está cadastrado."
                        )
                        st.exception(erro)

    st.stop()

cliente_id = st.session_state["cliente_id"]

# =========================
# MENU LATERAL
# =========================

st.sidebar.title("💰 MyBank")

pagina = st.sidebar.radio(
    "Menu",
    [
        "Home",
        "Movimentações",
        "Categorias",
        "Metas",
        "Parcelamentos",
        "Contas recorrentes",
        "Orçamento mensal",
        "Relatórios"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Usuário logado")
st.sidebar.write(st.session_state["cliente_nome"])
st.sidebar.caption(f"cliente_id = {cliente_id}")

if st.sidebar.button("Sair"):
    st.session_state["logado"] = False
    st.session_state["cliente_id"] = None
    st.session_state["cliente_nome"] = None
    st.rerun()


# =========================
# HOME
# =========================

if pagina == "Home":
    st.title("Dashboard MyBank")
    st.caption("Resumo geral da sua vida financeira")

    cliente = carregar_cliente()

    if cliente is None:
        st.error("Cliente não encontrado. Verifique se existe um cliente com ID 1 no banco.")
        st.stop()

    nome_cliente = cliente[1]

    st.subheader(f"Olá, {nome_cliente} 👋")

    st.divider()

    try:
        saldos = carregar_saldos()

        if saldos:
            saldo_livre = saldos[0]
            saldo_metas = saldos[1]
            saldo_parcelamentos = saldos[2]
        else:
            saldo_livre = 0
            saldo_metas = 0
            saldo_parcelamentos = 0

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                label="Saldo livre",
                value=formatar_moeda(saldo_livre)
            )

        with col2:
            st.metric(
                label="Saldo em metas",
                value=formatar_moeda(saldo_metas)
            )

        with col3:
            st.metric(
                label="Saldo em parcelamentos",
                value=formatar_moeda(saldo_parcelamentos)
            )

    except Exception as erro:
        st.error("Erro ao carregar os saldos.")
        st.exception(erro)

    st.divider()

    st.subheader("Últimas movimentações")

    try:
        movimentacoes = carregar_movimentacoes()

        if movimentacoes:
            df = pd.DataFrame(
                movimentacoes,
                columns=[
                    "ID",
                    "Nome",
                    "Tipo",
                    "Valor",
                    "Data",
                    "Categoria"
                ]
            )

          
            df["Valor"] = df["Valor"].apply(formatar_moeda)
            df["Categoria"] = df["Categoria"].fillna("-")

            tipos_formatados = {
                "receita": "Receita",
                "despesa": "Despesa",
                "aporte_meta": "Aporte em meta",
                "retirada_meta": "Retirada de meta",
                "parcela": "Parcela"
            }

            df["Tipo"] = df["Tipo"].map(tipos_formatados).fillna(df["Tipo"])


            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Nenhuma movimentação encontrada ainda.")

    except Exception as erro:
        st.error("Erro ao carregar movimentações.")
        st.exception(erro)

# =========================
# MOVIMENTAÇÕES
# =========================

elif pagina == "Movimentações":
    st.title("Movimentações")
    st.caption("Cadastro e consulta de receitas e despesas manuais")

    st.divider()

    st.subheader("Nova movimentação")

    tipo = st.selectbox(
        "Tipo da movimentação",
        ["receita", "despesa"],
        format_func=lambda x: "Receita" if x == "receita" else "Despesa"
    )

    categorias = listar_categorias_por_tipo(cliente_id, tipo)

    with st.form("form_nova_movimentacao"):
        col1, col2 = st.columns(2)

        with col1:
            nome = st.text_input(
                "Nome da movimentação",
                placeholder="Ex: Salário, Mercado, Farmácia..."
            )

            valor = st.number_input(
                "Valor",
                min_value=0.01,
                step=10.00,
                format="%.2f"
            )

        with col2:
            data_movimentacao = st.date_input(
                "Data da movimentação",
                value=date.today()
            )

            if categorias:
                opcoes_categorias = {
                    categoria[1]: categoria[0]
                    for categoria in categorias
                }

                categoria_nome = st.selectbox(
                    "Categoria",
                    list(opcoes_categorias.keys())
                )

                categoria_id = opcoes_categorias[categoria_nome]

            else:
                categoria_id = None
                st.warning(f"Nenhuma categoria do tipo {tipo} encontrada.")

        botao_salvar = st.form_submit_button("Salvar movimentação")

        if botao_salvar:
            if not nome.strip():
                st.error("Informe o nome da movimentação.")

            elif categoria_id is None:
                st.error("Cadastre uma categoria antes de salvar a movimentação.")

            else:
                try:
                    inserir_movimentacao_manual(
                        cliente_id,
                        categoria_id,
                        valor,
                        tipo,
                        nome,
                        data_movimentacao
                    )

                    st.success("Movimentação cadastrada com sucesso.")
                    st.rerun()

                except Exception as erro:
                    st.error("Erro ao cadastrar movimentação.")
                    st.exception(erro)

    st.divider()

    st.subheader("Movimentações cadastradas")

    try:
        movimentacoes = carregar_movimentacoes()

        if movimentacoes:
            df = pd.DataFrame(
                movimentacoes,
                columns=[
                    "ID",
                    "Nome",
                    "Tipo",
                    "Valor",
                    "Data",
                    "Categoria"
                ]
            )

            df["Valor"] = df["Valor"].apply(formatar_moeda)
            df["Categoria"] = df["Categoria"].fillna("-")

            tipos_formatados = {
                "receita": "Receita",
                "despesa": "Despesa",
                "aporte_meta": "Aporte em meta",
                "retirada_meta": "Retirada de meta",
                "parcela": "Parcela"
            }

            df["Tipo"] = df["Tipo"].map(tipos_formatados).fillna(df["Tipo"])

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("Nenhuma movimentação cadastrada ainda.")

    except Exception as erro:
        st.error("Erro ao carregar movimentações.")
        st.exception(erro)

    st.divider()
    st.subheader("Alterar ou excluir movimentação manual")

    movimentacoes = carregar_movimentacoes()

    movimentacoes_manuais = [
        mov for mov in movimentacoes
        if mov[2] in ("receita", "despesa")
    ]

    if not movimentacoes_manuais:
        st.info("Nenhuma receita ou despesa manual encontrada para alterar ou excluir.")

    else:
        opcoes_movimentacao = {
            f"{mov[0]} - {mov[1]} | {mov[2]} | {formatar_moeda(mov[3])} | {mov[4]}": mov
            for mov in movimentacoes_manuais
        }

        movimentacao_label = st.selectbox(
            "Selecione a movimentação",
            list(opcoes_movimentacao.keys())
        )

        movimentacao_selecionada = opcoes_movimentacao[movimentacao_label]

        mov_id = movimentacao_selecionada[0]
        mov_nome = movimentacao_selecionada[1]
        mov_tipo = movimentacao_selecionada[2]
        mov_valor = movimentacao_selecionada[3]
        mov_data = movimentacao_selecionada[4]
        mov_categoria_nome = movimentacao_selecionada[5]

        aba_editar, aba_excluir = st.tabs(["Alterar", "Excluir"])

        with aba_editar:
            st.caption("A alteração recalcula automaticamente o saldo da carteira principal.")

            tipo_editado = st.radio(
                "Tipo",
                ["receita", "despesa"],
                index=0 if mov_tipo == "receita" else 1,
                horizontal=True,
                key=f"tipo_editado_{mov_id}"
            )

            categorias_tipo = listar_categorias_por_tipo(cliente_id, tipo_editado)

            if not categorias_tipo:
                st.warning("Cadastre uma categoria para este tipo antes de alterar a movimentação.")

            else:
                nomes_categorias = [cat[1] for cat in categorias_tipo]

                try:
                    index_categoria_atual = nomes_categorias.index(mov_categoria_nome)
                except ValueError:
                    index_categoria_atual = 0

                categoria_editada_nome = st.selectbox(
                    "Categoria",
                    nomes_categorias,
                    index=index_categoria_atual,
                    key=f"categoria_editada_{mov_id}"
                )

                categoria_editada_id = next(
                    cat[0] for cat in categorias_tipo
                    if cat[1] == categoria_editada_nome
                )

                with st.form(f"form_editar_movimentacao_{mov_id}"):
                    novo_nome = st.text_input(
                        "Nome",
                        value=mov_nome
                    )

                    novo_valor = st.number_input(
                        "Valor",
                        min_value=0.01,
                        step=10.00,
                        value=float(mov_valor)
                    )

                    nova_data = st.date_input(
                        "Data",
                        value=mov_data
                    )

                    confirmar_edicao = st.form_submit_button("Salvar alteração")

                    if confirmar_edicao:
                        try:
                            atualizar_movimentacao_manual(
                                cliente_id=cliente_id,
                                movimentacao_id=mov_id,
                                categoria_id=categoria_editada_id,
                                valor=novo_valor,
                                tipo=tipo_editado,
                                nome=novo_nome,
                                data_movimentacao=nova_data
                            )

                            st.success("Movimentação alterada com sucesso.")
                            st.rerun()

                        except ValueError as erro:
                            st.error(str(erro))

                        except Exception:
                            st.error("Erro inesperado ao alterar movimentação.")

        with aba_excluir:
            st.warning(
                "Ao excluir esta movimentação, o saldo da carteira principal será recalculado."
            )

            st.write("Movimentação selecionada:")
            st.write(f"**Nome:** {mov_nome}")
            st.write(f"**Tipo:** {mov_tipo}")
            st.write(f"**Valor:** {formatar_moeda(mov_valor)}")
            st.write(f"**Data:** {mov_data}")
            st.write(f"**Categoria:** {mov_categoria_nome}")

            confirmar_exclusao = st.checkbox(
                "Confirmo que desejo excluir esta movimentação",
                key=f"confirmar_exclusao_mov_{mov_id}"
            )

            if st.button("Excluir movimentação", key=f"btn_excluir_mov_{mov_id}"):
                if not confirmar_exclusao:
                    st.error("Marque a confirmação antes de excluir.")

                else:
                    try:
                        excluir_movimentacao_manual(
                            cliente_id=cliente_id,
                            movimentacao_id=mov_id
                        )

                        st.success("Movimentação excluída com sucesso.")
                        st.rerun()

                    except ValueError as erro:
                        st.error(str(erro))

                    except Exception:
                        st.error("Erro inesperado ao excluir movimentação.")

    

# =========================
# METAS
# =========================

elif pagina == "Metas":
    st.title("Metas")
    st.caption("Planejamento e reserva de valores para objetivos financeiros")

    st.divider()

    # =========================
    # RESUMO DAS CARTEIRAS
    # =========================

    try:
        saldos = carregar_saldos()

        if saldos:
            saldo_livre = saldos[0]
            saldo_metas = saldos[1]
        else:
            saldo_livre = 0
            saldo_metas = 0

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                label="Saldo livre disponível",
                value=formatar_moeda(saldo_livre)
            )

        with col2:
            st.metric(
                label="Total reservado em metas",
                value=formatar_moeda(saldo_metas)
            )

    except Exception as erro:
        st.error("Erro ao carregar resumo de saldos.")
        st.exception(erro)

    st.divider()

    # =========================
    # CRIAR NOVA META
    # =========================

    st.subheader("Nova meta")

    st.caption(
        "Metas livres permitem aportes quando quiser. "
        "Metas recorrentes exigem uma data final e mostram uma sugestão de aporte mensal."
    )

    # Campos fora do form para atualizar a prévia em tempo real
    valor_alvo = st.number_input(
        "Valor alvo",
        min_value=0.01,
        step=100.00,
        format="%.2f",
        key="valor_alvo_meta"
    )

    recorrencia = st.checkbox(
        "Esta meta será recorrente?",
        key="recorrencia_meta"
    )

    data_inicio = date.today()
    data_fim = None
    meses_restantes = None
    aporte_mensal_sugerido = None

    st.info(f"Data de início considerada: {data_inicio.strftime('%d/%m/%Y')}")

    if recorrencia:
        data_fim = st.date_input(
            "Data final da meta",
            value=date.today(),
            key="data_fim_meta"
        )

        meses_restantes = calcular_meses_restantes(data_fim)

        if meses_restantes == 0:
            st.warning("A data final precisa ser maior que a data de hoje.")
        else:
            aporte_mensal_sugerido = valor_alvo / meses_restantes

            st.metric(
                label="Aporte mensal sugerido",
                value=formatar_moeda(aporte_mensal_sugerido)
            )

            st.caption(
                f"Prazo aproximado: {meses_restantes} mês(es). "
                "Esse valor é apenas uma sugestão; o aporte real continuará manual."
            )
    else:
        st.info(
            "Meta livre: sem data final e sem aporte mensal sugerido. "
            "Você poderá aportar ou retirar valores quando quiser."
        )

    with st.form("form_nova_meta"):
        nome_meta = st.text_input(
            "Nome da meta",
            placeholder="Ex: Reserva de emergência, Viagem, Notebook..."
        )

        descricao_meta = st.text_area(
            "Descrição",
            placeholder="Descreva o objetivo da meta..."
        )

        botao_criar_meta = st.form_submit_button("Criar meta")

        if botao_criar_meta:
            if not nome_meta.strip():
                st.error("Informe o nome da meta.")

            elif valor_alvo <= 0:
                st.error("O valor alvo deve ser maior que zero.")

            elif recorrencia and data_fim <= date.today():
                st.error("Para meta recorrente, a data final deve ser maior que hoje.")

            else:
                try:
                    criar_meta(
                        cliente_id=cliente_id,
                        nome=nome_meta,
                        descricao=descricao_meta,
                        valor_alvo=valor_alvo,
                        data_inicio=data_inicio,
                        data_fim=data_fim if recorrencia else None,
                        recorrencia=recorrencia
                    )

                    st.success("Meta criada com sucesso.")
                    st.rerun()

                except Exception as erro:
                    st.error("Erro ao criar meta.")
                    st.exception(erro)

    # =========================
    # LISTAGEM DE METAS
    # =========================

    st.subheader("Metas cadastradas")

    try:
        metas = carregar_metas()

        if metas:
            dados_metas = []

            for meta in metas:
                (
                    meta_id,
                    nome,
                    descricao,
                    valor_alvo,
                    valor_atual,
                    data_inicio,
                    data_fim,
                    recorrencia
                ) = meta

                valor_alvo_float = float(valor_alvo)
                valor_atual_float = float(valor_atual)

                if valor_alvo_float > 0:
                    progresso = (valor_atual_float / valor_alvo_float) * 100
                else:
                    progresso = 0

                meses_restantes = calcular_meses_restantes(data_fim)

                valor_restante = valor_alvo_float - valor_atual_float

                if recorrencia and data_fim and meses_restantes and meses_restantes > 0:
                    aporte_sugerido = valor_restante / meses_restantes
                else:
                    aporte_sugerido = None

                if valor_atual_float >= valor_alvo_float:
                    status_meta = "Concluída"
                elif recorrencia and data_fim and meses_restantes == 0:
                    status_meta = "Prazo vencido"
                else:
                    status_meta = "Em andamento"

                dados_metas.append({
                    "ID": meta_id,
                    "Nome": nome,
                    "Descrição": descricao,
                    "Valor atual": formatar_moeda(valor_atual),
                    "Valor alvo": formatar_moeda(valor_alvo),
                    "Valor restante": formatar_moeda(max(valor_restante, 0)),
                    "Progresso (%)": f"{progresso:.2f}%",
                    "Data início": data_inicio,
                    "Data fim": data_fim if data_fim else "-",
                    "Recorrente": "Sim" if recorrencia else "Não",
                    "Aporte sugerido": formatar_moeda(aporte_sugerido) if aporte_sugerido else "-",
                    "Status": status_meta
                })

            df_metas = pd.DataFrame(dados_metas)

            st.dataframe(
                df_metas,
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            st.subheader("Progresso das metas")

            for meta in metas:
                (
                    meta_id,
                    nome,
                    descricao,
                    valor_alvo,
                    valor_atual,
                    data_inicio,
                    data_fim,
                    recorrencia
                ) = meta

                valor_alvo_float = float(valor_alvo)
                valor_atual_float = float(valor_atual)

                if valor_alvo_float > 0:
                    progresso = valor_atual_float / valor_alvo_float
                else:
                    progresso = 0

                progresso_limitado = min(progresso, 1.0)

                st.write(f"**{nome}**")
                st.progress(progresso_limitado)
                st.caption(
                    f"{formatar_moeda(valor_atual)} de {formatar_moeda(valor_alvo)}"
                )

        else:
            st.info("Nenhuma meta cadastrada ainda.")

    except Exception as erro:
        st.error("Erro ao carregar metas.")
        st.exception(erro)

    st.divider()

    # =========================
    # APORTAR / RETIRAR VALOR
    # =========================

    st.subheader("Movimentar valores em metas")

    metas = carregar_metas()

    if metas:
        opcoes_metas = {
            f"{meta[1]} — {formatar_moeda(meta[4])} / {formatar_moeda(meta[3])}": meta[0]
            for meta in metas
        }

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Aportar valor")

            with st.form("form_aporte_meta"):
                meta_aporte_nome = st.selectbox(
                    "Meta para aporte",
                    list(opcoes_metas.keys()),
                    key="select_meta_aporte"
                )

                valor_aporte = st.number_input(
                    "Valor do aporte",
                    min_value=0.01,
                    step=50.00,
                    format="%.2f",
                    key="valor_aporte"
                )

                data_aporte = st.date_input(
                    "Data do aporte",
                    value=date.today(),
                    key="data_aporte"
                )

                botao_aportar = st.form_submit_button("Aportar")

                if botao_aportar:
                    try:
                        meta_id = opcoes_metas[meta_aporte_nome]

                        aportar_valor_meta(
                            cliente_id=cliente_id,
                            meta_id=meta_id,
                            valor=valor_aporte,
                            nome="Aporte para meta",
                            data_movimentacao=data_aporte
                        )

                        st.success("Aporte realizado com sucesso.")
                        st.rerun()

                    except Exception as erro:
                        st.error(str(erro))

        with col2:
            st.markdown("### Retirar valor")

            with st.form("form_retirada_meta"):
                meta_retirada_nome = st.selectbox(
                    "Meta para retirada",
                    list(opcoes_metas.keys()),
                    key="select_meta_retirada"
                )

                valor_retirada = st.number_input(
                    "Valor da retirada",
                    min_value=0.01,
                    step=50.00,
                    format="%.2f",
                    key="valor_retirada"
                )

                data_retirada = st.date_input(
                    "Data da retirada",
                    value=date.today(),
                    key="data_retirada"
                )

                botao_retirar = st.form_submit_button("Retirar")

                if botao_retirar:
                    try:
                        meta_id = opcoes_metas[meta_retirada_nome]

                        retirar_valor_meta(
                            cliente_id=cliente_id,
                            meta_id=meta_id,
                            valor=valor_retirada,
                            nome="Retirada da meta",
                            data_movimentacao=data_retirada
                        )

                        st.success("Retirada realizada com sucesso.")
                        st.rerun()

                    except Exception as erro:
                        st.error("Erro ao realizar retirada.")
                        st.error(str(erro))

    else:
        st.info("Cadastre uma meta antes de realizar aportes ou retiradas.")

# =========================
# PARCELAMENTOS
# =========================

elif pagina == "Parcelamentos":
    st.title("Parcelamentos")
    st.caption("Cadastro de compras parceladas e projeção de parcelas futuras")

    st.divider()

    # =========================
    # RESUMO
    # =========================

    try:
        saldos = carregar_saldos()

        if saldos:
            saldo_parcelamentos = saldos[2]
        else:
            saldo_parcelamentos = 0

        st.metric(
            label="Total comprometido em parcelamentos",
            value=formatar_moeda(saldo_parcelamentos)
        )

    except Exception as erro:
        st.error("Erro ao carregar saldo de parcelamentos.")
        st.exception(erro)

    st.divider()

    # =========================
    # NOVO PARCELAMENTO
    # =========================

    st.subheader("Novo parcelamento")

    st.caption(
        "Parcelamentos representam compras com quantidade definida de parcelas. "
        "Contas fixas como aluguel, luz e internet devem entrar na tela de contas recorrentes."
    )

    with st.form("form_novo_parcelamento"):
        col1, col2 = st.columns(2)

        with col1:
            nome_parcelamento = st.text_input(
                "Nome do parcelamento",
                placeholder="Ex: Notebook, Celular, Curso..."
            )

            descricao_parcelamento = st.text_area(
                "Descrição",
                placeholder="Detalhes da compra parcelada..."
            )

            valor_total = st.number_input(
                "Valor total",
                min_value=0.01,
                step=100.00,
                format="%.2f"
            )

        with col2:
            qtd_parcelas = st.number_input(
                "Quantidade de parcelas",
                min_value=1,
                step=1
            )

            data_inicio = st.date_input(
                "Data da primeira parcela",
                value=date.today()
            )

            categorias = listar_categorias_por_tipo(cliente_id, "despesa")

            if categorias:
                opcoes_categorias = {
                    categoria[1]: categoria[0]
                    for categoria in categorias
                }

                categoria_nome = st.selectbox(
                    "Categoria da despesa",
                    list(opcoes_categorias.keys())
                )

                categoria_id = opcoes_categorias[categoria_nome]

            else:
                categoria_id = None
                st.warning("Nenhuma categoria de despesa encontrada.")

        if qtd_parcelas > 0:
            valor_parcela_preview = valor_total / qtd_parcelas

            st.info(
                f"Prévia: {int(qtd_parcelas)} parcela(s) de "
                f"{formatar_moeda(valor_parcela_preview)}"
            )

        botao_criar_parcelamento = st.form_submit_button("Criar parcelamento")

        if botao_criar_parcelamento:
            if not nome_parcelamento.strip():
                st.error("Informe o nome do parcelamento.")

            elif categoria_id is None:
                st.error("Cadastre uma categoria de despesa antes de criar o parcelamento.")

            elif qtd_parcelas <= 0:
                st.error("A quantidade de parcelas deve ser maior que zero.")

            elif valor_total <= 0:
                st.error("O valor total deve ser maior que zero.")

            else:
                try:
                    criar_parcelamento(
                        cliente_id=cliente_id,
                        categoria_id=categoria_id,
                        nome=nome_parcelamento,
                        descricao=descricao_parcelamento,
                        valor_total=valor_total,
                        qtd_parcelas=int(qtd_parcelas),
                        data_inicio=data_inicio,
                        recorrencia=False
                    )

                    st.success("Parcelamento criado com sucesso.")
                    st.rerun()

                except Exception as erro:
                    st.error("Erro ao criar parcelamento.")
                    st.exception(erro)

    st.divider()

    # =========================
    # LISTAGEM DE PARCELAMENTOS
    # =========================

    st.subheader("Parcelamentos cadastrados")

    try:
        parcelamentos = carregar_parcelamentos()

        if parcelamentos:
            dados_parcelamentos = []

            hoje = date.today()

            for parcelamento in parcelamentos:
                (
                    parcelamento_id,
                    nome,
                    descricao,
                    valor_total,
                    qtd_parcelas,
                    valor_parcela,
                    data_inicio,
                    recorrencia
                ) = parcelamento

                parcelas_passadas = 0

                for numero_parcela in range(1, qtd_parcelas + 1):
                    data_parcela = adicionar_meses(data_inicio, numero_parcela - 1)

                    if data_parcela < hoje:
                        parcelas_passadas += 1

                parcelas_restantes = max(qtd_parcelas - parcelas_passadas, 0)

                dados_parcelamentos.append({
                    "ID": parcelamento_id,
                    "Nome": nome,
                    "Descrição": descricao,
                    "Valor total": formatar_moeda(valor_total),
                    "Valor da parcela": formatar_moeda(valor_parcela),
                    "Parcelas totais": qtd_parcelas,
                    "Parcelas restantes": parcelas_restantes,
                    "Data início": data_inicio,
                    "Status": "Finalizado" if parcelas_restantes == 0 else "Em andamento"
                })

            df_parcelamentos = pd.DataFrame(dados_parcelamentos)

            st.dataframe(
                df_parcelamentos,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("Nenhum parcelamento cadastrado ainda.")

    except Exception as erro:
        st.error("Erro ao carregar parcelamentos.")
        st.exception(erro)

    st.divider()

    # =========================
    # PROJEÇÃO DE PARCELAS
    # =========================

    st.subheader("Projeção de parcelas futuras")

    try:
        projecao = carregar_projecao_parcelas()

        if projecao:
            dados_projecao = []

            for item in projecao:
                ano, mes, total_parcelas = item

                dados_projecao.append({
                    "Mês/Ano": f"{mes:02d}/{ano}",
                    "Total previsto em parcelas": formatar_moeda(total_parcelas)
                })

            df_projecao = pd.DataFrame(dados_projecao)

            st.dataframe(
                df_projecao,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("Nenhuma parcela futura encontrada.")

    except Exception as erro:
        st.error("Erro ao carregar projeção de parcelas.")
        st.exception(erro)

# =========================
# CONTAS RECORRENTES
# =========================

elif pagina == "Contas recorrentes":
    st.title("Contas recorrentes")
    st.caption("Cadastro e gestão de compromissos mensais contínuos")

    st.divider()

    st.info(
        "Contas recorrentes representam despesas mensais contínuas, como aluguel, luz, internet e academia. "
        "Nesta versão, elas servem para previsão e não geram movimentações automáticas."
    )

    # =========================
    # RESUMO
    # =========================

    try:
        contas_ativas = carregar_contas_recorrentes_ativas()

        total_mensal_estimado = sum(conta[2] for conta in contas_ativas) if contas_ativas else 0

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                label="Contas recorrentes ativas",
                value=len(contas_ativas) if contas_ativas else 0
            )

        with col2:
            st.metric(
                label="Previsão mensal recorrente",
                value=formatar_moeda(total_mensal_estimado)
            )

    except Exception as erro:
        st.error("Erro ao carregar resumo de contas recorrentes.")
        st.exception(erro)

    st.divider()

    # =========================
    # NOVA CONTA RECORRENTE
    # =========================

    st.subheader("Nova conta recorrente")

    with st.form("form_nova_conta_recorrente"):
        col1, col2 = st.columns(2)

        with col1:
            nome_conta = st.text_input(
                "Nome da conta",
                placeholder="Ex: Aluguel, Internet, Luz, Academia..."
            )

            descricao_conta = st.text_area(
                "Descrição",
                placeholder="Observações sobre a conta recorrente..."
            )

            valor_estimado = st.number_input(
                "Valor estimado mensal",
                min_value=0.01,
                step=50.00,
                format="%.2f",
                key="valor_estimado_nova_conta"
            )

        with col2:
            dia_vencimento = st.number_input(
                "Dia de vencimento",
                min_value=1,
                max_value=31,
                step=1
            )

            data_inicio = st.date_input(
                "Data de início",
                value=date.today(),
                key="data_inicio_nova_conta"
            )

            usar_data_fim = st.checkbox("Definir data final?", key="usar_data_fim_conta")

            if usar_data_fim:
                data_fim = st.date_input(
                    "Data final",
                    value=date.today(),
                    key="data_fim_nova_conta"
                )
            else:
                data_fim = None

            categorias = listar_categorias_por_tipo(cliente_id, "despesa")

            if categorias:
                opcoes_categorias = {
                    categoria[1]: categoria[0]
                    for categoria in categorias
                }

                categoria_nome = st.selectbox(
                    "Categoria da despesa",
                    list(opcoes_categorias.keys()),
                    key="categoria_nova_conta"
                )

                categoria_id = opcoes_categorias[categoria_nome]

            else:
                categoria_id = None
                st.warning("Nenhuma categoria de despesa encontrada.")

        botao_criar_conta = st.form_submit_button("Criar conta recorrente")

        if botao_criar_conta:
            if not nome_conta.strip():
                st.error("Informe o nome da conta recorrente.")

            elif categoria_id is None:
                st.error("Cadastre uma categoria de despesa antes de criar a conta recorrente.")

            elif usar_data_fim and data_fim < data_inicio:
                st.error("A data final não pode ser menor que a data de início.")

            else:
                try:
                    criar_conta_recorrente(
                        cliente_id=cliente_id,
                        categoria_id=categoria_id,
                        nome=nome_conta,
                        descricao=descricao_conta,
                        valor_estimado=valor_estimado,
                        dia_vencimento=int(dia_vencimento),
                        data_inicio=data_inicio,
                        data_fim=data_fim,
                        ativa=True
                    )

                    st.success("Conta recorrente criada com sucesso.")
                    st.rerun()

                except Exception as erro:
                    st.error("Erro ao criar conta recorrente.")
                    st.exception(erro)

    st.divider()

    # =========================
    # LISTAGEM
    # =========================

    st.subheader("Contas recorrentes cadastradas")

    try:
        contas = carregar_contas_recorrentes()

        if contas:
            dados_contas = []

            for conta in contas:
                (
                    conta_id,
                    nome,
                    descricao,
                    valor_estimado,
                    dia_vencimento,
                    data_inicio,
                    data_fim,
                    ativa,
                    categoria,
                    tipo_categoria
                ) = conta

                dados_contas.append({
                    "ID": conta_id,
                    "Nome": nome,
                    "Descrição": descricao,
                    "Valor estimado": formatar_moeda(valor_estimado),
                    "Dia vencimento": dia_vencimento,
                    "Data início": data_inicio,
                    "Data fim": data_fim if data_fim else "-",
                    "Ativa": "Sim" if ativa else "Não",
                    "Categoria": categoria if categoria else "-",
                    "Tipo": tipo_categoria if tipo_categoria else "-"
                })

            df_contas = pd.DataFrame(dados_contas)

            st.dataframe(
                df_contas,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("Nenhuma conta recorrente cadastrada ainda.")

    except Exception as erro:
        st.error("Erro ao carregar contas recorrentes.")
        st.exception(erro)

    st.divider()

    # =========================
    # ATUALIZAR / DESATIVAR / EXCLUIR
    # =========================

    st.subheader("Gerenciar conta recorrente")

    contas = carregar_contas_recorrentes()

    if contas:
        opcoes_contas = {
            f"{conta[1]} — {formatar_moeda(conta[3])} — {'Ativa' if conta[7] else 'Inativa'}": conta
            for conta in contas
        }

        conta_selecionada_label = st.selectbox(
            "Selecione uma conta",
            list(opcoes_contas.keys())
        )

        conta_selecionada = opcoes_contas[conta_selecionada_label]

        (
            conta_id,
            nome_atual,
            descricao_atual,
            valor_atual,
            dia_atual,
            data_inicio_atual,
            data_fim_atual,
            ativa_atual,
            categoria_atual,
            tipo_categoria_atual
        ) = conta_selecionada

        aba_editar, aba_desativar, aba_excluir = st.tabs(
            ["Atualizar", "Desativar", "Excluir"]
        )

        with aba_editar:
            with st.form("form_atualizar_conta_recorrente"):
                novo_nome = st.text_input(
                    "Nome",
                    value=nome_atual
                )

                nova_descricao = st.text_area(
                    "Descrição",
                    value=descricao_atual if descricao_atual else ""
                )

                novo_valor = st.number_input(
                    "Valor estimado mensal",
                    min_value=0.01,
                    step=50.00,
                    format="%.2f",
                    value=float(valor_atual),
                    key="valor_editar_conta"
                )

                novo_dia = st.number_input(
                    "Dia de vencimento",
                    min_value=1,
                    max_value=31,
                    step=1,
                    value=int(dia_atual),
                    key="dia_editar_conta"
                )

                nova_data_inicio = st.date_input(
                    "Data de início",
                    value=data_inicio_atual if data_inicio_atual else date.today(),
                    key="data_inicio_editar_conta"
                )

                manter_data_fim = st.checkbox(
                    "Definir data final",
                    value=True if data_fim_atual else False,
                    key="manter_data_fim_editar_conta"
                )

                if manter_data_fim:
                    nova_data_fim = st.date_input(
                        "Data final",
                        value=data_fim_atual if data_fim_atual else date.today(),
                        key="data_fim_editar_conta"
                    )
                else:
                    nova_data_fim = None

                nova_ativa = st.checkbox(
                    "Conta ativa?",
                    value=bool(ativa_atual),
                    key="ativa_editar_conta"
                )

                botao_atualizar = st.form_submit_button("Salvar alterações")

                if botao_atualizar:
                    if not novo_nome.strip():
                        st.error("Informe o nome da conta.")

                    elif nova_data_fim and nova_data_fim < nova_data_inicio:
                        st.error("A data final não pode ser menor que a data de início.")

                    else:
                        try:
                            atualizar_conta_recorrente(
                                conta_id=conta_id,
                                nome=novo_nome,
                                descricao=nova_descricao,
                                valor_estimado=novo_valor,
                                dia_vencimento=int(novo_dia),
                                data_inicio=nova_data_inicio,
                                data_fim=nova_data_fim,
                                ativa=nova_ativa
                            )

                            st.success("Conta recorrente atualizada com sucesso.")
                            st.rerun()

                        except Exception as erro:
                            st.error("Erro ao atualizar conta recorrente.")
                            st.exception(erro)

        with aba_desativar:
            st.warning(
                "Desativar mantém o histórico da conta recorrente, mas ela deixa de entrar como previsão ativa."
            )

            if st.button("Desativar conta selecionada"):
                try:
                    desativar_conta_recorrente(conta_id)
                    st.success("Conta recorrente desativada com sucesso.")
                    st.rerun()

                except Exception as erro:
                    st.error("Erro ao desativar conta recorrente.")
                    st.exception(erro)

        with aba_excluir:
            st.error(
                "Excluir remove o cadastro da conta recorrente. "
                "Use apenas se ela foi criada por engano."
            )

            confirmar_exclusao = st.checkbox(
                "Confirmo que desejo excluir esta conta recorrente",
                key="confirmar_exclusao_conta_recorrente"
            )

            if st.button("Excluir conta recorrente"):
                if not confirmar_exclusao:
                    st.warning("Marque a confirmação antes de excluir.")
                else:
                    try:
                        excluir_conta_recorrente(conta_id)
                        st.success("Conta recorrente excluída com sucesso.")
                        st.rerun()

                    except Exception as erro:
                        st.error("Erro ao excluir conta recorrente.")
                        st.exception(erro)

    else:
        st.info("Cadastre uma conta recorrente antes de gerenciar.")

# =========================
# ORÇAMENTO MENSAL
# =========================

elif pagina == "Orçamento mensal":
    st.title("Orçamento mensal")
    st.caption("Planejamento de gastos por categoria, mês e ano")

    st.divider()

    st.info(
        "O orçamento mensal define quanto o usuário planeja gastar em cada categoria. "
        "Depois, esse valor será comparado com os gastos reais no relatório Planejado vs Real."
    )

    # =========================
    # NOVO ORÇAMENTO
    # =========================

    st.subheader("Novo orçamento mensal")

    ano_atual = date.today().year
    mes_atual = date.today().month

    with st.form("form_novo_orcamento"):
        col1, col2 = st.columns(2)

        with col1:
            categorias = listar_categorias_por_tipo(cliente_id, "despesa")

            if categorias:
                opcoes_categorias = {
                    categoria[1]: categoria[0]
                    for categoria in categorias
                }

                categoria_nome = st.selectbox(
                    "Categoria",
                    list(opcoes_categorias.keys()),
                    key="categoria_novo_orcamento"
                )

                categoria_id = opcoes_categorias[categoria_nome]

            else:
                categoria_id = None
                st.warning("Nenhuma categoria de despesa encontrada.")

            valor_planejado = st.number_input(
                "Valor planejado",
                min_value=0.00,
                step=100.00,
                format="%.2f",
                key="valor_novo_orcamento"
            )

        with col2:
            meses = {
                "Janeiro": 1,
                "Fevereiro": 2,
                "Março": 3,
                "Abril": 4,
                "Maio": 5,
                "Junho": 6,
                "Julho": 7,
                "Agosto": 8,
                "Setembro": 9,
                "Outubro": 10,
                "Novembro": 11,
                "Dezembro": 12
            }

            nome_mes_padrao = list(meses.keys())[mes_atual - 1]

            mes_nome = st.selectbox(
                "Mês",
                list(meses.keys()),
                index=mes_atual - 1,
                key="mes_novo_orcamento"
            )

            mes = meses[mes_nome]

            ano = st.number_input(
                "Ano",
                min_value=2000,
                max_value=2100,
                value=ano_atual,
                step=1,
                key="ano_novo_orcamento"
            )

        botao_criar_orcamento = st.form_submit_button("Criar orçamento")

        if botao_criar_orcamento:
            if categoria_id is None:
                st.error("Cadastre uma categoria de despesa antes de criar o orçamento.")

            elif valor_planejado < 0:
                st.error("O valor planejado não pode ser negativo.")

            else:
                try:
                    orcamento_existente = buscar_orcamento_por_categoria_mes(
                        cliente_id=cliente_id,
                        categoria_id=categoria_id,
                        mes=mes,
                        ano=int(ano)
                    )

                    if orcamento_existente:
                        st.error(
                            "Já existe um orçamento para essa categoria neste mês e ano. "
                            "Use a opção de atualização abaixo."
                        )
                    else:
                        criar_orcamento(
                            cliente_id=cliente_id,
                            categoria_id=categoria_id,
                            mes=mes,
                            ano=int(ano),
                            valor_planejado=valor_planejado
                        )

                        st.success("Orçamento criado com sucesso.")
                        st.rerun()

                except Exception as erro:
                    st.error("Erro ao criar orçamento.")
                    st.exception(erro)

    st.divider()

    # =========================
    # LISTAGEM DE ORÇAMENTOS
    # =========================

    st.subheader("Orçamentos cadastrados")

    try:
        orcamentos = carregar_orcamentos()

        if orcamentos:
            nomes_meses = {
                1: "Janeiro",
                2: "Fevereiro",
                3: "Março",
                4: "Abril",
                5: "Maio",
                6: "Junho",
                7: "Julho",
                8: "Agosto",
                9: "Setembro",
                10: "Outubro",
                11: "Novembro",
                12: "Dezembro"
            }

            dados_orcamentos = []

            for orcamento in orcamentos:
                (
                    orcamento_id,
                    mes,
                    ano,
                    valor_planejado,
                    categoria_id,
                    categoria,
                    tipo_categoria
                ) = orcamento

                dados_orcamentos.append({
                    "ID": orcamento_id,
                    "Mês": nomes_meses.get(mes, mes),
                    "Ano": ano,
                    "Categoria": categoria,
                    "Tipo": tipo_categoria,
                    "Valor planejado": formatar_moeda(valor_planejado)
                })

            df_orcamentos = pd.DataFrame(dados_orcamentos)

            st.dataframe(
                df_orcamentos,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("Nenhum orçamento mensal cadastrado ainda.")

    except Exception as erro:
        st.error("Erro ao carregar orçamentos.")
        st.exception(erro)

    st.divider()

    # =========================
    # ATUALIZAR / EXCLUIR ORÇAMENTO
    # =========================

    st.subheader("Gerenciar orçamento")

    orcamentos = carregar_orcamentos()

    if orcamentos:
        opcoes_orcamentos = {}

        for orcamento in orcamentos:
            (
                orcamento_id,
                mes,
                ano,
                valor_planejado,
                categoria_id,
                categoria,
                tipo_categoria
            ) = orcamento

            label = (
                f"{categoria} — {mes:02d}/{ano} — "
                f"{formatar_moeda(valor_planejado)}"
            )

            opcoes_orcamentos[label] = orcamento

        orcamento_label = st.selectbox(
            "Selecione um orçamento",
            list(opcoes_orcamentos.keys())
        )

        orcamento_selecionado = opcoes_orcamentos[orcamento_label]

        (
            orcamento_id,
            mes,
            ano,
            valor_planejado_atual,
            categoria_id,
            categoria,
            tipo_categoria
        ) = orcamento_selecionado

        aba_atualizar, aba_excluir = st.tabs(["Atualizar", "Excluir"])

        with aba_atualizar:
            with st.form("form_atualizar_orcamento"):
                st.write(f"Categoria: **{categoria}**")
                st.write(f"Período: **{mes:02d}/{ano}**")

                novo_valor_planejado = st.number_input(
                    "Novo valor planejado",
                    min_value=0.00,
                    step=100.00,
                    format="%.2f",
                    value=float(valor_planejado_atual),
                    key="novo_valor_orcamento"
                )

                botao_atualizar = st.form_submit_button("Salvar alteração")

                if botao_atualizar:
                    try:
                        atualizar_orcamento(
                            orcamento_id=orcamento_id,
                            valor_planejado=novo_valor_planejado
                        )

                        st.success("Orçamento atualizado com sucesso.")
                        st.rerun()

                    except Exception as erro:
                        st.error("Erro ao atualizar orçamento.")
                        st.exception(erro)

        with aba_excluir:
            st.warning(
                "Excluir o orçamento remove apenas o planejamento. "
                "As movimentações reais não serão alteradas."
            )

            confirmar_exclusao = st.checkbox(
                "Confirmo que desejo excluir este orçamento",
                key="confirmar_exclusao_orcamento"
            )

            if st.button("Excluir orçamento"):
                if not confirmar_exclusao:
                    st.warning("Marque a confirmação antes de excluir.")
                else:
                    try:
                        excluir_orcamento(orcamento_id)

                        st.success("Orçamento excluído com sucesso.")
                        st.rerun()

                    except Exception as erro:
                        st.error("Erro ao excluir orçamento.")
                        st.exception(erro)

    else:
        st.info("Cadastre um orçamento antes de gerenciar.")

# =========================
# RELATÓRIOS
# =========================

elif pagina == "Relatórios":
    st.title("Relatórios")
    st.caption("Análises financeiras com base nas movimentações, categorias e orçamentos")

    st.divider()

    nomes_meses = {
        1: "Janeiro",
        2: "Fevereiro",
        3: "Março",
        4: "Abril",
        5: "Maio",
        6: "Junho",
        7: "Julho",
        8: "Agosto",
        9: "Setembro",
        10: "Outubro",
        11: "Novembro",
        12: "Dezembro"
    }

    meses_por_nome = {
        nome: numero
        for numero, nome in nomes_meses.items()
    }

    ano_atual = date.today().year
    mes_atual = date.today().month

    col_filtro1, col_filtro2 = st.columns(2)

    with col_filtro1:
        mes_nome = st.selectbox(
            "Mês de análise",
            list(meses_por_nome.keys()),
            index=mes_atual - 1
        )

        mes = meses_por_nome[mes_nome]

    with col_filtro2:
        ano = st.number_input(
            "Ano de análise",
            min_value=2000,
            max_value=2100,
            value=ano_atual,
            step=1
        )

    st.divider()

    aba1, aba2, aba3, aba4 = st.tabs(
        [
            "Receitas x Despesas",
            "Gastos por Categoria",
            "Planejado vs Real",
            "Projeções"
        ]
    )

    # =========================
    # RECEITAS X DESPESAS
    # =========================

    with aba1:
        st.subheader("Receitas x Despesas por mês")

        try:
            dados = carregar_receitas_despesas_por_mes(int(ano))

            if dados:
                linhas = []

                for mes_item, tipo, total in dados:
                    linhas.append({
                        "Mês": nomes_meses.get(mes_item, mes_item),
                        "Número do mês": mes_item,
                        "Tipo": "Receita" if tipo == "receita" else "Despesa",
                        "Total": float(total)
                    })

                df_receitas_despesas = pd.DataFrame(linhas)

                col1, col2 = st.columns(2)

                total_receitas = df_receitas_despesas[
                    df_receitas_despesas["Tipo"] == "Receita"
                ]["Total"].sum()

                total_despesas = df_receitas_despesas[
                    df_receitas_despesas["Tipo"] == "Despesa"
                ]["Total"].sum()

                saldo_periodo = total_receitas - total_despesas

                with col1:
                    st.metric(
                        "Total de receitas no ano",
                        formatar_moeda(total_receitas)
                    )

                with col2:
                    st.metric(
                        "Total de despesas no ano",
                        formatar_moeda(total_despesas)
                    )

                st.metric(
                    "Saldo do período",
                    formatar_moeda(saldo_periodo)
                )

                fig = px.bar(
                    df_receitas_despesas,
                    x="Mês",
                    y="Total",
                    color="Tipo",
                    barmode="group",
                    title=f"Receitas x Despesas em {int(ano)}"
                )

                st.plotly_chart(fig, use_container_width=True)

                df_tabela = df_receitas_despesas.copy()
                df_tabela["Total"] = df_tabela["Total"].apply(formatar_moeda)
                df_tabela = df_tabela.drop(columns=["Número do mês"])

                st.dataframe(
                    df_tabela,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info("Nenhuma receita ou despesa encontrada para o ano selecionado.")

        except Exception as erro:
            st.error("Erro ao carregar relatório de receitas x despesas.")
            st.exception(erro)

    # =========================
    # GASTOS POR CATEGORIA
    # =========================

    with aba2:
        st.subheader("Gastos por categoria")

        try:
            dados = carregar_gastos_por_categoria(mes, int(ano))

            if dados:
                linhas = []

                for categoria, total in dados:
                    linhas.append({
                        "Categoria": categoria,
                        "Total": float(total)
                    })

                df_gastos_categoria = pd.DataFrame(linhas)

                total_gastos = df_gastos_categoria["Total"].sum()

                st.metric(
                    f"Total gasto em {mes_nome}/{int(ano)}",
                    formatar_moeda(total_gastos)
                )

                fig = px.pie(
                    df_gastos_categoria,
                    names="Categoria",
                    values="Total",
                    title=f"Gastos por categoria — {mes_nome}/{int(ano)}"
                )

                st.plotly_chart(fig, use_container_width=True)

                df_tabela = df_gastos_categoria.copy()
                df_tabela["Total"] = df_tabela["Total"].apply(formatar_moeda)

                st.dataframe(
                    df_tabela,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info("Nenhum gasto encontrado para o mês selecionado.")

        except Exception as erro:
            st.error("Erro ao carregar gastos por categoria.")
            st.exception(erro)

    # =========================
    # PLANEJADO VS REAL
    # =========================

    with aba3:
        st.subheader("Planejado vs Real")

        st.caption(
            "Compara o orçamento mensal planejado com os gastos reais registrados "
            "em movimentações e parcelas."
        )

        try:
            dados = carregar_planejado_vs_real(mes, int(ano))

            if dados:
                linhas = []

                for categoria, valor_planejado, valor_real in dados:
                    valor_planejado_float = float(valor_planejado)
                    valor_real_float = float(valor_real)
                    diferenca = valor_planejado_float - valor_real_float

                    if diferenca > 0:
                        status = "Dentro do orçamento"
                    elif diferenca == 0:
                        status = "No limite"
                    else:
                        status = "Acima do orçamento"

                    linhas.append({
                        "Categoria": categoria,
                        "Planejado": valor_planejado_float,
                        "Real": valor_real_float,
                        "Diferença": diferenca,
                        "Status": status
                    })

                df_planejado_real = pd.DataFrame(linhas)

                total_planejado = df_planejado_real["Planejado"].sum()
                total_real = df_planejado_real["Real"].sum()
                diferenca_total = total_planejado - total_real

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric(
                        "Total planejado",
                        formatar_moeda(total_planejado)
                    )

                with col2:
                    st.metric(
                        "Total real",
                        formatar_moeda(total_real)
                    )

                with col3:
                    st.metric(
                        "Diferença",
                        formatar_moeda(diferenca_total)
                    )

                df_grafico = df_planejado_real.melt(
                    id_vars=["Categoria"],
                    value_vars=["Planejado", "Real"],
                    var_name="Tipo",
                    value_name="Valor"
                )

                fig = px.bar(
                    df_grafico,
                    x="Categoria",
                    y="Valor",
                    color="Tipo",
                    barmode="group",
                    title=f"Planejado vs Real — {mes_nome}/{int(ano)}"
                )

                st.plotly_chart(fig, use_container_width=True)

                df_tabela = df_planejado_real.copy()

                df_tabela["Planejado"] = df_tabela["Planejado"].apply(formatar_moeda)
                df_tabela["Real"] = df_tabela["Real"].apply(formatar_moeda)
                df_tabela["Diferença"] = df_tabela["Diferença"].apply(formatar_moeda)

                st.dataframe(
                    df_tabela,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info(
                    "Nenhum orçamento encontrado para o mês selecionado. "
                    "Cadastre orçamentos mensais para visualizar este relatório."
                )

        except Exception as erro:
            st.error("Erro ao carregar relatório Planejado vs Real.")
            st.exception(erro)

    # =========================
    # PROJEÇÕES
    # =========================

    with aba4:
        st.subheader("Projeções de compromissos futuros")

        st.caption(
            "Esta visão soma parcelas futuras e contas recorrentes ativas para estimar "
            "o total comprometido nos próximos meses."
        )

        try:
            parcelas_futuras = carregar_projecao_parcelas_futuras()
            total_recorrente = carregar_total_contas_recorrentes_ativas()

            if parcelas_futuras:
                linhas = []

                for ano_item, mes_item, total_parcelas in parcelas_futuras:
                    total_parcelas_float = float(total_parcelas)
                    total_recorrente_float = float(total_recorrente)
                    total_projetado = total_parcelas_float + total_recorrente_float

                    linhas.append({
                        "Mês/Ano": f"{mes_item:02d}/{ano_item}",
                        "Parcelas futuras": total_parcelas_float,
                        "Contas recorrentes": total_recorrente_float,
                        "Total projetado": total_projetado
                    })

                df_projecoes = pd.DataFrame(linhas)

                total_geral_parcelas = df_projecoes["Parcelas futuras"].sum()
                total_geral_recorrentes = df_projecoes["Contas recorrentes"].sum()
                total_geral_projetado = df_projecoes["Total projetado"].sum()

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric(
                        "Parcelas futuras no período",
                        formatar_moeda(total_geral_parcelas)
                    )

                with col2:
                    st.metric(
                        "Recorrentes projetadas no período",
                        formatar_moeda(total_geral_recorrentes)
                    )

                with col3:
                    st.metric(
                        "Total comprometido projetado",
                        formatar_moeda(total_geral_projetado)
                    )

                df_grafico = df_projecoes.melt(
                    id_vars=["Mês/Ano"],
                    value_vars=[
                        "Parcelas futuras",
                        "Contas recorrentes",
                        "Total projetado"
                    ],
                    var_name="Tipo",
                    value_name="Valor"
                )

                fig = px.bar(
                    df_grafico,
                    x="Mês/Ano",
                    y="Valor",
                    color="Tipo",
                    barmode="group",
                    title="Projeção de compromissos futuros"
                )

                st.plotly_chart(fig, use_container_width=True)

                df_tabela = df_projecoes.copy()

                df_tabela["Parcelas futuras"] = df_tabela["Parcelas futuras"].apply(formatar_moeda)
                df_tabela["Contas recorrentes"] = df_tabela["Contas recorrentes"].apply(formatar_moeda)
                df_tabela["Total projetado"] = df_tabela["Total projetado"].apply(formatar_moeda)

                st.dataframe(
                    df_tabela,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                if float(total_recorrente) > 0:
                    st.info(
                        "Não existem parcelas futuras cadastradas, mas há contas recorrentes ativas."
                    )

                    st.metric(
                        "Previsão mensal recorrente",
                        formatar_moeda(total_recorrente)
                    )

                else:
                    st.info(
                        "Nenhuma parcela futura ou conta recorrente ativa encontrada para projeção."
                    )

        except Exception as erro:
            st.error("Erro ao carregar projeções.")
            st.exception(erro)

# =========================
# CATEGORIAS
# =========================

elif pagina == "Categorias":
    st.title("Categorias")
    st.caption("Cadastro e organização das categorias de receitas e despesas")

    st.divider()

    st.info(
        "As categorias são usadas para classificar movimentações, parcelamentos, "
        "contas recorrentes e orçamentos mensais."
    )

    # =========================
    # NOVA CATEGORIA
    # =========================

    st.subheader("Nova categoria")

    with st.form("form_nova_categoria"):
        col1, col2 = st.columns(2)

        with col1:
            nome_categoria = st.text_input(
                "Nome da categoria",
                placeholder="Ex: Alimentação, Salário, Transporte..."
            )

        with col2:
            tipo_categoria = st.selectbox(
                "Tipo",
                ["receita", "despesa"],
                format_func=lambda x: "Receita" if x == "receita" else "Despesa"
            )

        botao_criar_categoria = st.form_submit_button("Criar categoria")

        if botao_criar_categoria:
            if not nome_categoria.strip():
                st.error("Informe o nome da categoria.")
            else:
                try:
                    criar_categoria(
                        cliente_id=cliente_id,
                        nome=nome_categoria.strip(),
                        tipo=tipo_categoria
                    )

                    st.success("Categoria criada com sucesso.")
                    st.rerun()

                except Exception as erro:
                    st.error(
                        "Erro ao criar categoria. Verifique se já existe uma categoria "
                        "com esse mesmo nome e tipo."
                    )
                    st.exception(erro)

    st.divider()

    # =========================
    # CONSULTAR LANÇAMENTOS POR CATEGORIA
    # =========================

    st.subheader("Consultar lançamentos por categoria")

    tipo_filtro_categoria = st.selectbox(
        "Tipo da categoria",
        ["despesa", "receita"],
        format_func=lambda x: "Despesa" if x == "despesa" else "Receita",
        key="tipo_filtro_categoria"
    )

    categorias_filtradas = listar_categorias_por_tipo(cliente_id, tipo_filtro_categoria)

    if categorias_filtradas:
        opcoes_categorias_filtro = {
            categoria[1]: categoria[0]
            for categoria in categorias_filtradas
        }

        categoria_nome_filtro = st.selectbox(
            "Categoria",
            list(opcoes_categorias_filtro.keys()),
            key="categoria_filtro_lancamentos"
        )

        categoria_id_filtro = opcoes_categorias_filtro[categoria_nome_filtro]

        try:
            movimentacoes_categoria = listar_movimentacoes_por_categoria(
                cliente_id,
                categoria_id_filtro
            )

            if movimentacoes_categoria:
                total_categoria = sum(item[3] for item in movimentacoes_categoria)

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        label="Total na categoria",
                        value=formatar_moeda(total_categoria)
                    )

                with col2:
                    st.metric(
                        label="Quantidade de lançamentos",
                        value=len(movimentacoes_categoria)
                    )

                df_mov_categoria = pd.DataFrame(
                    movimentacoes_categoria,
                    columns=[
                        "ID",
                        "Nome",
                        "Tipo",
                        "Valor",
                        "Data",
                        "Referência"
                    ]
                )

                df_mov_categoria["Valor"] = df_mov_categoria["Valor"].apply(formatar_moeda)
                df_mov_categoria["Referência"] = df_mov_categoria["Referência"].fillna("-")

                tipos_formatados = {
                    "receita": "Receita",
                    "despesa": "Despesa",
                    "aporte_meta": "Aporte em meta",
                    "retirada_meta": "Retirada de meta",
                    "parcela": "Parcela"
                }

                df_mov_categoria["Tipo"] = df_mov_categoria["Tipo"].map(tipos_formatados).fillna(
                    df_mov_categoria["Tipo"]
                )

                st.dataframe(
                    df_mov_categoria,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info("Nenhum lançamento encontrado para esta categoria.")

        except Exception as erro:
            st.error("Erro ao consultar lançamentos da categoria.")
            st.exception(erro)

    else:
        st.warning("Nenhuma categoria encontrada para o tipo selecionado.")

    # =========================
    # ATUALIZAR / EXCLUIR
    # =========================

    st.subheader("Gerenciar categoria")

    categorias = carregar_categorias()

    if categorias:
        opcoes_categorias = {
            f"{categoria[1]} — {categoria[2]}": categoria
            for categoria in categorias
        }

        categoria_label = st.selectbox(
            "Selecione uma categoria",
            list(opcoes_categorias.keys())
        )

        categoria_selecionada = opcoes_categorias[categoria_label]

        categoria_id_atual, nome_atual, tipo_atual = categoria_selecionada

        aba_atualizar, aba_excluir = st.tabs(["Atualizar", "Excluir"])

        with aba_atualizar:
            with st.form("form_atualizar_categoria"):
                novo_nome = st.text_input(
                    "Nome",
                    value=nome_atual
                )

                novo_tipo = st.selectbox(
                    "Tipo",
                    ["receita", "despesa"],
                    index=0 if tipo_atual == "receita" else 1,
                    format_func=lambda x: "Receita" if x == "receita" else "Despesa"
                )

                botao_atualizar = st.form_submit_button("Salvar alterações")

                if botao_atualizar:
                    if not novo_nome.strip():
                        st.error("Informe o nome da categoria.")
                    else:
                        try:
                            atualizar_categoria(
                                cliente_id= cliente_id,
                                id_categoria=categoria_id_atual,
                                nome=novo_nome.strip(),
                                tipo=novo_tipo
                            )

                            st.success("Categoria atualizada com sucesso.")
                            st.rerun()

                        except Exception as erro:
                            st.error(
                                "Erro ao atualizar categoria. Pode já existir outra "
                                "categoria com esse mesmo nome e tipo."
                            )
                            st.exception(erro)

        with aba_excluir:
            st.warning(
                "Excluir uma categoria pode falhar se ela já estiver vinculada a "
                "movimentações, orçamentos, contas recorrentes ou parcelamentos."
            )

            confirmar_exclusao = st.checkbox(
                "Confirmo que desejo excluir esta categoria",
                key="confirmar_exclusao_categoria"
            )

            if st.button("Excluir categoria"):
                if not confirmar_exclusao:
                    st.warning("Marque a confirmação antes de excluir.")
                else:
                    try:
                        excluir_categoria(cliente_id, categoria_id_atual)

                        st.success("Categoria excluída com sucesso.")
                        st.rerun()

                    except Exception as erro:
                        st.error(
                            "Não foi possível excluir a categoria. "
                            "Ela provavelmente já está sendo usada em algum lançamento."
                        )
                        st.exception(erro)

    else:
        st.info("Cadastre uma categoria antes de gerenciar.")