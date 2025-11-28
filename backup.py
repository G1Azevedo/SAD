import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import os
from pathlib import Path
import locale

# Configurar locale para formatação em português
try:
    locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')
except:
    try:
        locale.setlocale(locale.LC_ALL, 'Portuguese_Brazil.1252')
    except:
        pass

# Configuração da página
st.set_page_config(
    page_title="Dashboard - Gastos dos Senadores",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Tipos de despesas
TIPOS_DESPESAS = {
    'D1': 'Aluguel de imóveis para escritório político',
    'D2': 'Material de consumo para escritório político',
    'D3': 'Consultorias, assessorias e serviços técnicos',
    'D4': 'Divulgação da atividade parlamentar',
    'D5': 'Locomoção, hospedagem e alimentação',
    'D6': 'Passagens aéreas, aquáticas e terrestres',
    'D7': 'Serviços de Segurança Privada'
}

MESES = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']

SENADORES = {
    "GARIBALDI ALVES FILHO": "https://legis.senado.leg.br/senadores/fotos-oficiais/87",
    "JOSÉ AGRIPINO": "https://legis.senado.leg.br/senadores/fotos-oficiais/40",
    "ROSALBA CIARLINI": "https://legis.senado.leg.br/senadores/fotos-oficiais/4543",
    "JOÃO FAUSTINO": "https://legis.senado.leg.br/senadores/fotos-oficiais/3593",
    "JOSÉ BEZERRA": "https://legis.senado.leg.br/senadores/fotos-oficiais/3595",
    "GARIBALDI ALVES": "https://legis.senado.leg.br/senadores/fotos-oficiais/4935",
    "IVONETE DANTAS": "https://legis.senado.leg.br/senadores/fotos-oficiais/4937",
    "PAULO DAVIM": "https://legis.senado.leg.br/senadores/fotos-oficiais/5020",
    "FÁTIMA BEZERRA": "https://legis.senado.leg.br/senadores/fotos-oficiais/3713",
    "STYVENSON VALENTIM": "https://legis.senado.leg.br/senadores/fotos-oficiais/5959",
    "ZENAIDE MAIA": "https://legis.senado.leg.br/senadores/fotos-oficiais/5783",
    "JEAN PAUL PRATES": "https://legis.senado.leg.br/senadores/fotos-oficiais/5627"
}


@st.cache_data
def carregar_dados_senador(caminho_arquivo):
    """Carrega dados de um arquivo XLSX de senador"""
    try:
        # Ler todas as abas do arquivo
        xls = pd.ExcelFile(caminho_arquivo)
        dados_senador = {}
        
        for aba in xls.sheet_names:
            try:
                df = pd.read_excel(caminho_arquivo, sheet_name=aba)
                dados_senador[aba] = df  # <-- Adicione esta linha
            except Exception as e:
                st.error(f"Erro ao ler aba {aba}: {str(e)}")
                continue
                
        return dados_senador
        
    except Exception as e:
        st.error(f"Erro ao carregar arquivo {caminho_arquivo}: {str(e)}")
        return {}

@st.cache_data
def carregar_todos_dados(pasta_dados):
    """Carrega dados de todos os senadores da pasta"""
    todos_dados = {}
    
    if not os.path.exists(pasta_dados):
        st.error(f"Pasta não encontrada: {pasta_dados}")
        return {}
    
    # Listar todos os arquivos .xlsx na pasta
    arquivos_xlsx = [f for f in os.listdir(pasta_dados) if f.endswith('.xlsx')]
    
    if not arquivos_xlsx:
        st.error("Nenhum arquivo .xlsx encontrado na pasta especificada")
        return {}
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for i, arquivo in enumerate(arquivos_xlsx):
        nome_senador = arquivo.replace('.xlsx', '')
        caminho_completo = os.path.join(pasta_dados, arquivo)
        
        status_text.text(f'Carregando dados de {nome_senador}...')
        progress_bar.progress((i + 1) / len(arquivos_xlsx))
        
        dados_senador = carregar_dados_senador(caminho_completo)
        if dados_senador:
            todos_dados[nome_senador] = dados_senador
    
    progress_bar.empty()
    status_text.empty()
    
    return todos_dados

def formatar_moeda(valor):
    """Formatar valor como moeda brasileira"""
    try:
        if pd.isna(valor) or valor == 0:
            return "R$ 0,00"
        return f"R$ {valor:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
    except:
        return f"R$ {valor:.2f}"

def criar_grafico_evolucao(dados, tipo_despesa, titulo):
    """Criar gráfico de evolução mensal"""
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=dados['MES'],
        y=dados[tipo_despesa],
        mode='lines+markers',
        name=TIPOS_DESPESAS[tipo_despesa],
        line=dict(width=3),
        marker=dict(size=8)
    ))
    
    fig.update_layout(
        title=titulo,
        xaxis_title="Mês",
        yaxis_title="Valor (R$)",
        hovermode='x unified',
        template='plotly_white'
    )
    
    return fig

