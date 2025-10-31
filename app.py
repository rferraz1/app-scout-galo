import streamlit as st
import pandas as pd
from datetime import datetime

# --- Configuração da Página ---
st.set_page_config(
    page_title="Scout Performance App",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Funções de Dados ---
def get_dados_atletas_ficticios():
    """Retorna um DataFrame com 11 atletas fictícios para teste."""
    dados = {
        'Nome': ['Lucas Almeida', 'Guilherme Santos', 'Matheus Costa', 'Renan Oliveira', 'Felipe Barros', 'Caio Martins', 'Bruno Rocha', 'Vinicius Moraes', 'Davi Pereira', 'Enzo Carvalho', 'Pedro Gomes'],
        'Posição': ['Goleiro', 'Lateral Direito', 'Zagueiro', 'Zagueiro', 'Lateral Esquerdo', 'Volante', 'Meio-campo', 'Meio-campo', 'Ponta Direita', 'Ponta Esquerda', 'Centroavante'],
        'Número': [1, 2, 3, 4, 6, 5, 8, 10, 7, 11, 9],
        'Time': ['Atlético Mineiro', 'Atlético Mineiro', 'Atlético Mineiro', 'Atlético Mineiro', 'Atlético Mineiro', 'Atlético Mineiro', 'Atlético Mineiro', 'Atlético Mineiro', 'Atlético Mineiro', 'Atlético Mineiro', 'Atlético Mineiro'],
        'Data de Nascimento': ['2005-03-10', '2004-11-22', '2005-01-15', '2005-02-28', '2004-09-05', '2006-05-20', '2005-07-11', '2004-04-30', '2006-01-25', '2005-12-01', '2004-08-19']
    }
    return pd.DataFrame(dados)

def inicializar_session_state():
    """Inicializa o estado da sessão para armazenar os dados."""
    if 'df_atletas' not in st.session_state:
        try:
            st.session_state.df_atletas = pd.read_csv('atletas.csv')
        except FileNotFoundError:
            st.session_state.df_atletas = get_dados_atletas_ficticios()

    if 'df_jogos' not in st.session_state:
        try:
            st.session_state.df_jogos = pd.read_csv('jogos_avaliacoes.csv')
        except FileNotFoundError:
            colunas = ['Jogo', 'Atleta', 'Passe_Certo', 'Passe_Errado', 'Drible_Certo', 'Drible_Errado', 
                       'Final._Certo', 'Final._Errado', 'Marcação_Certa', 'Marcação_Errada', 
                       'Posic._Certo', 'Posic._Errado', 'Nota_Final']
            st.session_state.df_jogos = pd.DataFrame(columns=colunas)
            
    if 'scout_events' not in st.session_state: st.session_state.scout_events = {}

    if 'pesos_kpis' not in st.session_state:
        st.session_state.pesos_kpis = {
            "Passe":      {"Certo": 0.10, "Errado": -0.15},
            "Drible":     {"Certo": 0.20, "Errado": -0.10},
            "Final.":     {"Certo": 0.50, "Errado": -0.20},
            "Marcação":   {"Certo": 0.30, "Errado": -0.40},
            "Posic.":     {"Certo": 0.20, "Errado": -0.20}
        }
    if 'nota_base' not in st.session_state: st.session_state.nota_base = 5.0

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
    st.markdown("Adicione, visualize, edite e gerencie os atletas do seu time.")
    tab1, tab2, tab3 = st.tabs(["Visualizar Atletas", "Adicionar Atletas", "Editar Atleta"])
    with tab1:
        st.subheader("Lista de Atletas Cadastrados")
        if not st.session_state.df_atletas.empty:
            st.dataframe(st.session_state.df_atletas, use_container_width=True)
        else:
            st.warning("Nenhum atleta cadastrado ainda.")
    with tab2:
        st.subheader("Adicionar Novo Atleta")
        with st.form("form_add_atleta", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                nome = st.text_input("Nome do Atleta")
                posicao = st.text_input("Posição")
            with col2:
                numero = st.number_input("Número da Camisa", min_value=1, max_value=99, step=1, format="%d")
                time = st.text_input("Time", value="Atlético Mineiro")
            data_nascimento = st.date_input("Data de Nascimento", value=datetime(2005, 1, 1))
            if st.form_submit_button("Adicionar Atleta"):
                if nome:
                    novo_atleta = pd.DataFrame([{'Nome': nome, 'Posição': posicao, 'Número': numero, 'Time': time, 'Data de Nascimento': str(data_nascimento.date())}])
                    st.session_state.df_atletas = pd.concat([st.session_state.df_atletas, novo_atleta], ignore_index=True)
                    salvar_dados()
                    st.success(f"Atleta {nome} adicionado com sucesso!")
                else:
                    st.error("O nome do atleta é obrigatório.")
    with tab3:
        st.subheader("Editar Informações de um Atleta")
        if not st.session_state.df_atletas.empty:
            lista_nomes = [""] + sorted(st.session_state.df_atletas['Nome'].tolist())
            atleta_para_editar = st.selectbox("Selecione o atleta para editar", options=lista_nomes)
            if atleta_para_editar:
                atleta_info = st.session_state.df_atletas[st.session_state.df_atletas['Nome'] == atleta_para_editar].iloc[0]
                with st.form("form_edit_atleta"):
                    novo_nome = st.text_input("Novo Nome", value=atleta_info['Nome'])
                    nova_posicao = st.text_input("Nova Posição", value=atleta_info['Posição'])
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
    st.markdown("Clique nos botões para registrar os eventos de cada atleta em tempo real.")

    # --- CSS  ---
    st.markdown("""
        <style>
            /* Alvo principal: o container dos valores selecionados */
            div[data-testid="stMultiSelect"] div[data-testid="stMultiSelectValues"] {
                display: none !important;
            }
            /* Fallback: tenta esconder os 'tags' individuais caso o de cima falhe */
            div[data-testid="stMultiSelect"] span[data-baseweb="tag"] {
                display: none !important;
            }
            
            /* Estilos dos botões (sem alteração) */
            div.stButton > button[kind="secondary"] { background-color: #28a745; color: white; border: 1px solid #28a745; }
            div.stButton > button[kind="secondary"]:hover { background-color: #218838; color: white; border: 1px solid #218838; }
            div.stButton > button[kind="primary"] { background-color: #dc3545; color: white; border: 1px solid #dc3545; }
            div.stButton > button[kind="primary"]:hover { background-color: #c82333; color: white; border: 1px solid #c82333; }
        </style>
    """, unsafe_allow_html=True)

    if st.session_state.df_atletas.empty:
        st.error("Nenhum atleta cadastrado. Adicione atletas na página 'Cadastro de Atletas'.")
        return

    kpis = st.session_state.pesos_kpis
    NOTA_BASE = st.session_state.nota_base

    nome_jogo = st.text_input("Identificação do Jogo", placeholder="Ex: Atlético-MG vs. Adversário - Rodada X")
    lista_nomes_atletas = sorted(st.session_state.df_atletas['Nome'].tolist())
    atletas_selecionados = st.multiselect(
        "Selecione os 11 titulares:",
        options=lista_nomes_atletas, max_selections=11, placeholder="Clique para escolher os jogadores"
    )
    st.markdown("---")

    eventos_atuais = st.session_state.get('scout_events', {})
    novos_eventos = {}
    for atleta in atletas_selecionados:
        if atleta in eventos_atuais: novos_eventos[atleta] = eventos_atuais[atleta]
        else: novos_eventos[atleta] = {f"{kpi.replace('.', '')}_{tipo}": 0 for kpi in kpis for tipo in ["Certo", "Errado"]}
    st.session_state.scout_events = novos_eventos

    if not atletas_selecionados:
        st.info("Selecione os atletas para iniciar o scout.")
        return

    cols_header = st.columns([2.5] + [1, 1] * len(kpis)); cols_header[0].write("**Atleta**")
    for i, kpi in enumerate(kpis.keys()):
        cols_header[2*i + 1].write(f"**{kpi} ✓**"); cols_header[2*i + 2].write(f"**{kpi} X**")
    st.divider()

    for atleta in st.session_state.scout_events.keys():
        cols_atleta = st.columns([2.5] + [1, 1] * len(kpis))
        cols_atleta[0].write(f"**{atleta}**")
        col_idx = 1
        for kpi in kpis.keys():
            evento_certo = f"{kpi.replace('.', '')}_Certo"
            contagem_certa = st.session_state.scout_events[atleta][evento_certo]
            if cols_atleta[col_idx].button(f"{contagem_certa}", key=f"btn_{atleta}_{evento_certo}", use_container_width=True, type="secondary"):
                st.session_state.scout_events[atleta][evento_certo] += 1
                st.rerun()
            
            evento_errado = f"{kpi.replace('.', '')}_Errado"
            contagem_errada = st.session_state.scout_events[atleta][evento_errado]
            if cols_atleta[col_idx + 1].button(f"{contagem_errada}", key=f"btn_{atleta}_{evento_errado}", use_container_width=True, type="primary"):
                st.session_state.scout_events[atleta][evento_errado] += 1
                st.rerun()
            col_idx += 2

    st.markdown("---")
    if st.button("Finalizar e Salvar Avaliações", type="primary", use_container_width=True):
        if not nome_jogo:
            st.warning("Preencha a identificação do jogo antes de salvar.")
        else:
            registros_finais = []
            for atleta, eventos in st.session_state.scout_events.items():
                nota_bruta = sum(eventos[f"{kpi.replace('.', '')}_{tipo}"] * pesos[tipo] for kpi, pesos in kpis.items() for tipo in ["Certo", "Errado"])
                nota_final = max(0.0, min(10.0, NOTA_BASE + nota_bruta))
                registro = {'Jogo': nome_jogo, 'Atleta': atleta, **eventos, 'Nota_Final': round(nota_final, 2)}
                registros_finais.append(registro)

            df_novas = pd.DataFrame(registros_finais)
            st.session_state.df_jogos = pd.concat([st.session_state.df_jogos, df_novas], ignore_index=True)
            salvar_dados()
            
            st.success(f"Avaliações do jogo '{nome_jogo}' salvas com sucesso!")
            st.dataframe(df_novas)
            st.session_state.scout_events = {}
            st.rerun()

    with st.expander("⚙️ Ajustar Pesos e Coeficientes do Modelo de Nota"):
        st.session_state.nota_base = st.number_input("Nota Base", min_value=0.0, max_value=10.0, value=st.session_state.nota_base, step=0.5)
        st.divider()
        for kpi, pesos in st.session_state.pesos_kpis.items():
            st.markdown(f"**{kpi}**"); col1, col2 = st.columns(2)
            with col1:
                pesos["Certo"] = st.number_input("Peso ✓", value=pesos["Certo"], step=0.05, format="%.2f", key=f"peso_{kpi}_certo")
            with col2:
                pesos["Errado"] = st.number_input("Peso X", value=pesos["Errado"], step=0.05, format="%.2f", key=f"peso_{kpi}_errado")
            st.divider()

# --- Lógica de Navegação ---
if pagina_selecionada == "Cadastro de Atletas":
    pagina_cadastro_atletas()
elif pagina_selecionada == "Scout por Jogo":
    pagina_scout_jogo()
elif pagina_selecionada == "Visualização Gráfica":
    st.title("Visualização Gráfica 📊")
    st.info("Funcionalidade em desenvolvimento.")