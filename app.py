import streamlit as st
import pandas as pd
from datetime import datetime
import plotly.express as px # Importa o Plotly

# --- Configuração da Página ---
st.set_page_config(
    page_title="Scout Performance App",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Lista Padrão de Posições (PARA CONSISTÊNCIA) ---
POSICOES_PADRAO = ["GK", "LAT", "ZAG", "VOL", "MEIAS", "EXT", "CA"]

# --- Funções de Dados ---
def get_dados_atletas_ficticios():
    """Retorna DataFrame com atletas fictícios usando as posições de grupo."""
    dados = {
        'Nome': ['Lucas Almeida', 'Guilherme Santos', 'Matheus Costa', 'Renan Oliveira', 'Felipe Barros', 'Caio Martins', 'Bruno Rocha', 'Vinicius Moraes', 'Davi Pereira', 'Enzo Carvalho', 'Pedro Gomes'],
        'Posição': [
            'GK',     # Goleiro
            'LAT',    # Lateral
            'ZAG',    # Zagueiro
            'ZAG',    # Zagueiro
            'LAT',    # Lateral
            'VOL',    # Volante
            'MEIAS',  # Meia
            'MEIAS',  # Meia
            'EXT',    # Extremo/Ponta
            'EXT',    # Extremo/Ponta
            'CA'      # Centroavante
        ],
        'Número': [1, 2, 3, 4, 6, 5, 8, 10, 7, 11, 9], 'Time': ['Atlético Mineiro']*11,
        'Data de Nascimento': ['2005-03-10', '2004-11-22', '2005-01-15', '2005-02-28', '2004-09-05', '2006-05-20', '2005-07-11', '2004-04-30', '2006-01-25', '2005-12-01', '2004-08-19']
    }
    return pd.DataFrame(dados)

def inicializar_session_state():
    """Inicializa o estado da sessão com as métricas e pesos por POSIÇÃO."""
    if 'df_atletas' not in st.session_state:
        try: st.session_state.df_atletas = pd.read_csv('atletas.csv')
        except FileNotFoundError: st.session_state.df_atletas = get_dados_atletas_ficticios()

    metricas = [
        "Gol", "Assistência", "Chutes", "Assist. Chute", "Roubada de Bola", "Desarme", 
        "Interceptação", "Perda", "Minutagem", "Nota Subjetiva"
    ]
    colunas_jogos = ["Jogo", "Atleta", "Posição", "Nota_Final"] + metricas

    if 'df_jogos' not in st.session_state:
        try: 
            st.session_state.df_jogos = pd.read_csv('jogos_avaliacoes.csv')
            cols_num = ["Nota_Final"] + metricas
            for col in cols_num:
                if col in st.session_state.df_jogos.columns:
                    st.session_state.df_jogos[col] = pd.to_numeric(st.session_state.df_jogos[col])
        except FileNotFoundError: st.session_state.df_jogos = pd.DataFrame(columns=colunas_jogos)
            
    if 'scout_data' not in st.session_state: st.session_state.scout_data = {}
    if 'nota_base' not in st.session_state: st.session_state.nota_base = 5.0
    
    if 'pesos_kpis' not in st.session_state:
        metricas_com_peso = metricas
        st.session_state.pesos_kpis = {pos: {met: 0.0 for met in metricas_com_peso} for pos in POSICOES_PADRAO}
        
        # --- Definir pesos padrão (EXEMPLO) ---
        st.session_state.pesos_kpis["CA"]["Gol"] = 2.0
        st.session_state.pesos_kpis["CA"]["Chutes"] = 0.1
        st.session_state.pesos_kpis["CA"]["Perda"] = -0.2
        st.session_state.pesos_kpis["CA"]["Nota Subjetiva"] = 0.5
        st.session_state.pesos_kpis["ZAG"]["Desarme"] = 0.5
        st.session_state.pesos_kpis["ZAG"]["Interceptação"] = 0.4
        st.session_state.pesos_kpis["ZAG"]["Perda"] = -0.5
        st.session_state.pesos_kpis["ZAG"]["Nota Subjetiva"] = 0.7


def salvar_dados():
    st.session_state.df_atletas.to_csv('atletas.csv', index=False)
    st.session_state.df_jogos.to_csv('jogos_avaliacoes.csv', index=False)

# --- Inicialização e Barra Lateral ---
inicializar_session_state()
st.sidebar.title("Menu de Navegação")
pagina_selecionada = st.sidebar.radio("Escolha uma página:", ["Cadastro de Atletas", "Scout por Jogo", "Visualização Gráfica"])
st.sidebar.markdown("---")
st.sidebar.info("App para avaliação de desempenho de atletas.")

# --- Página 1: Cadastro de Atletas ---
def pagina_cadastro_atletas():
    st.title("Gerenciamento de Atletas 🏃‍♂️")
    tab1, tab2, tab3 = st.tabs(["Visualizar Atletas", "Adicionar Atletas", "Editar Atleta"])
    with tab1:
        st.subheader("Lista de Atletas Cadastrados")
        if not st.session_state.df_atletas.empty:
            st.dataframe(st.session_state.df_atletas, use_container_width=True)
    with tab2:
        st.subheader("Adicionar Novo Atleta")
        with st.form("form_add_atleta", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                nome = st.text_input("Nome do Atleta")
                posicao = st.selectbox("Posição", options=POSICOES_PADRAO, index=None, placeholder="Escolha a posição")
            with col2:
                numero = st.number_input("Número da Camisa", min_value=1, max_value=99, step=1, format="%d")
                time = st.text_input("Time", value="Atlético Mineiro")
            data_nascimento = st.date_input("Data de Nascimento", value=datetime(2005, 1, 1))
            if st.form_submit_button("Adicionar Atleta"):
                if nome and posicao:
                    novo_atleta = pd.DataFrame([{'Nome': nome, 'Posição': posicao, 'Número': numero, 'Time': time, 'Data de Nascimento': str(data_nascimento.date())}])
                    st.session_state.df_atletas = pd.concat([st.session_state.df_atletas, novo_atleta], ignore_index=True)
                    salvar_dados()
                    st.success(f"Atleta {nome} adicionado com sucesso!")
                else:
                    st.error("Nome e Posição são obrigatórios.")
    with tab3:
        st.subheader("Editar Informações de um Atleta")
        if not st.session_state.df_atletas.empty:
            lista_nomes = [""] + sorted(st.session_state.df_atletas['Nome'].tolist())
            atleta_para_editar = st.selectbox("Selecione o atleta para editar", options=lista_nomes, index=0)
            if atleta_para_editar:
                atleta_info = st.session_state.df_atletas[st.session_state.df_atletas['Nome'] == atleta_para_editar].iloc[0]
                with st.form("form_edit_atleta"):
                    novo_nome = st.text_input("Novo Nome", value=atleta_info['Nome'])
                    pos_index = POSICOES_PADRAO.index(atleta_info['Posição']) if atleta_info['Posição'] in POSICOES_PADRAO else 0
                    nova_posicao = st.selectbox("Nova Posição", options=POSICOES_PADRAO, index=pos_index)
                    novo_numero = st.number_input("Novo Número", value=int(atleta_info['Número']), min_value=1, max_value=99, step=1, format="%d")
                    novo_time = st.text_input("Novo Time", value=atleta_info['Time'])
                    if st.form_submit_button("Salvar Alterações"):
                        idx = st.session_state.df_atletas.index[st.session_state.df_atletas['Nome'] == atleta_para_editar][0]
                        st.session_state.df_atletas.at[idx, 'Nome'] = novo_nome
                        st.session_state.df_atletas.at[idx, 'Posição'] = nova_posicao
                        st.session_state.df_atletas.at[idx, 'Número'] = novo_numero
                        st.session_state.df_atletas.at[idx, 'Time'] = novo_time
                        salvar_dados()
                        st.success("Informações do atleta atualizadas com sucesso!")
                        st.rerun()

# --- Página 2: Scout por Jogo ---
def pagina_scout_jogo():
    st.title("Scout de Eventos por Jogo 📝")
    st.markdown("Selecione os titulares e insira as métricas do jogo.")
    st.markdown("""<style> .stMultiSelect [data-testid="stMultiSelectValues"] { display: none !important; } </style>""", unsafe_allow_html=True)

    if st.session_state.df_atletas.empty:
        st.error("Nenhum atleta cadastrado. Adicione atletas na página 'Cadastro de Atletas'.")
        return

    metricas_evento = ["Gol", "Assistência", "Chutes", "Assist. Chute", "Roubada de Bola", "Desarme", "Interceptação", "Perda"]
    metricas_valor = ["Minutagem", "Nota Subjetiva"]
    
    nome_jogo = st.text_input("Identificação do Jogo", placeholder="Ex: Atlético-MG vs. Adversário - Rodada X")

    lista_nomes_atletas = sorted(st.session_state.df_atletas['Nome'].tolist())
    atletas_selecionados = st.multiselect(
        "Selecione os 11 titulares:",
        options=lista_nomes_atletas, max_selections=11, placeholder="Clique para escolher os jogadores"
    )
    st.markdown("---")

    data_atual = st.session_state.get('scout_data', {})
    novos_dados = {}
    for atleta in atletas_selecionados:
        if atleta in data_atual:
            novos_dados[atleta] = data_atual[atleta]
        else:
            novos_dados[atleta] = {met: 0 for met in metricas_evento}
            novos_dados[atleta]["Minutagem"] = 90
            novos_dados[atleta]["Nota Subjetiva"] = 5.0
    st.session_state.scout_data = novos_dados

    if not atletas_selecionados:
        st.info("Selecione os atletas para iniciar o scout.")
        return

    df_scout_data = pd.DataFrame.from_dict(st.session_state.scout_data, orient='index')
    df_scout_data = df_scout_data.reset_index().rename(columns={'index': 'Atleta'})
    
    column_config = {
        "Atleta": st.column_config.TextColumn(disabled=True, width="medium"),
        "Minutagem": st.column_config.NumberColumn(min_value=0, max_value=120, step=1),
        "Nota Subjetiva": st.column_config.NumberColumn(min_value=0.0, max_value=10.0, step=0.5, format="%.1f"),
    }
    for met in metricas_evento:
        column_config[met] = st.column_config.NumberColumn(min_value=0, step=1, width="small")

    st.subheader("Insira as Métricas dos Atletas")
    df_editado = st.data_editor(
        df_scout_data, column_config=column_config, hide_index=True, use_container_width=True
    )
    
    st.markdown("---")
    
    if st.button("Finalizar e Salvar Avaliações", type="primary", use_container_width=True):
        if not nome_jogo:
            st.warning("Preencha a identificação do jogo antes de salvar.")
        else:
            registros_finais = []
            dados_para_salvar = df_editado.set_index('Atleta').to_dict(orient='index')
            
            for atleta, metricas in dados_para_salvar.items():
                posicao_atleta_array = st.session_state.df_atletas.loc[st.session_state.df_atletas['Nome'] == atleta, 'Posição'].values
                if len(posicao_atleta_array) == 0:
                    st.error(f"Atleta '{atleta}' não encontrado no cadastro! Pulei o salvamento dele.")
                    continue
                posicao_atleta = posicao_atleta_array[0]
                
                if posicao_atleta not in POSICOES_PADRAO:
                    st.error(f"Posição '{posicao_atleta}' do atleta '{atleta}' não é válida. Usando 'MEIAS' como padrão.")
                    posicao_atleta = "MEIAS"
                    
                pesos = st.session_state.pesos_kpis.get(posicao_atleta)
                
                nota_bruta = 0.0
                for metrica, valor in metricas.items():
                    nota_bruta += valor * pesos.get(metrica, 0.0)
                
                nota_final = max(0.0, min(10.0, st.session_state.nota_base + nota_bruta))
                
                registro = {
                    "Jogo": nome_jogo, "Atleta": atleta, "Posição": posicao_atleta,
                    **metricas, "Nota_Final": round(nota_final, 2)
                }
                registros_finais.append(registro)

            df_novas = pd.DataFrame(registros_finais)
            st.session_state.df_jogos = pd.concat([st.session_state.df_jogos, df_novas], ignore_index=True)
            salvar_dados()
            
            st.success(f"Avaliações do jogo '{nome_jogo}' salvas com sucesso!")
            st.dataframe(df_novas)
            st.session_state.scout_data = {}
            st.rerun()

    st.markdown("---")
    with st.expander("⚙️ Ajustar Pesos e Coeficientes do Modelo de Nota"):
        st.subheader("Ajuste Fino dos Pesos por Posição")
        st.session_state.nota_base = st.number_input(
            "Nota Base (valor inicial de todo atleta)",
            min_value=0.0, max_value=10.0, 
            value=st.session_state.nota_base, step=0.5, key="nota_base_input"
        )
        st.divider()
        
        posicoes_tabs = st.tabs(POSICOES_PADRAO)
        
        for i, pos_tab in enumerate(posicoes_tabs):
            pos_grupo = POSICOES_PADRAO[i]
            with pos_tab:
                st.markdown(f"**Editando pesos para: {pos_grupo}**")
                metricas_com_peso = list(st.session_state.pesos_kpis[pos_grupo].keys())
                for metrica in metricas_com_peso:
                    st.session_state.pesos_kpis[pos_grupo][metrica] = st.number_input(
                        f"Peso: {metrica}",
                        value=st.session_state.pesos_kpis[pos_grupo][metrica],
                        step=0.1, format="%.2f", key=f"peso_{pos_grupo}_{metrica}"
                    )
                st.divider()

# --- PÁGINA 3: VISUALIZAÇÃO GRÁFICA (COM GRÁFICO DE COLUNAS) ---
def pagina_visualizacao_grafica():
    st.title("Visualização Gráfica 📊")
    st.markdown("Analise a evolução dos atletas e do time ao longo das rodadas.")

    if st.session_state.df_jogos.empty:
        st.warning("Nenhum dado de jogo foi salvo ainda. Faça um scout primeiro na página 'Scout por Jogo'.")
        return

    if 'Posição' not in st.session_state.df_jogos.columns:
        st.error("Erro: Os dados de jogos salvos (jogos_avaliacoes.csv) estão desatualizados e não contêm a coluna 'Posição'.")
        st.info("Por favor, delete o arquivo 'jogos_avaliacoes.csv' da pasta do projeto e reinicie o app. Em seguida, salve um novo scout.")
        return

    st.subheader("Filtros de Análise")
    metricas_disponiveis = ["Nota_Final"] + [
        "Gol", "Assistência", "Chutes", "Assist. Chute", "Roubada de Bola", "Desarme", 
        "Interceptação", "Perda", "Minutagem", "Nota Subjetiva"
    ]
    
    col1, col2 = st.columns(2)
    with col1:
        tipo_analise = st.selectbox("Analisar por:", ["Atleta Individual", "Grupo de Posição", "Time Inteiro"])
    with col2:
        metrica_selecionada = st.selectbox("Métrica para analisar:", metricas_disponiveis)

    selecao = []
    if tipo_analise == "Atleta Individual":
        nomes_unicos = sorted(st.session_state.df_jogos['Atleta'].unique())
        selecao = st.multiselect("Selecione os Atletas:", options=nomes_unicos, default=nomes_unicos[:1] if nomes_unicos else [])
    
    elif tipo_analise == "Grupo de Posição":
        selecao = st.multiselect("Selecione os Grupos:", options=POSICOES_PADRAO, default=["CA", "EXT"])

    st.markdown("---")
    
    df_plot = pd.DataFrame()
    titulo_grafico = ""
    fig = None

    try:
        if tipo_analise == "Atleta Individual":
            if not selecao: st.info("Selecione pelo menos um atleta para visualizar."); return
            df_plot = st.session_state.df_jogos[st.session_state.df_jogos['Atleta'].isin(selecao)]
            titulo_grafico = f"Desempenho: {metrica_selecionada} (Individual)"
            # MUDANÇA: px.line para px.bar
            fig = px.bar(df_plot, x='Jogo', y=metrica_selecionada, color='Atleta', title=titulo_grafico, barmode='group')

        elif tipo_analise == "Grupo de Posição":
            if not selecao: st.info("Selecione pelo menos um grupo de posição para visualizar."); return
            df_filtrado_pos = st.session_state.df_jogos[st.session_state.df_jogos['Posição'].isin(selecao)]
            df_plot = df_filtrado_pos.groupby(['Jogo', 'Posição'])[metrica_selecionada].mean(numeric_only=True).reset_index()
            titulo_grafico = f"Desempenho Médio: {metrica_selecionada} (por Posição)"
            # MUDANÇA: px.line para px.bar
            fig = px.bar(df_plot, x='Jogo', y=metrica_selecionada, color='Posição', title=titulo_grafico, barmode='group')

        elif tipo_analise == "Time Inteiro":
            df_plot = st.session_state.df_jogos.groupby('Jogo')[metrica_selecionada].mean(numeric_only=True).reset_index()
            titulo_grafico = f"Desempenho Médio do Time: {metrica_selecionada}"
            # MUDANÇA: px.line para px.bar
            fig = px.bar(df_plot, x='Jogo', y=metrica_selecionada, title=titulo_grafico)
        
        if fig and not df_plot.empty:
            fig.update_layout(xaxis_title="Rodada / Jogo", yaxis_title=metrica_selecionada.replace("_", " "), legend_title="Seleção")
            st.plotly_chart(fig, use_container_width=True)
        else:
            if not selecao and tipo_analise != "Time Inteiro":
                pass
            else:
                st.info("Nenhum dado encontrado para os filtros selecionados.")
            
    except Exception as e:
        st.error(f"Ocorreu um erro ao gerar o gráfico: {e}")
        st.info("Isso pode acontecer se os dados salvos estiverem em um formato antigo. Tente salvar um novo scout após deletar o 'jogos_avaliacoes.csv'.")


# --- Lógica de Navegação ---
if pagina_selecionada == "Cadastro de Atletas":
    pagina_cadastro_atletas()
elif pagina_selecionada == "Scout por Jogo":
    pagina_scout_jogo()
elif pagina_selecionada == "Visualização Gráfica":
    pagina_visualizacao_grafica()