def criar_grafico_barras(dados, tipo_despesa, titulo):
    """Criar gráfico de barras"""
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=dados['MES'],
        y=dados[tipo_despesa],
        name=TIPOS_DESPESAS[tipo_despesa],
        marker_color='lightblue'
    ))
    
    fig.update_layout(
        title=titulo,
        xaxis_title="Mês",
        yaxis_title="Valor (R$)",
        template='plotly_white'
    )
    
    return fig

def criar_grafico_pizza(dados, ano):
    """Criar gráfico de pizza com distribuição por tipo de despesa"""
    totais = {}
    for tipo in TIPOS_DESPESAS.keys():
        totais[tipo] = dados[tipo].sum()
    
    # Filtrar apenas valores maiores que 0
    totais_filtrados = {k: v for k, v in totais.items() if v > 0}
    
    if not totais_filtrados:
        return None
    
    fig = go.Figure()
    
    fig.add_trace(go.Pie(
        labels=[TIPOS_DESPESAS[k] for k in totais_filtrados.keys()],
        values=list(totais_filtrados.values()),
        hole=0.3,
        textinfo='label+percent',
        textposition='outside'
    ))
    
    fig.update_layout(
        title=f"Distribuição de Gastos por Tipo de Despesa - {ano}",
        template='plotly_white'
    )
    
    return fig

