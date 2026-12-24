"""
Aplicação Streamlit Principal - Boston Housing Neural Regression
Interface completa para demonstração interativa do modelo
UFRN - ELE 604
"""

import streamlit as st
import sys
import time
import contextlib
from pathlib import Path

# Adicionar utils ao path
sys.path.insert(0, str(Path(__file__).parent))

# MSE de cada fold, copiado das saídas do notebook (notebooks/project_main.ipynb).
# A rede simples é da primeira versão do notebook, no commit f387f58.
MSE_POR_FOLD = {
    "Simples": [9.35, 8.43, 16.28, 7.82, 10.31],
    "Base (dropout e L2)": [12.52, 10.80, 18.12, 12.53, 13.38],
    "Ajustada (Optuna)": [11.22, 8.51, 23.99, 13.29, 12.14],
}
FIGURAS = Path(__file__).parent.parent / "reports" / "figures"

# Lazy imports para evitar problemas de multiprocessing no Streamlit Cloud
def _lazy_imports():
    """Lazy import de dependências pesadas para evitar problemas de multiprocessing."""
    from utils.model_loader import load_model, get_model_info
    from utils.preprocessor import (
        preprocess_input,
        validate_features,
        get_feature_defaults,
        get_feature_ranges
    )
    return {
        'load_model': load_model,
        'get_model_info': get_model_info,
        'preprocess_input': preprocess_input,
        'validate_features': validate_features,
        'get_feature_defaults': get_feature_defaults,
        'get_feature_ranges': get_feature_ranges
    }

