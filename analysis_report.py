import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import os
import locale
from PIL import Image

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
    page_title="Relatório - Despesas Parlamentares",
    layout="wide",
    initial_sidebar_state="expanded",
    page_icon="🏛️"
)

def aplicar_estilos(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

def gerar_painel_indicador(label, valor, prefixo=""):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{prefixo} {valor}</div>
    </div>
    """, unsafe_allow_html=True)

# Tipos de despesas
CLASSIFICACOES_GASTOS = {
    'D1': 'Aluguel de imóveis para escritório político',
    'D2': 'Material de consumo para escritório político',
    'D3': 'Consultorias, assessorias e serviços técnicos',
    'D4': 'Divulgação da atividade parlamentar',
    'D5': 'Locomoção, hospedagem e alimentação',
    'D6': 'Passagens aéreas, aquáticas e terrestres',
    'D7': 'Serviços de Segurança Privada'
}

ROTULOS_MESES = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']

# Cores para os gráficos
ESQUEMA_CORES_GASTOS = {
    'D1': '#FF6B6B',
    'D2': '#4ECDC4', 
    'D3': '#45B7D1',
    'D4': '#96CEB4',
    'D5': '#FFEAA7',
    'D6': '#DDA0DD',
    'D7': '#98D8C8'
}

@st.cache_data
def carregar_planilhas_parlamentar(caminho_arquivo):
    try:
        if not os.path.exists(caminho_arquivo):
            return {}
            
        xls = pd.ExcelFile(caminho_arquivo)
        dados_senador = {}
        
        for aba in xls.sheet_names:
            try:
                # Filtrar apenas abas que são anos (números)
                if aba.strip() and (aba.isdigit() or aba.replace('.', '').isdigit()):
                    df = pd.read_excel(caminho_arquivo, sheet_name=aba)
                    if df is not None and not df.empty:
                        dados_senador[aba] = df
            except Exception as e:
                st.warning(f"Erro ao carregar aba '{aba}': {e}")
                continue
        return dados_senador
    except Exception as e:
        st.error(f"Erro ao carregar arquivo {caminho_arquivo}: {e}")
        return {}

@st.cache_data
def carregar_inventario_completo(diretorio_informacoes):
    todos_dados = {}
    if not os.path.exists(diretorio_informacoes):
        return {}
    arquivos_xlsx = [f for f in os.listdir(diretorio_informacoes) if f.endswith('.xlsx')]
    for arquivo in arquivos_xlsx:
        nome_senador = arquivo.replace('.xlsx', '')
        caminho_completo = os.path.join(diretorio_informacoes, arquivo)
        dados_senador = carregar_planilhas_parlamentar(caminho_completo)
        if dados_senador:
            todos_dados[nome_senador] = dados_senador
    return todos_dados

def buscar_foto_parlamentar(nome_senador, pasta_imagens="./imagens_senadores"):
    """Carrega a imagem do senador se disponível"""
    try:
        # Tentar diferentes formatos de imagem
        for ext in ['.jpg', '.jpeg', '.png', '.webp']:
            caminho_imagem = os.path.join(pasta_imagens, f"{nome_senador}{ext}")
            if os.path.exists(caminho_imagem):
                return Image.open(caminho_imagem)
        return None
    except Exception as e:
        st.warning(f"Erro ao carregar imagem para {nome_senador}: {e}")
        return None

def converter_para_real(valor):
    try:
        if pd.isna(valor) or valor == 0:
            return "R$ 0,00"
        return f"R$ {valor:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
    except:
        return f"R$ {valor:.2f}"

def somar_despesa_anual(df, tipos_despesas):
    """Calcula o total gasto no ano para todas as despesas"""
    total = 0
    for tipo in tipos_despesas:
        if tipo in df.columns:
            total += df[tipo].sum()
    return total

def existe_gastos_no_periodo(dados_senador, ano, tipos_despesas):
    """Verifica se o senador tem gastos no ano especificado"""
    if ano is None or ano not in dados_senador:
        return False
    
    try:
        df = dados_senador[ano]
        if df is None or df.empty:
            return False
            
        for tipo in tipos_despesas:
            if tipo in df.columns and df[tipo].sum() > 0:
                return True
        return False
    except Exception:
        return False

def possui_item_especifico(dados_senador, ano, tipo_despesa):
    """Verifica se o senador tem a despesa específica no ano"""
    if ano is None or ano not in dados_senador:
        return False
    
    try:
        df = dados_senador[ano]
        if df is None or df.empty:
            return False
        
        return tipo_despesa in df.columns and df[tipo_despesa].sum() > 0
    except Exception:
        return False

def montar_grafico_comparativo(dados_senador, senador_nome, anos_selecionados, tipo_despesa):
    if len(anos_selecionados) < 2:
        return None

    fig = go.Figure()

    for ano in sorted(anos_selecionados):
        if ano in dados_senador:
            df = dados_senador[ano]
            if tipo_despesa in df.columns:
                df['MES_NOME'] = df['MES'].apply(lambda x: ROTULOS_MESES[x - 1] if 1 <= x <= 12 else str(x))
                valores = df[tipo_despesa]

                fig.add_trace(go.Scatter(
                    x=df['MES_NOME'],
                    y=valores,
                    mode='lines+markers',
                    name=f'{ano}',
                    line=dict(width=3),
                    marker=dict(size=8)
                ))

    fig.update_layout(
        title=f"Comparação Anual - {senador_nome}<br>{CLASSIFICACOES_GASTOS[tipo_despesa]}",
        xaxis_title="Mês",
        yaxis_title="Valor (R$)",
        template="plotly_dark",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        height=500,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        font=dict(color="#EEEEEE")
    )

    fig.update_xaxes(categoryorder='array', categoryarray=ROTULOS_MESES, showgrid=False)
    fig.update_yaxes(showgrid=True, gridcolor='#393E46')

    return fig


def ranquear_parlamentares(dados, ano, tipo_ranking="top"):
    """Calcula ranking dos senadores por gastos totais"""
    ranking = []
    
    for senador, dados_senador in dados.items():
        if ano in dados_senador:
            df = dados_senador[ano]
            total_gasto = somar_despesa_anual(df, CLASSIFICACOES_GASTOS.keys())
            if total_gasto > 0:
                ranking.append({
                    'Senador': senador,
                    'Total_Gasto': total_gasto,
                    'Total_Formatado': converter_para_real(total_gasto)
                })
    
    reverse_order = True if tipo_ranking == "top" else False
    ranking.sort(key=lambda x: x['Total_Gasto'], reverse=reverse_order)
    
    return ranking

def exibir_placar_gastos(dados, ano, tipo_ranking="top", limite=10):
    """Cria dashboard de ranking de senadores"""
    titulo = "Ranking dos Maiores Gastos" if tipo_ranking == "top" else "Economia (Menores Despesas Declaradas)"
    
    ranking = ranquear_parlamentares(dados, ano, tipo_ranking)
    
    if not ranking:
        st.warning(f"Sem informações encontradas para {ano}")
        return
    
    # Limitar resultados
    ranking_limitado = ranking[:limite]
    
    # Criar DataFrame para visualização
    df_ranking = pd.DataFrame(ranking_limitado)
    
    # Tabela detalhada
    st.subheader("Ranking Detalhado")
    df_exibir = df_ranking[['Senador', 'Total_Formatado']].copy()
    df_exibir.columns = ['Senador', 'Total Gasto']
    df_exibir.index = range(1, len(df_exibir) + 1)
    st.dataframe(df_exibir, use_container_width=True)

def construir_grafico_distribuicao(df_senador, tipos_despesas):
    """Cria gráfico de pizza com distribuição das despesas"""
    dados_pizza = []
    
    for codigo, descricao in tipos_despesas.items():
        if codigo in df_senador.columns:
            total = df_senador[codigo].sum()
            if total > 0:
                dados_pizza.append({
                    'Despesa': descricao,
                    'Codigo': codigo,
                    'Valor': total,
                    'Percentual': 0  # Será calculado depois
                })
    
    if not dados_pizza:
        return None
    
    # Calcular percentuais
    total_geral = sum(item['Valor'] for item in dados_pizza)
    for item in dados_pizza:
        item['Percentual'] = (item['Valor'] / total_geral) * 100
    
    # Ordenar por valor decrescente
    dados_pizza.sort(key=lambda x: x['Valor'], reverse=True)
    
    # Criar gráfico
    fig = go.Figure(data=[go.Pie(
        labels=[item['Despesa'] for item in dados_pizza],
        values=[item['Valor'] for item in dados_pizza],
        hole=0.3,
        marker_colors=[ESQUEMA_CORES_GASTOS.get(item['Codigo'], '#95a5a6') for item in dados_pizza],
        textinfo='label+percent',
        textposition='outside',
        hovertemplate='<b>%{label}</b><br>Valor: R$ %{value:,.2f}<br>Percentual: %{percent}<extra></extra>'
    )])
    
    fig.update_layout(
        title="Distribuição das Despesas",
        font=dict(size=12, color="#EEEEEE"),
        height=500,
        template="plotly_dark",
        paper_bgcolor='rgba(0,0,0,0)',
        showlegend=True,
        legend=dict(
            orientation="v",
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.01
        )
    )
    
    return fig

def gerar_barras_comparativas(dados_senadores, ano, tipos_despesas):
    """Cria gráfico de barras comparativo entre senadores"""
    dados_grafico = []
    
    for senador, dados_senador in dados_senadores.items():
        if ano in dados_senador:
            df = dados_senador[ano]
            for codigo, descricao in tipos_despesas.items():
                if codigo in df.columns:
                    total = df[codigo].sum()
                    if total > 0:
                        dados_grafico.append({
                            'Senador': senador,
                            'Despesa': descricao,
                            'Codigo': codigo,
                            'Valor': total
                        })
    
    if not dados_grafico:
        return None
    
    df_grafico = pd.DataFrame(dados_grafico)
    
    fig = px.bar(
        df_grafico,
        x='Senador',
        y='Valor',
        color='Despesa',
        title=f'Comparação de Despesas entre Senadores - {ano}',
        labels={'Valor': 'Valor (R$)', 'Senador': 'Senadores'},
        color_discrete_map={desc: ESQUEMA_CORES_GASTOS.get(code, '#95a5a6') 
                           for code, desc in tipos_despesas.items()}
    )
    
    fig.update_layout(
        height=600,
        xaxis_tickangle=-45,
        showlegend=True,
        template="plotly_dark",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color="#EEEEEE"),
        legend=dict(
            orientation="v",
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.01
        )
    )
    fig.update_yaxes(gridcolor='#393E46')
    
    return fig

def executar_relatorio():
    st.title("Painel de Análise de Despesas Parlamentares")
    st.markdown("---")

    diretorio_informacoes = "./dados_senadores"
    base_de_dados_bruta = carregar_inventario_completo(diretorio_informacoes)

    if not base_de_dados_bruta:
        st.error("Sem informações encontradas. Confirme se o diretório './dados_senadores' existe e contém arquivos .xlsx")
        return

    st.sidebar.header("Filtros")

    # Passo 1: Seleção da Despesa
    tipo_despesa = st.sidebar.selectbox(
        "Selecione o Tipo de Despesa:",
        options=list(CLASSIFICACOES_GASTOS.keys()),
        format_func=lambda x: CLASSIFICACOES_GASTOS[x]
    )

    # Passo 2: Seleção do Ano - incluir todos os anos disponíveis
    anos_disponiveis = sorted({ano for senador in base_de_dados_bruta.values() for ano in senador.keys() if ano is not None})
    
    if not anos_disponiveis:
        st.error("Nenhum ano disponível encontrado nos dados.")
        return
    
    ano_selecionado = st.sidebar.selectbox("Selecione o Ano:", anos_disponiveis)

    # Passo 3: Filtrar senadores que possuem a despesa específica no ano selecionado
    senadores_disponiveis = []
    for nome_senador, dados_senador in base_de_dados_bruta.items():
        if nome_senador and dados_senador and possui_item_especifico(dados_senador, ano_selecionado, tipo_despesa):
            senadores_disponiveis.append(nome_senador)
    
    senadores_disponiveis = sorted([s for s in senadores_disponiveis if s is not None])
    
    if not senadores_disponiveis:
        st.error(f"Nenhum senador possui a despesa '{CLASSIFICACOES_GASTOS[tipo_despesa]}' no ano {ano_selecionado}")
        return

    senador_selecionado = st.sidebar.selectbox("Selecione o Senador:", senadores_disponiveis)

    # Comparação Anual
    st.sidebar.markdown("---")
    st.sidebar.subheader("Comparação Anual")
    
    # Obter anos disponíveis para o senador selecionado
    anos_senador = []
    if senador_selecionado in base_de_dados_bruta:
        anos_senador = sorted([ano for ano in base_de_dados_bruta[senador_selecionado].keys() 
                              if possui_item_especifico(base_de_dados_bruta[senador_selecionado], ano, tipo_despesa)])
    
    if len(anos_senador) > 1:
        anos_comparacao = st.sidebar.multiselect(
            "Selecione os anos para comparação:",
            options=anos_senador,
            default=[ano_selecionado] if ano_selecionado in anos_senador else []
        )
    else:
        anos_comparacao = []
        st.sidebar.info("Apenas um ano disponível para comparação")

    # Dashboards Específicos
    st.sidebar.markdown("---")
    st.sidebar.subheader("Dashboards Específicos")
    
    dashboard_tipo = st.sidebar.selectbox(
        "Selecione o Dashboard:",
        options=["Nenhum", "Ranking dos Maiores Gastos", "Economia (Menores Despesas Declaradas)"],
        index=0
    )

    # Verificar se o senador selecionado tem dados válidos
    if not senador_selecionado or senador_selecionado not in base_de_dados_bruta or ano_selecionado not in base_de_dados_bruta[senador_selecionado]:
        st.error("Dados do senador não encontrados para o ano selecionado.")
        return

    # Dados do senador selecionado
    df_senador = base_de_dados_bruta[senador_selecionado][ano_selecionado]
    
    # Verificar se o DataFrame não está vazio
    if df_senador is None or df_senador.empty:
        st.error("Dados do senador estão vazios para o ano selecionado.")
        return

    df_senador['MES_NOME'] = df_senador['MES'].apply(lambda x: ROTULOS_MESES[x - 1] if 1 <= x <= 12 else str(x))

    # Exibir dashboard específico se selecionado
    if dashboard_tipo == "Ranking dos Maiores Gastos":
        st.header("Dashboard - Ranking dos Maiores Gastos")
        exibir_placar_gastos(base_de_dados_bruta, ano_selecionado, "top")
        st.markdown("---")
    elif dashboard_tipo == "Economia (Menores Despesas Declaradas)":
        st.header("Dashboard - Economia (Menores Despesas Declaradas)")
        exibir_placar_gastos(base_de_dados_bruta, ano_selecionado, "economia")
        st.markdown("---")

    # Carregar CSS
    aplicar_estilos("style.css")

    # Header com informações do senador (Hero Section)
    col_header1, col_header2 = st.columns([1, 5])
    
    with col_header1:
        # Tentar carregar e exibir imagem do senador
        imagem = buscar_foto_parlamentar(senador_selecionado)
        if imagem:
            st.image(imagem, width=150, caption=senador_selecionado)
        else:
            st.info(f"Imagem não encontrada para {senador_selecionado}")
    
    with col_header2:
        st.title(f"{senador_selecionado}")
        st.markdown(f"### 📅 Ano de Referência: {ano_selecionado}")
        
        # Calcular total geral de todas as despesas
        total_geral = somar_despesa_anual(df_senador, CLASSIFICACOES_GASTOS.keys())
        gerar_painel_indicador("Custo Total Anual", converter_para_real(total_geral).replace("R$ ", ""), "R$")

    st.markdown("---")

    # Tabs para organização
    tab1, tab2, tab3 = st.tabs(["📊 Visão Geral", "💰 Detalhes da Despesa", "🔄 Comparativo"])

    with tab1:
        st.subheader("Visão Geral dos Gastos")
        
        col_pizza1, col_pizza2 = st.columns([2, 1])
        
        with col_pizza1:
            fig_pizza = construir_grafico_distribuicao(df_senador, CLASSIFICACOES_GASTOS)
            if fig_pizza:
                st.plotly_chart(fig_pizza, use_container_width=True)
            else:
                st.info("Nenhuma despesa encontrada para criar o gráfico de pizza.")
        
        with col_pizza2:
            st.markdown("#### Resumo Detalhado")
            resumo_despesas = []
            for codigo, descricao in CLASSIFICACOES_GASTOS.items():
                if codigo in df_senador.columns:
                    total_despesa = df_senador[codigo].sum()
                    if total_despesa > 0:
                        resumo_despesas.append({
                            'Despesa': descricao,
                            'Total': converter_para_real(total_despesa),
                            'Valor_Num': total_despesa
                        })
            
            if resumo_despesas:
                df_resumo = pd.DataFrame(resumo_despesas)
                df_resumo = df_resumo.sort_values('Valor_Num', ascending=False)
                st.dataframe(
                    df_resumo[['Despesa', 'Total']], 
                    use_container_width=True, 
                    hide_index=True,
                    height=400
                )

    with tab2:
        st.subheader(f"Análise: {CLASSIFICACOES_GASTOS[tipo_despesa]}")
        
        # Métricas da despesa específica
        valores_despesa = df_senador[tipo_despesa] if tipo_despesa in df_senador.columns else pd.Series([0] * len(df_senador))
        
        col1, col2, col3 = st.columns(3)
        with col1:
            gerar_painel_indicador("Total da Despesa", converter_para_real(valores_despesa.sum()).replace("R$ ", ""), "R$")
        with col2:
            gerar_painel_indicador("Média Mensal", converter_para_real(valores_despesa.mean()).replace("R$ ", ""), "R$")
        with col3:
            gerar_painel_indicador("Máximo Mensal", converter_para_real(valores_despesa.max()).replace("R$ ", ""), "R$")

        st.markdown("<br>", unsafe_allow_html=True)
        
        # Gráfico da evolução mensal
        fig_evolucao = go.Figure()
        fig_evolucao.add_trace(go.Scatter(
            x=df_senador['MES_NOME'],
            y=valores_despesa,
            mode='lines+markers',
            name=senador_selecionado,
            line=dict(width=3, color=ESQUEMA_CORES_GASTOS.get(tipo_despesa, '#00ADB5')),
            marker=dict(size=8, color='#EEEEEE', line=dict(width=2, color='#00ADB5'))
        ))
        fig_evolucao.update_layout(
            title=f"Variação Mensal da Despesa: {CLASSIFICACOES_GASTOS[tipo_despesa]}",
            xaxis_title="Mês",
            yaxis_title="Valor (R$)",
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            height=400,
            font=dict(color="#EEEEEE")
        )
        fig_evolucao.update_yaxes(gridcolor='#393E46')
        st.plotly_chart(fig_evolucao, use_container_width=True)

        # Gráfico de Comparação Anual (se houver)
        if len(anos_comparacao) > 1:
            st.markdown("---")
            st.subheader("Comparação Histórica")

            fig_comparacao_anual = montar_grafico_comparativo(
                base_de_dados_bruta[senador_selecionado],
                senador_selecionado,
                anos_comparacao,
                tipo_despesa
            )

            if fig_comparacao_anual:
                col_fig, col_totais = st.columns([3, 1])
                
                with col_fig:
                    st.plotly_chart(fig_comparacao_anual, use_container_width=True)
                
                with col_totais:
                    st.markdown("#### Totais por Ano")
                    dados_totais_anuais = []
                    for ano in sorted(anos_comparacao):
                        df_ano = base_de_dados_bruta[senador_selecionado].get(ano, pd.DataFrame())
                        if tipo_despesa in df_ano:
                            total_ano = df_ano[tipo_despesa].sum()
                            dados_totais_anuais.append({
                                'Ano': ano,
                                'Total': converter_para_real(total_ano),
                                'Valor_Num': total_ano
                            })
                    if dados_totais_anuais:
                        df_tot = pd.DataFrame(dados_totais_anuais).sort_values('Valor_Num', ascending=False)
                        st.dataframe(df_tot[['Ano', 'Total']], use_container_width=True, hide_index=True)

    with tab3:
        st.subheader("Comparação entre Senadores")

        # Filtrar apenas senadores que têm a despesa específica no ano selecionado
        senadores_para_comparar = st.multiselect(
            f"Selecione os Senadores para Comparar (Despesa: {CLASSIFICACOES_GASTOS[tipo_despesa]}):",
            options=senadores_disponiveis,
            default=[senador_selecionado] if senador_selecionado in senadores_disponiveis else []
        )

        if len(senadores_para_comparar) > 1:
            # Criar dados para comparação
            dados_selecionados = {s: base_de_dados_bruta[s] for s in senadores_para_comparar}
            
            # Gráfico de comparação da despesa específica
            fig_comp = go.Figure()
            dados_comparacao = []
            
            for senador in senadores_para_comparar:
                df = base_de_dados_bruta[senador][ano_selecionado]
                df['MES_NOME'] = df['MES'].apply(lambda x: ROTULOS_MESES[x - 1] if 1 <= x <= 12 else str(x))
                
                valores_senador = df[tipo_despesa] if tipo_despesa in df.columns else pd.Series([0] * len(df))
                
                fig_comp.add_trace(go.Scatter(
                    x=df['MES_NOME'],
                    y=valores_senador,
                    mode='lines+markers',
                    name=senador,
                    line=dict(width=2),
                    marker=dict(size=6)
                ))
                
                dados_comparacao.append({
                    'Senador': senador,
                    'Total': converter_para_real(valores_senador.sum()),
                    'Média': converter_para_real(valores_senador.mean()),
                    'Máximo': converter_para_real(valores_senador.max()),
                    'Mínimo': converter_para_real(valores_senador.min())
                })
            
            fig_comp.update_layout(
                title=f"Comparação: {CLASSIFICACOES_GASTOS[tipo_despesa]} - {ano_selecionado}",
                xaxis_title="Mês",
                yaxis_title="Valor (R$)",
                template="plotly_dark",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                height=500,
                font=dict(color="#EEEEEE")
            )
            fig_comp.update_yaxes(gridcolor='#393E46')
            
            col_comp1, col_comp2 = st.columns([2, 1])
            
            with col_comp1:
                st.plotly_chart(fig_comp, use_container_width=True)
            
            with col_comp2:
                st.markdown("#### Estatísticas Comparativas")
                df_comparacao = pd.DataFrame(dados_comparacao)
                st.dataframe(df_comparacao, use_container_width=True, hide_index=True)

            # Gráfico de Barras Comparativo (Todas as Despesas)
            st.markdown("---")
            st.subheader("Comparação Geral de Todas as Despesas")
            fig_barras = gerar_barras_comparativas(dados_selecionados, ano_selecionado, CLASSIFICACOES_GASTOS)
            if fig_barras:
                st.plotly_chart(fig_barras, use_container_width=True)
        
        elif len(senadores_para_comparar) == 1:
            st.info("Selecione pelo menos 2 senadores para realizar a comparação.")

if __name__ == '__main__':
    executar_relatorio()