def main():
    st.title("Dashboard de Gastos dos Senadores")
    st.markdown("---")
    
    # Sidebar para configurações
    st.sidebar.header("Filtros")
    
    # Caminho da pasta com os dados
    pasta_dados = "./dados_senadores"
    
    # Carregar dados
    st.session_state.dados_carregados = carregar_todos_dados(pasta_dados)
    
    # Verificar se os dados foram carregados
    if 'dados_carregados' not in st.session_state:
        st.info("Configure o caminho da pasta e clique em 'Carregar Dados'")
        return
    
    dados = st.session_state.dados_carregados
    
    if not dados:
        st.error("Nenhum dado foi carregado. Verifique o caminho da pasta.")
        return
    
    # Seleção do senador
    senadores = list(dados.keys())
    senador_selecionado = st.sidebar.selectbox(
        "Selecione o Senador:",
        senadores
    )
    
    # Seleção do ano
    anos_disponiveis = list(dados[senador_selecionado].keys())
    ano_selecionado = st.sidebar.selectbox(
        "Selecione o Ano:",
        anos_disponiveis
    )
    
    # Seleção do tipo de despesa
    tipo_despesa = st.sidebar.selectbox(
        "Selecione o Tipo de Despesa:",
        options=list(TIPOS_DESPESAS.keys()),
        format_func=lambda x: f"{TIPOS_DESPESAS[x]}"
    )
    
    # Tipo de visualização
    tipo_visualizacao = st.sidebar.radio(
        "Tipo de Visualização:",
        ["Gráfico de Linha", "Gráfico de Barras"]
    )
    
    # Dados do senador e ano selecionados
    dados_selecionados = dados[senador_selecionado][ano_selecionado]

    # Verificar se há despesas no ano
    if dados_selecionados[list(TIPOS_DESPESAS.keys())].fillna(0).sum().sum() == 0:
        st.warning(f"⚠️ Em {ano_selecionado}, {senador_selecionado} não apresentou despesas ou não estava em exercício.")
        col1, col2 = st.columns([1,3])
        return (
            col1.image(image=SENADORES[senador_selecionado], width=220),
            col2.header(senador_selecionado)
        )

    
    # Criar nome dos meses
    dados_selecionados['MES_NOME'] = dados_selecionados['MES'].apply(
        lambda x: MESES[x-1] if 1 <= x <= 12 else str(x)
    )
    
    # Header com informações do senador

    col1, col2 = st.columns([1,3])

    col1.image(image=SENADORES[senador_selecionado], width=220)
    with col2:
        # Métricas principais
        st.header(f"{senador_selecionado} - {ano_selecionado}")
        col1, col2 = st.columns(2)
        
        valores_despesa = dados_selecionados[tipo_despesa]
        
        with col1:
            st.metric(
                "Total Gasto",
                formatar_moeda(valores_despesa.sum())
            )
        
        with col2:
            st.metric(
                "Média Mensal",
                formatar_moeda(valores_despesa.mean())
            )
        
        # Métricas principais
        col3, col4 = st.columns(2)

        with col3:
            st.metric(
                "Maior Gasto",
                formatar_moeda(valores_despesa.max())
            )
        
        with col4:
            valores_sem_zero = valores_despesa[valores_despesa > 0]
            menor_valor = valores_sem_zero.min() if not valores_sem_zero.empty else 0

            st.metric(
                "Menor Gasto",
                formatar_moeda(menor_valor)
            )

    
    st.markdown("---")
    
    # Gráficos
    col1, col2 = st.columns(2)
    
    #with col1:
    # Gráfico principal
    titulo_grafico = f"{TIPOS_DESPESAS[tipo_despesa]} - {ano_selecionado}"
    
    if tipo_visualizacao == "Gráfico de Linha":
        fig = criar_grafico_evolucao(dados_selecionados, tipo_despesa, titulo_grafico)
    else:
        fig = criar_grafico_barras(dados_selecionados, tipo_despesa, titulo_grafico)
    
    st.plotly_chart(fig, use_container_width=True)
    
    #with col2:
    # Gráfico de pizza
    fig_pizza = criar_grafico_pizza(dados_selecionados, ano_selecionado)
    if fig_pizza:
        st.plotly_chart(fig_pizza, use_container_width=True)
    else:
        st.info("Nenhum gasto registrado para criar o gráfico de distribuição")
    
    # Tabela de dados
    st.subheader("Dados Detalhados")
    
    # Preparar dados para exibição
    dados_tabela = dados_selecionados.copy()
    dados_tabela['MES'] = dados_tabela['MES_NOME']
    
    # Selecionar colunas para exibir
    colunas_exibir = ['MES'] + [col for col in ['D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7'] 
                                if dados_tabela[col].sum() > 0]
    dados_exibir = dados_tabela[colunas_exibir]

    # Formatar valores monetários
    for col in colunas_exibir[1:]:  # Pular a coluna MES
        dados_exibir[col] = dados_exibir[col].apply(formatar_moeda)

    # Renomear colunas com nomes descritivos
    dados_exibir = dados_exibir.rename(columns=TIPOS_DESPESAS)

    # Exibir tabela
    st.dataframe(dados_exibir, use_container_width=True)

    
    # Comparação entre senadores (se mais de um senador)
    if len(senadores) > 1:
        st.markdown("---")
        st.subheader("Comparação entre Senadores")
        
        senadores_comparar = st.multiselect(
            "Selecione os senadores para comparar:",
            senadores,
            default=[senador_selecionado]
        )
        
        if len(senadores_comparar) > 1:
            fig_comparacao = go.Figure()
            
            for senador in senadores_comparar:
                if ano_selecionado in dados[senador]:
                    dados_senador = dados[senador][ano_selecionado]
                    fig_comparacao.add_trace(go.Scatter(
                        x=dados_senador['MES'],
                        y=dados_senador[tipo_despesa],
                        mode='lines+markers',
                        name=senador,
                        line=dict(width=3),
                        marker=dict(size=8)
                    ))
            
            fig_comparacao.update_layout(
                title=f"Comparação - {TIPOS_DESPESAS[tipo_despesa]} - {ano_selecionado}",
                xaxis_title="Mês",
                yaxis_title="Valor (R$)",
                hovermode='x unified',
                template='plotly_white'
            )
            
            st.plotly_chart(fig_comparacao, use_container_width=True)
    
    # Informações sobre os dados
    st.sidebar.markdown("---")
    st.sidebar.subheader("Informações")
    st.sidebar.info(f"Total de senadores: {len(senadores)}")

if __name__ == "__main__":
    main()