# Configuração da página
st.set_page_config(
    page_title="Boston Housing - Neural Regression",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ========== FUNÇÕES DE UI/UX ==========

def inject_custom_css():
    """Injeta CSS customizado para melhorar hierarquia visual e estética."""
    st.markdown("""
    <style>
    /* ========== TIPOGRAFIA E HIERARQUIA ========== */
    
    /* Títulos principais com escala visual clara */
    h1 {
        font-size: 2.5rem !important;
        font-weight: 700 !important;
        margin-bottom: 1.5rem !important;
        background: linear-gradient(90deg, #4A90E2 0%, #51CF66 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -0.02em;
    }
    
    h2 {
        font-size: 1.8rem !important;
        font-weight: 600 !important;
        margin-top: 2rem !important;
        margin-bottom: 1rem !important;
        color: #4A90E2 !important;
        border-left: 4px solid #4A90E2;
        padding-left: 1rem;
    }
    
    h3 {
        font-size: 1.4rem !important;
        font-weight: 500 !important;
        margin-top: 1.5rem !important;
        color: #51CF66 !important;
    }
    
    /* ========== ESPAÇAMENTO E LAYOUT ========== */
    
    /* Padding consistente nos containers */
    .main .block-container {
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
        padding-left: 3rem !important;
        padding-right: 3rem !important;
        max-width: 1400px !important;
    }
    
    /* ========== CARDS E CONTAINERS ========== */
    
    /* Cards com glassmorphism para métricas */
    div[data-testid="metric-container"] {
        background: rgba(30, 37, 48, 0.6) !important;
        border: 1px solid rgba(74, 144, 226, 0.3) !important;
        border-radius: 12px !important;
        padding: 1.5rem !important;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37) !important;
        backdrop-filter: blur(8px) !important;
        -webkit-backdrop-filter: blur(8px) !important;
        transition: all 0.3s ease !important;
    }
    
    div[data-testid="metric-container"]:hover {
        transform: translateY(-4px) !important;
        box-shadow: 0 12px 40px 0 rgba(74, 144, 226, 0.3) !important;
        border-color: rgba(74, 144, 226, 0.6) !important;
    }
    
    /* Expanders com estilo moderno */
    div[data-testid="stExpander"] {
        background: rgba(30, 37, 48, 0.4) !important;
        border: 1px solid rgba(74, 144, 226, 0.2) !important;
        border-radius: 8px !important;
        margin: 1rem 0 !important;
    }
    
    /* ========== BOTÕES E INTERAÇÕES ========== */
    
    /* Botões primários com hover effect */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #4A90E2 0%, #357ABD 100%) !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.75rem 2rem !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(74, 144, 226, 0.3) !important;
    }
    
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #357ABD 0%, #2868A6 100%) !important;
        box-shadow: 0 6px 20px rgba(74, 144, 226, 0.5) !important;
        transform: translateY(-2px) !important;
    }
    
    /* Botões secundários */
    .stButton > button {
        border-radius: 8px !important;
        padding: 0.6rem 1.5rem !important;
        font-weight: 500 !important;
        transition: all 0.2s ease !important;
        border: 1px solid rgba(74, 144, 226, 0.3) !important;
    }
    
    .stButton > button:hover {
        border-color: rgba(74, 144, 226, 0.6) !important;
        background: rgba(74, 144, 226, 0.1) !important;
    }
    
    /* ========== SIDEBAR APRIMORADA ========== */
    
    /* Sidebar com gradiente sutil */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1A1D29 0%, #0E1117 100%) !important;
        border-right: 1px solid rgba(74, 144, 226, 0.2) !important;
    }
    
    /* Radio buttons horizontais com espaçamento */
    div[role="radiogroup"] {
        gap: 0.5rem !important;
    }
    
    div[role="radiogroup"] label {
        background: rgba(30, 37, 48, 0.5) !important;
        border: 1px solid rgba(74, 144, 226, 0.2) !important;
        border-radius: 8px !important;
        padding: 0.8rem 1rem !important;
        transition: all 0.2s ease !important;
        cursor: pointer !important;
    }
    
    div[role="radiogroup"] label:hover {
        background: rgba(74, 144, 226, 0.15) !important;
        border-color: rgba(74, 144, 226, 0.5) !important;
    }
    
    /* Destaque da página ativa */
    div[role="radiogroup"] label[data-checked="true"] {
        background: rgba(74, 144, 226, 0.25) !important;
        border-color: #4A90E2 !important;
        box-shadow: 0 0 15px rgba(74, 144, 226, 0.3) !important;
        font-weight: 600 !important;
    }
    
    /* ========== INPUTS E SLIDERS ========== */
    
    /* ========== SLIDERS PROFISSIONAIS ========== */
    
    /* Container do slider com espaçamento adequado */
    div[data-testid="stSlider"] {
        padding: 0.75rem 0;
        margin: 0.5rem 0;
    }
    
    /* Label do slider - clean e profissional */
    div[data-testid="stSlider"] label {
        font-weight: 500 !important;
        font-size: 0.9rem !important;
        color: #E0E0E0 !important;
        margin-bottom: 0.75rem !important;
        display: block !important;
        letter-spacing: 0.01em !important;
    }
    
    /* Track do slider (trilho de fundo) */
    div[data-testid="stSlider"] [role="slider"] {
        background: transparent !important;
    }
    
    div[data-testid="stSlider"] [data-baseweb="slider"] > div:first-child {
        background: rgba(255, 255, 255, 0.1) !important;
        height: 4px !important;
        border-radius: 2px !important;
    }
    
    /* Barra de progresso preenchida (antes do thumb) */
    div[data-testid="stSlider"] [data-baseweb="slider"] > div:first-child > div:first-child {
        background: #4A90E2 !important;
        height: 4px !important;
        border-radius: 2px !important;
    }
    
    /* Thumb (handle) - quadrado minimalista */
    div[data-testid="stSlider"] [role="slider"] {
        width: 16px !important;
        height: 16px !important;
        background: #FFFFFF !important;
        border: 2px solid #4A90E2 !important;
        border-radius: 2px !important;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.3) !important;
        transition: all 0.15s ease !important;
        cursor: pointer !important;
    }
    
    /* Hover no thumb - feedback sutil */
    div[data-testid="stSlider"] [role="slider"]:hover {
        background: #4A90E2 !important;
        border-color: #6BA3E8 !important;
        box-shadow: 0 3px 8px rgba(74, 144, 226, 0.4) !important;
    }
    
    /* Active/Dragging state */
    div[data-testid="stSlider"] [role="slider"]:active {
        background: #357ABD !important;
        box-shadow: 0 2px 12px rgba(74, 144, 226, 0.6) !important;
    }
    
    /* Valor numérico do slider */
    div[data-testid="stSlider"] [data-testid="stTickBar"] {
        color: #4A90E2 !important;
        font-weight: 500 !important;
        font-size: 0.85rem !important;
    }
    
    /* Espaçamento vertical entre sliders */
    div[data-testid="stSlider"] + div[data-testid="stSlider"] {
        margin-top: 1.25rem !important;
    }
    
    /* Remove estilo do thumb padrão do Streamlit */
    div[data-testid="stSlider"] [role="slider"]::before,
    div[data-testid="stSlider"] [role="slider"]::after {
        display: none !important;
    }
    
    /* Labels dos inputs com melhor legibilidade */
    .stSlider label, .stSelectbox label {
        font-weight: 500 !important;
        color: #FAFAFA !important;
        margin-bottom: 0.5rem !important;
    }
    
    /* ========== TABELAS E DATAFRAMES ========== */
    
    /* Dataframes com estilo moderno */
    div[data-testid="stDataFrame"] {
        border-radius: 8px !important;
        overflow: hidden !important;
        border: 1px solid rgba(74, 144, 226, 0.2) !important;
    }
    
    /* ========== ALERTAS E NOTIFICAÇÕES ========== */
    
    /* Success messages */
    div[data-testid="stAlert"][data-baseweb="notification"] {
        border-radius: 8px !important;
        border-left: 4px solid #51CF66 !important;
        background: rgba(81, 207, 102, 0.1) !important;
    }
    
    /* Info messages */
    .stInfo {
        background: rgba(74, 144, 226, 0.1) !important;
        border-left: 4px solid #4A90E2 !important;
        border-radius: 8px !important;
    }
    
    /* Warning messages */
    .stWarning {
        background: rgba(255, 217, 61, 0.1) !important;
        border-left: 4px solid #FFD93D !important;
        border-radius: 8px !important;
    }
    
    /* ========== GRÁFICOS PLOTLY ========== */
    
    /* Container dos gráficos com sombra */
    .js-plotly-plot {
        border-radius: 12px !important;
        overflow: hidden !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3) !important;
    }
    
    /* ========== SCROLLBAR CUSTOMIZADA ========== */
    
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: #1E2530;
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #4A90E2;
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #357ABD;
    }
    
    /* ========== ANIMAÇÕES SUAVES ========== */
    
    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(10px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .main .block-container > div {
        animation: fadeIn 0.5s ease-out;
    }
    
    /* ========== RESPONSIVIDADE ========== */
    
    @media (max-width: 768px) {
        .main .block-container {
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }
        
        h1 {
            font-size: 2rem !important;
        }
        
        h2 {
            font-size: 1.5rem !important;
        }
    }
    </style>
    """, unsafe_allow_html=True)


def render_breadcrumb(current_page: str):
    """Renderiza breadcrumb de navegação."""
    pages_map = {
        "🏠 Predição Interativa": "Início > Predição",
        "📊 Métricas e Performance": "Início > Métricas",
        "🔍 Análise de Features": "Início > Análise",
        "📈 Dashboard Visual": "Início > Dashboard"
    }
    
    breadcrumb = pages_map.get(current_page, "Início")
    
    st.markdown(f"""
    <div style="
        background: rgba(30, 37, 48, 0.4);
        padding: 0.8rem 1.5rem;
        border-radius: 8px;
        border-left: 3px solid #4A90E2;
        margin-bottom: 1.5rem;
        font-size: 0.9rem;
        color: #A0A0A0;
    ">
        📍 {breadcrumb}
    </div>
    """, unsafe_allow_html=True)


@contextlib.contextmanager
def loading_state(message: str = "Carregando..."):
    """Context manager para estados de loading com spinner customizado."""
    placeholder = st.empty()
    
    with placeholder.container():
        st.markdown(f"""
        <div style="
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 3rem;
            background: rgba(30, 37, 48, 0.4);
            border-radius: 12px;
            border: 1px solid rgba(74, 144, 226, 0.3);
        ">
            <div class="loader"></div>
            <p style="margin-top: 1.5rem; color: #4A90E2; font-weight: 500;">
                {message}
            </p>
        </div>
        
        <style>
        .loader {{
            border: 4px solid rgba(74, 144, 226, 0.2);
            border-top: 4px solid #4A90E2;
            border-radius: 50%;
            width: 50px;
            height: 50px;
            animation: spin 1s linear infinite;
        }}
        
        @keyframes spin {{
            0% {{ transform: rotate(0deg); }}
            100% {{ transform: rotate(360deg); }}
        }}
        </style>
        """, unsafe_allow_html=True)
    
    try:
        yield
    finally:
        placeholder.empty()


def show_toast(message: str, icon: str = "✅", duration: int = 3):
    """Exibe toast notification customizada."""
    toast_placeholder = st.empty()
    
    toast_placeholder.markdown(f"""
    <div style="
        position: fixed;
        top: 80px;
        right: 20px;
        background: rgba(30, 37, 48, 0.95);
        border: 1px solid rgba(74, 144, 226, 0.5);
        border-radius: 8px;
        padding: 1rem 1.5rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
        z-index: 9999;
        animation: slideIn 0.3s ease-out;
        backdrop-filter: blur(10px);
    ">
        <div style="display: flex; align-items: center; gap: 0.8rem;">
            <span style="font-size: 1.5rem;">{icon}</span>
            <span style="color: #FAFAFA; font-weight: 500;">{message}</span>
        </div>
    </div>
    
    <style>
    @keyframes slideIn {{
        from {{
            transform: translateX(400px);
            opacity: 0;
        }}
        to {{
            transform: translateX(0);
            opacity: 1;
        }}
    }}
    </style>
    """, unsafe_allow_html=True)
    
    time.sleep(duration)
    toast_placeholder.empty()


def inject_high_contrast_mode():
    """Injeta CSS para modo de alto contraste."""
    st.markdown("""
    <style>
    :root {
        --primary-color: #FFFFFF !important;
        --background-color: #000000 !important;
        --secondary-background-color: #1A1A1A !important;
        --text-color: #FFFFFF !important;
    }
    
    .main {
        background-color: #000000 !important;
    }
    
    section[data-testid="stSidebar"] {
        background: #1A1A1A !important;
    }
    
    h1, h2, h3, p, span, div {
        color: #FFFFFF !important;
        text-shadow: 1px 1px 2px #000000;
    }
    
    div[data-testid="metric-container"] {
        border: 2px solid #FFFFFF !important;
        background: #1A1A1A !important;
    }
    
    .stButton > button {
        border: 2px solid #FFFFFF !important;
        color: #FFFFFF !important;
    }
    
    .stSlider > div > div > div > div {
        background: #FFFFFF !important;
    }
    </style>
    """, unsafe_allow_html=True)



# Inicializar session state
if 'model_loaded' not in st.session_state:
    st.session_state.model_loaded = False
if 'model' not in st.session_state:
    st.session_state.model = None
if 'model_info' not in st.session_state:
    st.session_state.model_info = None

def main():
    """Aplicação principal do Streamlit."""
    
    # Injetar CSS customizado
    inject_custom_css()
    
    # Título principal
    st.title("🏠 Análise de Generalização em Redes Neurais")
    st.markdown("### Regressão de Preços - Boston Housing Dataset")
    st.markdown("**UFRN - Engenharia Elétrica - ELE 604**")
    
    # Sidebar
    with st.sidebar:
        st.title("📊 Navegação")
        st.markdown("---")
        
        st.markdown("""
        ### 📋 Sobre o Projeto
        
        Compara três redes neurais no dataset Boston Housing: uma **simples**, uma 
        **base**, com dropout e L2, e uma **ajustada** com Optuna.
        
        **Tecnologias:**
        - PyTorch
        - Optuna (Bayesian Optimization)
        - K-Fold Cross-Validation
        - Streamlit
        
        **Autor:** Cauã Vitor Figueredo Silva  
        **Orientador:** Prof. Dr. Allan de Medeiros Martins
        """)
        
        st.markdown("---")
        
        # Seleção de página
        page = st.radio(
            "🎯 Páginas Disponíveis",
            [
                "🏠 Predição Interativa",
                "📊 Métricas e Performance",
                "🔍 Análise de Features",
                "📈 Dashboard Visual"
            ],
            index=0,
            key="navigation_radio"
        )
        
        # Modo de alto contraste
        st.markdown("---")
        if 'high_contrast_mode' not in st.session_state:
            st.session_state.high_contrast_mode = False
        
        high_contrast = st.toggle(
            "🔆 Modo Alto Contraste", 
            value=st.session_state.high_contrast_mode, 
            key="high_contrast_toggle"
        )
        if high_contrast != st.session_state.high_contrast_mode:
            st.session_state.high_contrast_mode = high_contrast
            st.rerun()
        
        # Aplicar modo alto contraste
        if st.session_state.high_contrast_mode:
            inject_high_contrast_mode()
        
        st.markdown("---")
        
        st.markdown("""
        ### 📊 Modelo Usado nas Predições
        
        - **Arquitetura:** MLP base (13 → 64 → 32 → 1)
        - **MSE (5 folds):** 13.47 ± 2.47
        - **R² (5 folds):** 0.837
        
        A comparação com as outras redes está em Métricas e Performance.
        """)
    
    # Carregar modelo (lazy)
    if not st.session_state.model_loaded:
        with loading_state("🔄 Carregando modelo..."):
            try:
                imports = _lazy_imports()
                model = imports['load_model']()
                model_info = imports['get_model_info']()
                
                st.session_state.model = model
                st.session_state.model_info = model_info
                st.session_state.model_loaded = True
                
                # Card de sucesso com posicionamento ajustado (3cm abaixo)
                st.markdown("""
                <div style="
                    margin-top: 3rem;
                    padding: 1rem 1.5rem;
                    background: rgba(81, 207, 102, 0.15);
                    border: 1px solid rgba(81, 207, 102, 0.5);
                    border-radius: 8px;
                    border-left: 4px solid #51CF66;
                ">
                    <div style="display: flex; align-items: center; gap: 0.8rem;">
                        <span style="font-size: 1.5rem;">✅</span>
                        <span style="color: #51CF66; font-weight: 600; font-size: 1rem;">Modelo carregado com sucesso!</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            except Exception as e:
                st.error(f"❌ Erro ao carregar modelo: {e}")
                st.info("💡 Certifique-se de que o modelo foi treinado e salvo em `models/best_model_fold.pth`")
                st.stop()
    
    # Navegação de páginas
    if page == "🏠 Predição Interativa":
        _show_prediction_page()
    elif page == "📊 Métricas e Performance":
        _show_metrics_page()
    elif page == "🔍 Análise de Features":
        _show_features_page()
    elif page == "📈 Dashboard Visual":
        _show_dashboard_page()

def _show_prediction_page():
    """Página de predição interativa."""
    import torch
    
    # Breadcrumb
    render_breadcrumb("🏠 Predição Interativa")
    
    # Hero section
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, rgba(74, 144, 226, 0.2), rgba(81, 207, 102, 0.2));
        padding: 2.5rem;
        border-radius: 16px;
        border: 1px solid rgba(74, 144, 226, 0.3);
        margin-bottom: 2rem;
        text-align: center;
    ">
        <h1 style="margin: 0; font-size: 2.2rem;">🏠 Preditor de Preços</h1>
        <p style="
            margin: 1rem 0 0 0;
            font-size: 1.1rem;
            color: #A0A0A0;
        ">
            Configure as características do imóvel e obtenha uma estimativa de preço em tempo real
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Obter imports
    imports = _lazy_imports()
    
    # Exibir informações do modelo
    model_info = st.session_state.model_info
    with st.expander("ℹ️ Informações do Modelo", expanded=False):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("R²", f"{model_info.get('r2', 'N/A'):.3f}" if isinstance(model_info.get('r2'), (int, float)) else "N/A")
        with col2:
            st.metric("MSE", f"{model_info.get('mse', 'N/A'):.2f}" if isinstance(model_info.get('mse'), (int, float)) else "N/A")
        with col3:
            st.metric("Fold", f"{model_info.get('fold', 'N/A')}")
    
    # Obter defaults e ranges
    defaults = imports['get_feature_defaults']()
    ranges = imports['get_feature_ranges']()
    
    # Função helper para alinhar valores com steps
    def align_value(value, min_val, max_val, step):
        """Alinha um valor com o step do slider"""
        value = max(min_val, min(max_val, value))
        if step > 0:
            value = round(value / step) * step
        return value
    
    # Cenários pré-configurados
    scenarios = {
        "Premium": {
            "CRIM": 0.1, "ZN": 25.0, "INDUS": 2.0, "CHAS": 1.0, "NOX": 0.4,
            "RM": 7.5, "AGE": 10.0, "DIS": 5.0, "RAD": 3.0, "TAX": 250.0,
            "PTRATIO": 15.0, "B": 395.0, "LSTAT": 2.0
        },
        "Econômico": {
            "CRIM": 10.0, "ZN": 0.0, "INDUS": 20.0, "CHAS": 0.0, "NOX": 0.7,
            "RM": 5.5, "AGE": 90.0, "DIS": 2.0, "RAD": 20.0, "TAX": 600.0,
            "PTRATIO": 20.0, "B": 200.0, "LSTAT": 30.0
        },
        "Médio": defaults
    }
    
    # Inicializar valores no session_state se não existirem
    for key in defaults.keys():
        if f"feature_{key}" not in st.session_state:
            # Garantir que todos os valores sejam tipos primitivos Python
            val = defaults[key]
            if isinstance(val, (int, float)):
                st.session_state[f"feature_{key}"] = float(val)
            else:
                st.session_state[f"feature_{key}"] = val
    
    # Funções de callback para atualizar valores
    def apply_premium():
        """Aplica valores do cenário Premium"""
        for key, val in scenarios["Premium"].items():
            min_val, max_val = ranges[key]
            step = 0.1 if key not in ['RAD', 'TAX', 'CHAS', 'NOX'] else (1.0 if key in ['RAD', 'TAX'] else (1.0 if key == 'CHAS' else 0.001))
            st.session_state[f"feature_{key}"] = align_value(val, min_val, max_val, step)
    
    def apply_economico():
        """Aplica valores do cenário Econômico"""
        for key, val in scenarios["Econômico"].items():
            min_val, max_val = ranges[key]
            step = 0.1 if key not in ['RAD', 'TAX', 'CHAS', 'NOX'] else (1.0 if key in ['RAD', 'TAX'] else (1.0 if key == 'CHAS' else 0.001))
            st.session_state[f"feature_{key}"] = align_value(val, min_val, max_val, step)
    
    def apply_medio():
        """Aplica valores do cenário Médio"""
        for key, val in scenarios["Médio"].items():
            min_val, max_val = ranges[key]
            step = 0.1 if key not in ['RAD', 'TAX', 'CHAS', 'NOX'] else (1.0 if key in ['RAD', 'TAX'] else (1.0 if key == 'CHAS' else 0.001))
            st.session_state[f"feature_{key}"] = align_value(val, min_val, max_val, step)
    
    # Seção de Testes Rápidos
    st.markdown("### 🚀 Testes Rápidos")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.button("🏆 Imóvel Premium", width='stretch', on_click=apply_premium, key="btn_premium_main")
    
    with col2:
        st.button("💼 Imóvel Econômico", width='stretch', on_click=apply_economico, key="btn_economico_main")
    
    with col3:
        st.button("📊 Imóvel Médio", width='stretch', on_click=apply_medio, key="btn_medio_main")
    
    # Feature descriptions
    feature_descriptions = {
        "CRIM": "Taxa de criminalidade per capita",
        "ZN": "Proporção de terrenos residenciais zoneados",
        "INDUS": "Proporção de acres comerciais não-varejo",
        "CHAS": "Limita com rio Charles (1=sim, 0=não)",
        "NOX": "Concentração de óxidos de nitrogênio",
        "RM": "Número médio de quartos por habitação",
        "AGE": "Proporção de unidades ocupadas construídas antes de 1940",
        "DIS": "Distância ponderada aos centros de emprego",
        "RAD": "Índice de acessibilidade a rodovias radiais",
        "TAX": "Taxa de imposto sobre propriedade",
        "PTRATIO": "Razão aluno-professor por cidade",
        "B": "1000(Bk − 0,63)², em que Bk é a proporção de moradores negros",
        "LSTAT": "% de população de baixa renda"
    }
    
    # Formulário de input (SEM form para permitir atualização dinâmica)
    st.markdown("---")
    st.markdown("### 📝 Características do Imóvel")
    
    col1, col2 = st.columns(2)
    
    features = {}
    
    with col1:
        st.markdown("#### Características Demográficas e Sociais")
        features['CRIM'] = st.slider(
            f"**CRIM** - {feature_descriptions['CRIM']}",
            min_value=float(ranges['CRIM'][0]),
            max_value=float(ranges['CRIM'][1]),
            value=float(st.session_state.get("feature_CRIM", defaults['CRIM'])),
            step=0.1,
            help="Taxa de criminalidade per capita",
            key="feature_CRIM"
        )
        
        features['ZN'] = st.slider(
            f"**ZN** - {feature_descriptions['ZN']}",
            min_value=float(ranges['ZN'][0]),
            max_value=float(ranges['ZN'][1]),
            value=float(st.session_state.get("feature_ZN", defaults['ZN'])),
            step=0.1,
            key="feature_ZN"
        )
        
        features['INDUS'] = st.slider(
            f"**INDUS** - {feature_descriptions['INDUS']}",
            min_value=float(ranges['INDUS'][0]),
            max_value=float(ranges['INDUS'][1]),
            value=float(st.session_state.get("feature_INDUS", defaults['INDUS'])),
            step=0.1,
            key="feature_INDUS"
        )
        
        # CHAS: usar selectbox simples sem depender de session_state para o index
        # O Streamlit gerencia o estado automaticamente pela key
        if "feature_CHAS" not in st.session_state:
            # Inicializar com valor padrão
            default_chas_val = float(defaults.get('CHAS', 0.0))
            st.session_state["feature_CHAS"] = default_chas_val
        
        # Obter valor atual do session_state
        current_chas = st.session_state.get("feature_CHAS", 0.0)
        
        # Converter para float seguro
        try:
            current_chas = float(current_chas) if current_chas is not None else 0.0
        except (TypeError, ValueError):
            current_chas = 0.0
        
        # Determinar índice (0 ou 1)
        chas_index = 1 if current_chas >= 0.5 else 0
        
        # Criar selectbox - Streamlit vai gerenciar o estado pela key
        chas_options = [0.0, 1.0]
        selected_chas = st.selectbox(
            f"**CHAS** - {feature_descriptions['CHAS']}",
            options=chas_options,
            index=chas_index,
            format_func=lambda x: "Sim" if x == 1.0 else "Não",
            key="feature_CHAS_selectbox"
        )
        
        # Atualizar session_state e features
        st.session_state["feature_CHAS"] = float(selected_chas)
        features['CHAS'] = float(selected_chas)
        
        features['NOX'] = st.slider(
            f"**NOX** - {feature_descriptions['NOX']}",
            min_value=float(ranges['NOX'][0]),
            max_value=float(ranges['NOX'][1]),
            value=float(st.session_state.get("feature_NOX", defaults['NOX'])),
            step=0.001,
            format="%.3f",
            key="feature_NOX"
        )
        
        features['RM'] = st.slider(
            f"**RM** - {feature_descriptions['RM']}",
            min_value=float(ranges['RM'][0]),
            max_value=float(ranges['RM'][1]),
            value=float(st.session_state.get("feature_RM", defaults['RM'])),
            step=0.1,
            help="Número médio de quartos (correlação positiva forte com preço)",
            key="feature_RM"
        )
        
        features['AGE'] = st.slider(
            f"**AGE** - {feature_descriptions['AGE']}",
            min_value=float(ranges['AGE'][0]),
            max_value=float(ranges['AGE'][1]),
            value=float(st.session_state.get("feature_AGE", defaults['AGE'])),
            step=0.1,
            key="feature_AGE"
        )
    
    with col2:
        st.markdown("#### Características de Localização e Infraestrutura")
        features['DIS'] = st.slider(
            f"**DIS** - {feature_descriptions['DIS']}",
            min_value=float(ranges['DIS'][0]),
            max_value=float(ranges['DIS'][1]),
            value=float(st.session_state.get("feature_DIS", defaults['DIS'])),
            step=0.1,
            key="feature_DIS"
        )
        
        features['RAD'] = st.slider(
            f"**RAD** - {feature_descriptions['RAD']}",
            min_value=float(ranges['RAD'][0]),
            max_value=float(ranges['RAD'][1]),
            value=float(st.session_state.get("feature_RAD", defaults['RAD'])),
            step=1.0,
            key="feature_RAD"
        )
        
        features['TAX'] = st.slider(
            f"**TAX** - {feature_descriptions['TAX']}",
            min_value=float(ranges['TAX'][0]),
            max_value=float(ranges['TAX'][1]),
            value=float(st.session_state.get("feature_TAX", defaults['TAX'])),
            step=1.0,
            key="feature_TAX"
        )
        
        features['PTRATIO'] = st.slider(
            f"**PTRATIO** - {feature_descriptions['PTRATIO']}",
            min_value=float(ranges['PTRATIO'][0]),
            max_value=float(ranges['PTRATIO'][1]),
            value=float(st.session_state.get("feature_PTRATIO", defaults['PTRATIO'])),
            step=0.1,
            help="Razão aluno-professor (correlação negativa com preço)",
            key="feature_PTRATIO"
        )
        
        features['B'] = st.slider(
            f"**B** - {feature_descriptions['B']}",
            min_value=float(ranges['B'][0]),
            max_value=float(ranges['B'][1]),
            value=float(st.session_state.get("feature_B", defaults['B'])),
            step=0.1,
            key="feature_B"
        )
        
        features['LSTAT'] = st.slider(
            f"**LSTAT** - {feature_descriptions['LSTAT']}",
            min_value=float(ranges['LSTAT'][0]),
            max_value=float(ranges['LSTAT'][1]),
            value=float(st.session_state.get("feature_LSTAT", defaults['LSTAT'])),
            step=0.1,
            help="% de população de baixa renda (correlação negativa mais forte)",
            key="feature_LSTAT"
        )
        
    # Botão de predição (fora do form)
    st.markdown("---")
    submitted = st.button("🔮 Prever Preço", width='stretch', type="primary")
    
    if submitted:
        # Converter features para lista na ordem correta
        feature_order = ['CRIM', 'ZN', 'INDUS', 'CHAS', 'NOX', 'RM', 'AGE', 
                        'DIS', 'RAD', 'TAX', 'PTRATIO', 'B', 'LSTAT']
        features_list = [features[f] for f in feature_order]
        
        # Validar features
        is_valid, error_msg = imports['validate_features'](features_list)
        
        if not is_valid:
            st.error(f"❌ {error_msg}")
        else:
            # Pré-processar input
            with loading_state("🔄 Processando predição..."):
                start_time = time.time()
                features_tensor = imports['preprocess_input'](features_list)
                
                # Predição
                model = st.session_state.model
                with torch.no_grad():
                    prediction = model(features_tensor)
                    price = prediction.item()  # Já está em milhares de dólares (k$)
                
                elapsed_time = (time.time() - start_time) * 1000  # em ms
            
            # Toast de sucesso
            show_toast("Predição realizada com sucesso!", "🎉", 2)
            
            # Exibir resultado
            st.markdown("---")
            st.markdown("### 💰 Resultado da Predição")
            
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.metric(
                    "Preço Predito",
                    f"${price:.2f}k",
                    help="Preço em milhares de dólares (k$)"
                )
            
            with col2:
                st.metric(
                    "Tempo de Predição",
                    f"{elapsed_time:.2f} ms",
                    help="Tempo de execução da predição"
                )
            
            with col3:
                avg_price = 22.5  # Preço médio do dataset em k$
                diff = price - avg_price
                st.metric(
                    "vs. Média",
                    f"{diff:+.2f}k",
                    help="Diferença em relação ao preço médio do dataset"
                )
            
            # Comparação visual
            st.progress(min(max(price / 50.0, 0.0), 1.0))
            st.markdown("""
            <div style="
                margin-top: 0.5rem;
                color: rgba(255, 255, 255, 0.7);
                font-size: 0.85rem;
                text-align: center;
                white-space: nowrap;
            ">
                Preço médio do dataset: <strong>~$22.5k</strong> | Range típico: <strong>$5k - $50k</strong>
            </div>
            """, unsafe_allow_html=True)
    
    # Atualizar session_state com valores dos sliders (já feito automaticamente pelas keys)

def _show_metrics_page():
    """Página de métricas e performance, com as saídas do notebook."""
    import plotly.graph_objects as go
    import pandas as pd
    
    # Breadcrumb
    render_breadcrumb("📊 Métricas e Performance")
    
    st.header("📊 Métricas e Performance")
    st.markdown("Resultados da validação cruzada 5-fold, copiados das saídas do notebook")
    
    # Tabela Comparativa
    st.markdown("### 📈 Comparativo das Três Redes")
    
    df_comparison = pd.DataFrame({
        "Rede": list(MSE_POR_FOLD),
        "MSE (média)": ["10.44", "13.47", "13.83"],
        "MSE (desvio padrão)": ["3.04", "2.47", "5.32"],
        "MAE (média)": ["$2.26k", "$2.52k", "$2.63k"],
        "R² (média)": ["0.874", "0.837", "0.836"]
    })
    st.dataframe(df_comparison, width='stretch', hide_index=True)
    
    st.info("""
    **📌 A rede mais simples teve o menor erro.** O ajuste não trouxe ganho confiável: 
    em uma rodada anterior, com a mesma semente, a rede ajustada teve MSE 13.02. A busca só testou 
    dropout a partir de 0.1, então não podia chegar à rede simples.
    """)
    
    # Gráfico K-Fold
    st.markdown("---")
    st.markdown("### 📊 Resultados por Fold (K-Fold Cross-Validation)")
    
    fig = go.Figure()
    for (rede, mses), cor in zip(MSE_POR_FOLD.items(), ['#51CF66', '#4A90E2', '#FFD93D']):
        fig.add_trace(go.Bar(
            x=[1, 2, 3, 4, 5],
            y=mses,
            name=rede,
            marker_color=cor,
            text=[f"{m:.1f}" for m in mses],
            textposition='outside'
        ))
    
    fig.update_layout(
        title="MSE por Fold (menor é melhor)",
        xaxis_title="Fold",
        yaxis_title="MSE",
        height=400,
        barmode='group',
        template="plotly_dark"
    )
    
    st.plotly_chart(fig, width='stretch')
    
    st.markdown("""
    A busca do Optuna testou 20 configurações em cerca de 2 minutos, e 10 delas foram 
    interrompidas antes do fim.
    """)

def _show_features_page():
    """Página de análise de features."""
    import plotly.graph_objects as go
    import numpy as np
    import pandas as pd
    
    # Breadcrumb
    render_breadcrumb("🔍 Análise de Features")
    
    st.header("🔍 Análise de Features")
    st.markdown("Explore a importância e correlação das features com o preço (MEDV)")
    
    # Top Correlações
    st.markdown("### 📊 Top 5 Correlações com MEDV")
    
    col1, col2 = st.columns(2)
    
    top_positive = [
        ("RM", 0.70, "Número médio de quartos"),
        ("ZN", 0.36, "Terrenos residenciais zoneados"),
        ("B", 0.33, "1000(Bk − 0,63)², em que Bk é a proporção de moradores negros"),
        ("DIS", 0.25, "Distância aos centros de emprego"),
        ("CHAS", 0.18, "Limita com rio Charles")
    ]
    
    top_negative = [
        ("LSTAT", -0.74, "% de população de baixa renda"),
        ("PTRATIO", -0.51, "Razão aluno-professor"),
        ("INDUS", -0.48, "Acres comerciais não-varejo"),
        ("TAX", -0.47, "Taxa de imposto sobre propriedade"),
        ("NOX", -0.43, "Concentração de óxidos de nitrogênio")
    ]
    
    with col1:
        st.markdown("#### ✅ Correlações Positivas")
        for feature, corr, desc in top_positive:
            st.markdown(f"**{feature}** ({corr:+.2f}) - *{desc}*")
            st.progress(corr)
    
    with col2:
        st.markdown("#### ❌ Correlações Negativas")
        for feature, corr, desc in top_negative:
            st.markdown(f"**{feature}** ({corr:+.2f}) - *{desc}*")
            st.progress(abs(corr))
    
    # Matriz de Correlação
    st.markdown("---")
    st.markdown("### 🔥 Matriz de Correlação de Pearson")
    
    feature_names = ['CRIM', 'ZN', 'INDUS', 'CHAS', 'NOX', 'RM', 'AGE', 
                    'DIS', 'RAD', 'TAX', 'PTRATIO', 'B', 'LSTAT', 'MEDV']
    
    # Matriz de correlação simplificada
    correlation_matrix = np.array([
        [1.00, -0.20, 0.41, -0.06, 0.42, -0.22, 0.35, -0.38, 0.63, 0.58, 0.29, -0.39, 0.46, -0.39],
        [-0.20, 1.00, -0.53, -0.04, -0.52, 0.31, -0.57, 0.66, -0.31, -0.31, -0.39, 0.18, -0.41, 0.36],
        [0.41, -0.53, 1.00, 0.06, 0.76, -0.39, 0.64, -0.71, 0.60, 0.72, 0.38, -0.36, 0.60, -0.48],
        [-0.06, -0.04, 0.06, 1.00, 0.09, 0.09, 0.09, -0.10, -0.01, -0.04, -0.12, 0.05, -0.05, 0.18],
        [0.42, -0.52, 0.76, 0.09, 1.00, -0.30, 0.73, -0.77, 0.61, 0.67, 0.19, -0.38, 0.59, -0.43],
        [-0.22, 0.31, -0.39, 0.09, -0.30, 1.00, -0.24, 0.21, -0.21, -0.29, -0.36, 0.13, -0.61, 0.70],
        [0.35, -0.57, 0.64, 0.09, 0.73, -0.24, 1.00, -0.75, 0.46, 0.51, 0.26, -0.27, 0.60, -0.38],
        [-0.38, 0.66, -0.71, -0.10, -0.77, 0.21, -0.75, 1.00, -0.49, -0.53, -0.23, 0.29, -0.50, 0.25],
        [0.63, -0.31, 0.60, -0.01, 0.61, -0.21, 0.46, -0.49, 1.00, 0.91, 0.46, -0.44, 0.49, -0.38],
        [0.58, -0.31, 0.72, -0.04, 0.67, -0.29, 0.51, -0.53, 0.91, 1.00, 0.46, -0.44, 0.54, -0.47],
        [0.29, -0.39, 0.38, -0.12, 0.19, -0.36, 0.26, -0.23, 0.46, 0.46, 1.00, -0.18, 0.37, -0.51],
        [-0.39, 0.18, -0.36, 0.05, -0.38, 0.13, -0.27, 0.29, -0.44, -0.44, -0.18, 1.00, -0.37, 0.33],
        [0.46, -0.41, 0.60, -0.05, 0.59, -0.61, 0.60, -0.50, 0.49, 0.54, 0.37, -0.37, 1.00, -0.74],
        [-0.39, 0.36, -0.48, 0.18, -0.43, 0.70, -0.38, 0.25, -0.38, -0.47, -0.51, 0.33, -0.74, 1.00]
    ])
    
    fig = go.Figure(data=go.Heatmap(
        z=correlation_matrix,
        x=feature_names,
        y=feature_names,
        colorscale='RdBu',
        zmid=0,
        text=np.round(correlation_matrix, 2),
        texttemplate='%{text}',
        textfont={"size": 8},
        colorbar=dict(title="Correlação")
    ))
    
    fig.update_layout(
        title="Matriz de Correlação de Pearson - Boston Housing Dataset",
        width=800,
        height=800,
        template="plotly_dark"
    )
    
    st.plotly_chart(fig, width='stretch')
    
    # Legenda de Features
    st.markdown("---")
    st.markdown("### 📖 Legenda das Features")
    
    feature_descriptions = {
        "CRIM": "Taxa de criminalidade per capita",
        "ZN": "Proporção de terrenos residenciais zoneados",
        "INDUS": "Proporção de acres comerciais não-varejo",
        "CHAS": "Limita com rio Charles (1=sim, 0=não)",
        "NOX": "Concentração de óxidos de nitrogênio",
        "RM": "Número médio de quartos por habitação",
        "AGE": "Proporção de unidades ocupadas construídas antes de 1940",
        "DIS": "Distância ponderada aos centros de emprego",
        "RAD": "Índice de acessibilidade a rodovias radiais",
        "TAX": "Taxa de imposto sobre propriedade",
        "PTRATIO": "Razão aluno-professor por cidade",
        "B": "1000(Bk − 0,63)², em que Bk é a proporção de moradores negros",
        "LSTAT": "% de população de baixa renda",
        "MEDV": "Preço mediano de casas (target)"
    }
    
    df_features = pd.DataFrame([
        {"Feature": k, "Descrição": v}
        for k, v in feature_descriptions.items()
    ])
    
    st.dataframe(df_features, width='stretch', hide_index=True)
    
    st.info("""
    As correlações mais fortes (RM +0.70 e LSTAT -0.74) explicam a maior parte da 
    variância do preço. Features socioeconômicas (LSTAT, PTRATIO, INDUS) têm impacto 
    negativo consistente, enquanto características físicas (RM, número de quartos) 
    têm impacto positivo.
    """)
    
    st.warning("""
    A coluna `B` vem da proporção de moradores negros de cada bairro. Por esse problema 
    ético, o scikit-learn retirou esta base na versão 1.2. Use este app só para estudo.
    """)

def _show_dashboard_page():
    """Página com as figuras geradas pelo notebook."""
    
    # Breadcrumb
    render_breadcrumb("📈 Dashboard Visual")
    
    st.header("📈 Dashboard Visual")
    st.markdown("Figuras geradas pelo notebook, no fold em que cada rede teve o menor erro (fold 2)")
    
    st.markdown("### 📉 Learning Curves")
    col1, col2 = st.columns(2)
    with col1:
        st.image(str(FIGURAS / "learning_curves.png"), caption="Rede base")
    with col2:
        st.image(str(FIGURAS / "learning_curves_optimized.png"), caption="Rede ajustada (Optuna)")
    st.markdown("""
    O erro de treino fica acima do de validação porque o dropout desliga neurônios só durante o treino.
    """)
    
    st.markdown("---")
    st.markdown("### 🎯 Predições vs Valores Reais")
    col1, col2 = st.columns(2)
    with col1:
        st.image(str(FIGURAS / "predictions_scatter.png"), caption="Rede base")
    with col2:
        st.image(str(FIGURAS / "predictions_scatter_optimized.png"), caption="Rede ajustada (Optuna)")
    
    st.markdown("---")
    st.markdown("### 🔬 Busca do Optuna")
    st.image(
        str(FIGURAS / "optuna_optimization_history.png"),
        caption="O melhor MSE da busca (10.56) usa 3 folds e o melhor momento de cada treino. "
                "Na validação cruzada 5-fold, a mesma configuração teve MSE 13.83."
    )

if __name__ == "__main__":
    main()
