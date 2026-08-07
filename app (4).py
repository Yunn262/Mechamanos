import streamlit as st
import random

# Configuração da página
st.set_page_config(
    page_title="Mines Predictor",
    page_icon="💣",
    layout="wide"
)

# CSS personalizado
st.markdown("""
<style>
    .cell-button {
        width: 100%;
        height: 60px;
        font-size: 20px;
        font-weight: bold;
        margin: 2px;
        border-radius: 10px;
        border: 2px solid #ccc;
    }
    .cell-revealed {
        background-color: #4CAF50;
        color: white;
    }
    .cell-safe {
        background-color: #8BC34A;
        color: white;
    }
    .cell-medium {
        background-color: #FFC107;
        color: black;
    }
    .cell-danger {
        background-color: #FF5722;
        color: white;
    }
    .recommendation {
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
        color: white;
        font-size: 18px;
    }
    .big-number {
        font-size: 48px;
        font-weight: bold;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Inicializar estado
if 'revealed' not in st.session_state:
    st.session_state.revealed = []
if 'mines_count' not in st.session_state:
    st.session_state.mines_count = 3

def calculate_probability(revealed_positions, total_cells=25, mines=3):
    """Calcula probabilidade simples de mina"""
    remaining = total_cells - len(revealed_positions)
    if remaining == 0:
        return 0
    return (mines / remaining) * 100

def get_safety_color(prob):
    """Retorna cor baseada na probabilidade"""
    if prob < 20:
        return "#4CAF50", "🟢 Muito Seguro"
    elif prob < 35:
        return "#8BC34A", "🟡 Seguro"
    elif prob < 50:
        return "#FFC107", "🟠 Moderado"
    elif prob < 70:
        return "#FF9800", "🔴 Arriscado"
    else:
        return "#F44336", "💀 Perigoso"

def suggest_positions(revealed, grid_size=5, mines=3):
    """Sugere as melhores posições baseado em padrões simples"""
    suggestions = []
    
    # Estratégia: preferir células nas bordas e cantos
    priority_positions = [
        # Cantos (mais seguros)
        (0,0), (0,4), (4,0), (4,4),
        # Bordas
        (0,1), (0,2), (0,3),
        (4,1), (4,2), (4,3),
        (1,0), (2,0), (3,0),
        (1,4), (2,4), (3,4),
        # Centro
        (1,1), (1,2), (1,3),
        (2,1), (2,2), (2,3),
        (3,1), (3,2), (3,3)
    ]
    
    for pos in priority_positions:
        cell_idx = pos[0] * grid_size + pos[1]
        if cell_idx not in revealed:
            suggestions.append(pos)
            if len(suggestions) >= 5:
                break
    
    return suggestions

def main():
    st.title("💣 Mines Predictor Bot")
    st.markdown("### 🎯 Assistente para Jogo de Minas")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configurações")
        
        # Selecionar número de minas
        st.session_state.mines_count = st.slider(
            "Minas no Tabuleiro",
            min_value=1,
            max_value=8,
            value=st.session_state.mines_count,
            help="Configure igual ao seu jogo (1-8 minas)"
        )
        
        st.markdown("---")
        
        # Reset
        if st.button("🔄 Resetar Tabuleiro", use_container_width=True):
            st.session_state.revealed = []
            st.rerun()
        
        # Desfazer última jogada
        if st.button("↩️ Desfazer Última", use_container_width=True):
            if st.session_state.revealed:
                st.session_state.revealed.pop()
                st.rerun()
        
        st.markdown("---")
        
        # Estatísticas
        st.header("📊 Estatísticas")
        
        total = 25
        reveladas = len(st.session_state.revealed)
        restantes = total - reveladas
        
        col1, col2 = st.columns(2)
        col1.metric("Reveladas", f"{reveladas}/25")
        col2.metric("Restantes", restantes)
        
        st.metric("Minas", st.session_state.mines_count)
        
        prob = calculate_probability(st.session_state.revealed, total, st.session_state.mines_count)
        st.metric("Risco por Célula", f"{prob:.1f}%")
        
        # Barra de progresso de risco
        st.progress(min(prob/100, 1.0))
        
        if prob < 20:
            st.success("🟢 Momento seguro para jogar!")
        elif prob < 40:
            st.warning("🟡 Atenção! Risco moderado.")
        else:
            st.error("🔴 Risco alto! Considere parar.")
    
    # Layout principal
    col1, col2 = st.columns([3, 2])
    
    with col1:
        st.subheader("🎮 Tabuleiro Interativo")
        st.markdown("**Clique nas células para marcar como reveladas**")
        
        # Criar grid 5x5
        for i in range(5):
            cols = st.columns(5)
            for j in range(5):
                cell_idx = i * 5 + j
                is_revealed = cell_idx in st.session_state.revealed
                
                with cols[j]:
                    if is_revealed:
                        st.button(
                            "✅",
                            key=f"cell_{cell_idx}",
                            help=f"Posição ({i},{j}) - Revelada",
                            use_container_width=True,
                            disabled=True
                        )
                    else:
                        if st.button(
                            f"⬜",
                            key=f"cell_{cell_idx}",
                            help=f"Posição ({i},{j}) - Clique para revelar",
                            use_container_width=True
                        ):
                            st.session_state.revealed.append(cell_idx)
                            st.rerun()
        
        st.markdown("---")
        st.markdown("### 📝 Marcar Posição Manualmente")
        
        col_row, col_col, col_btn = st.columns([1, 1, 2])
        with col_row:
            row = st.number_input("Linha", 0, 4, 0, key="manual_row")
        with col_col:
            col = st.number_input("Coluna", 0, 4, 0, key="manual_col")
        with col_btn:
            st.write("")
            if st.button("✓ Marcar como Revelada", use_container_width=True):
                cell_idx = row * 5 + col
                if cell_idx not in st.session_state.revealed:
                    st.session_state.revealed.append(cell_idx)
                    st.rerun()
    
    with col2:
        st.subheader("🎯 Recomendações do Bot")
        
        # Calcular probabilidade atual
        current_prob = calculate_probability(
            st.session_state.revealed, 
            25, 
            st.session_state.mines_count
        )
        
        # Sugerir posições
        suggestions = suggest_positions(
            st.session_state.revealed,
            5,
            st.session_state.mines_count
        )
        
        if suggestions and len(st.session_state.revealed) < 25:
            st.markdown("### 🌟 Melhores Jogadas:")
            
            for idx, (row, col) in enumerate(suggestions, 1):
                color, safety = get_safety_color(current_prob)
                
                # Medalhas para as melhores posições
                medals = {1: "🥇", 2: "🥈", 3: "🥉"}
                medal = medals.get(idx, f"#{idx}")
                
                st.markdown(f"""
                <div style="
                    background-color: {color};
                    padding: 15px;
                    border-radius: 10px;
                    margin: 10px 0;
                    color: white;
                    box-shadow: 0 4px 8px rgba(0,0,0,0.2);
                ">
                    <h3>{medal} Posição ({row}, {col})</h3>
                    <p>🎲 Risco estimado: {current_prob:.1f}%</p>
                    <p>⚠️ Nível: {safety}</p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("🎉 Todas as células foram reveladas!")
        
        st.markdown("---")
        
        # Estratégia
        st.subheader("💡 Estratégia do Bot")
        
        reveladas = len(st.session_state.revealed)
        
        if reveladas == 0:
            st.info("🎯 **Início de jogo**\n\nComece por qualquer célula! Todas têm o mesmo risco.\n\nSugiro começar pelos cantos - são boas referências.")
        elif reveladas <= 3:
            st.success("🟢 **Fase inicial**\n\nContinue revelando células nas bordas.\n\nRisco ainda é baixo, aproveite para acumular ganhos.")
        elif reveladas <= 6:
            st.warning("🟡 **Meio de jogo**\n\nComece a ser mais seletivo.\n\nConsidere fazer cash out se já tiver bons multiplicadores.")
        elif reveladas <= 10:
            st.error("🔴 **Fase avançada**\n\nRisco muito elevado!\n\nALTAMENTE RECOMENDADO fazer cash out agora!")
        else:
            st.error("💀 **Zona de perigo**\n\nPARE IMEDIATAMENTE!\n\nA probabilidade de acertar uma mina é muito alta!")
        
        st.markdown("---")
        
        # Dicas rápidas
        st.subheader("🎓 Dicas do Especialista")
        
        tips = [
            "✨ Prefira cantos e bordas - estatisticamente mais seguros",
            "📊 Com 3 minas, pare após 5-7 acertos",
            "🎯 Com 5+ minas, pare após 3-4 acertos",
            "💰 Lucros pequenos e consistentes > Grandes perdas",
            "🧠 Use a cabeça, não a emoção!",
            "⏰ Defina um limite de ganhos antes de começar"
        ]
        
        for tip in tips:
            st.markdown(f"• {tip}")

if __name__ == "__main__":
    main()
