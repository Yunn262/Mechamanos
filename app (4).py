import streamlit as st
from datetime import datetime

# ============================================
# CONFIGURAÇÃO INICIAL
# ============================================
st.set_page_config(
    page_title="Mines Predictor Pro",
    page_icon="💎",
    layout="wide"
)

# ============================================
# CSS - TABULEIRO REALISTA
# ============================================
st.markdown("""
<style>
    /* Fundo escuro como o jogo */
    .stApp {
        background: linear-gradient(180deg, #0a0e27 0%, #1a1145 50%, #0d0c1d 100%);
    }
    
    /* Container principal */
    .main-container {
        max-width: 1400px;
        margin: 0 auto;
        padding: 20px;
    }
    
    /* Título */
    .game-title {
        text-align: center;
        padding: 25px;
        background: linear-gradient(180deg, #1a1a3e 0%, #0d0d2b 100%);
        border-radius: 20px;
        margin-bottom: 30px;
        border: 2px solid #2a2a5e;
        box-shadow: 0 10px 40px rgba(102, 126, 234, 0.2), inset 0 1px 0 rgba(255,255,255,0.1);
    }
    
    .game-title h1 {
        color: #fff;
        font-size: 2.5rem;
        font-weight: 800;
        text-shadow: 0 0 20px rgba(102, 126, 234, 0.5);
        margin: 0;
        letter-spacing: 2px;
    }
    
    .game-title p {
        color: #8b8baf;
        margin-top: 10px;
        font-size: 1.1rem;
    }
    
    /* Tabuleiro */
    .board-container {
        background: linear-gradient(180deg, #1a1a35 0%, #12122a 100%);
        border-radius: 25px;
        padding: 30px;
        border: 3px solid #2a2a55;
        box-shadow: 
            0 20px 60px rgba(0,0,0,0.5),
            inset 0 2px 0 rgba(255,255,255,0.05),
            0 0 40px rgba(102, 126, 234, 0.1);
        margin-bottom: 20px;
    }
    
    .board-title {
        text-align: center;
        color: #fff;
        font-size: 1.3rem;
        font-weight: 700;
        margin-bottom: 25px;
        text-transform: uppercase;
        letter-spacing: 3px;
        text-shadow: 0 0 10px rgba(102, 126, 234, 0.3);
    }
    
    /* Grid do tabuleiro */
    .mines-grid {
        display: flex;
        flex-direction: column;
        gap: 8px;
        max-width: 500px;
        margin: 0 auto;
    }
    
    .mines-row {
        display: flex;
        gap: 8px;
        justify-content: center;
    }
    
    /* Células do tabuleiro */
    .mines-cell {
        width: 80px;
        height: 80px;
        border-radius: 12px;
        font-weight: 800;
        font-size: 22px;
        cursor: pointer;
        transition: all 0.2s ease;
        border: 2px solid #3a3a6a;
        position: relative;
        overflow: hidden;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #6a6a9a;
        background: linear-gradient(180deg, #1e1e40 0%, #151530 100%);
        box-shadow: 
            0 4px 8px rgba(0,0,0,0.4),
            inset 0 1px 0 rgba(255,255,255,0.05),
            inset 0 -2px 0 rgba(0,0,0,0.3);
        text-shadow: 0 1px 2px rgba(0,0,0,0.5);
        user-select: none;
    }
    
    .mines-cell:hover {
        transform: translateY(-3px);
        border-color: #5a5a9a;
        box-shadow: 
            0 8px 20px rgba(0,0,0,0.5),
            0 0 20px rgba(102, 126, 234, 0.3),
            inset 0 1px 0 rgba(255,255,255,0.1);
        background: linear-gradient(180deg, #252550 0%, #1a1a3a 100%);
        color: #8a8aba;
    }
    
    .mines-cell:active {
        transform: translateY(0px);
        box-shadow: 0 2px 4px rgba(0,0,0,0.4);
    }
    
    /* Célula revelada (diamante) */
    .mines-cell.revealed {
        background: linear-gradient(180deg, #1a4a3a 0%, #0d2d1f 100%) !important;
        border-color: #2a6a4a !important;
        color: #4ae0a0 !important;
        cursor: default;
        box-shadow: 
            0 4px 15px rgba(74, 224, 160, 0.3),
            inset 0 1px 0 rgba(74, 224, 160, 0.2),
            inset 0 -2px 0 rgba(0,0,0,0.3) !important;
        animation: revealGlow 0.5s ease;
    }
    
    .mines-cell.revealed:hover {
        transform: none;
        border-color: #2a6a4a !important;
        background: linear-gradient(180deg, #1a4a3a 0%, #0d2d1f 100%) !important;
    }
    
    /* Célula sugerida */
    .mines-cell.suggested {
        border-color: #4a6aaa !important;
        box-shadow: 
            0 4px 15px rgba(66, 153, 225, 0.4),
            0 0 25px rgba(66, 153, 225, 0.2),
            inset 0 1px 0 rgba(255,255,255,0.1);
        animation: suggestPulse 2s infinite;
        color: #6ab4ff;
    }
    
    .mines-cell.suggested::after {
        content: '';
        position: absolute;
        top: -2px;
        left: -2px;
        right: -2px;
        bottom: -2px;
        border-radius: 14px;
        border: 2px solid rgba(66, 153, 225, 0.5);
        animation: borderPulse 2s infinite;
    }
    
    /* Animações */
    @keyframes revealGlow {
        0% { 
            box-shadow: 0 0 0 rgba(74, 224, 160, 0);
            background: linear-gradient(180deg, #2a5a4a 0%, #1a3d2f 100%);
        }
        50% { 
            box-shadow: 0 0 30px rgba(74, 224, 160, 0.6);
        }
        100% { 
            box-shadow: 0 4px 15px rgba(74, 224, 160, 0.3);
            background: linear-gradient(180deg, #1a4a3a 0%, #0d2d1f 100%);
        }
    }
    
    @keyframes suggestPulse {
        0%, 100% { 
            box-shadow: 0 4px 15px rgba(66, 153, 225, 0.4), 0 0 25px rgba(66, 153, 225, 0.2);
        }
        50% { 
            box-shadow: 0 4px 25px rgba(66, 153, 225, 0.6), 0 0 35px rgba(66, 153, 225, 0.4);
        }
    }
    
    @keyframes borderPulse {
        0%, 100% { opacity: 0.5; }
        50% { opacity: 1; }
    }
    
    /* Painel lateral */
    .side-panel {
        background: linear-gradient(180deg, #1a1a35 0%, #12122a 100%);
        border-radius: 20px;
        padding: 25px;
        border: 2px solid #2a2a55;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    }
    
    .panel-title {
        color: #fff;
        font-size: 1.2rem;
        font-weight: 700;
        text-align: center;
        margin-bottom: 20px;
        text-transform: uppercase;
        letter-spacing: 2px;
        text-shadow: 0 0 10px rgba(102, 126, 234, 0.3);
    }
    
    /* Cards de estatísticas */
    .stat-box {
        background: linear-gradient(180deg, #1e1e3a 0%, #15152a 100%);
        border-radius: 15px;
        padding: 20px;
        text-align: center;
        border: 1px solid #2a2a50;
        margin-bottom: 15px;
    }
    
    .stat-label {
        color: #6a6a9a;
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 5px;
    }
    
    .stat-number {
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(180deg, #667eea, #764ba2);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    /* Barra de risco */
    .risk-meter {
        background: #1e1e3a;
        border-radius: 10px;
        height: 8px;
        overflow: hidden;
        margin: 10px 0;
        border: 1px solid #2a2a50;
    }
    
    .risk-fill {
        height: 100%;
        border-radius: 10px;
        transition: width 0.5s ease, background 0.5s ease;
    }
    
    /* Botões de controle */
    .control-btn {
        width: 100%;
        padding: 12px;
        border-radius: 10px;
        border: 1px solid #3a3a6a;
        background: linear-gradient(180deg, #1e1e40 0%, #151530 100%);
        color: #fff;
        font-weight: 700;
        cursor: pointer;
        transition: all 0.3s;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .control-btn:hover {
        background: linear-gradient(180deg, #252550 0%, #1a1a3a 100%);
        border-color: #5a5a9a;
        box-shadow: 0 5px 15px rgba(0,0,0,0.3);
        transform: translateY(-2px);
    }
    
    /* Recomendações */
    .rec-card {
        background: linear-gradient(180deg, #1e1e3a 0%, #15152a 100%);
        border-radius: 12px;
        padding: 15px;
        margin: 10px 0;
        border-left: 3px solid #48bb78;
        border-top: 1px solid #2a2a50;
        border-right: 1px solid #2a2a50;
        border-bottom: 1px solid #2a2a50;
    }
    
    .rec-card.warning {
        border-left-color: #ecc94b;
    }
    
    .rec-card.danger {
        border-left-color: #fc8181;
    }
    
    .rec-card .rec-number {
        font-size: 1.5rem;
        font-weight: 800;
        color: #fff;
    }
    
    .rec-card .rec-position {
        color: #8b8baf;
        font-size: 0.9rem;
    }
    
    /* Responsivo */
    @media (max-width: 768px) {
        .mines-cell {
            width: 55px;
            height: 55px;
            font-size: 16px;
            border-radius: 8px;
        }
        .mines-row {
            gap: 5px;
        }
        .mines-grid {
            gap: 5px;
        }
        .board-container {
            padding: 15px;
        }
    }
</style>
""", unsafe_allow_html=True)

# ============================================
# INICIALIZAÇÃO DO ESTADO
# ============================================
def init_state():
    if 'revealed' not in st.session_state:
        st.session_state.revealed = set()
    if 'mines' not in st.session_state:
        st.session_state.mines = 3
    if 'history' not in st.session_state:
        st.session_state.history = []
    if 'game_over' not in st.session_state:
        st.session_state.game_over = False

init_state()

# Constantes
GRID_SIZE = 5
TOTAL_CELLS = 25

# ============================================
# LÓGICA DO PREDITOR
# ============================================
def calculate_risk(row, col, revealed, mines):
    """Calcula risco para uma posição"""
    hidden = TOTAL_CELLS - len(revealed)
    if hidden == 0:
        return 100
    
    base_risk = (mines / hidden) * 100
    
    # Cantos (mais seguros)
    corners = [(0,0), (0,4), (4,0), (4,4)]
    if (row, col) in corners:
        base_risk *= 0.55
    
    # Bordas
    elif row == 0 or row == 4 or col == 0 or col == 4:
        base_risk *= 0.75
    
    # Centro (mais arriscado)
    elif 1 <= row <= 3 and 1 <= col <= 3:
        base_risk *= 1.35
    
    # Vizinhos revelados
    neighbors = 0
    for dr in [-1, 0, 1]:
        for dc in [-1, 0, 1]:
            if dr == 0 and dc == 0:
                continue
            nr, nc = row + dr, col + dc
            if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                if nr * GRID_SIZE + nc in revealed:
                    neighbors += 1
    
    if neighbors > 0:
        base_risk *= (1 + neighbors * 0.2)
    
    return min(base_risk, 100)

def get_best_positions(revealed, mines, n=5):
    """Retorna as melhores posições"""
    positions = []
    
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            idx = row * GRID_SIZE + col
            if idx not in revealed:
                risk = calculate_risk(row, col, revealed, mines)
                positions.append({
                    'idx': idx,
                    'row': row,
                    'col': col,
                    'risk': risk,
                    'safety': 100 - risk,
                    'number': idx + 1
                })
    
    positions.sort(key=lambda x: x['safety'], reverse=True)
    return positions[:n]

def get_risk_color(risk):
    """Retorna cor baseada no risco"""
    if risk < 15:
        return "#10b981"
    elif risk < 30:
        return "#34d399"
    elif risk < 45:
        return "#fbbf24"
    elif risk < 60:
        return "#f59e0b"
    else:
        return "#ef4444"

# ============================================
# INTERFACE PRINCIPAL
# ============================================
st.markdown('<div class="main-container">', unsafe_allow_html=True)

# Título
st.markdown("""
<div class="game-title">
    <h1>💎 MINES PREDICTOR PRO</h1>
    <p>Assistente Inteligente • Tabuleiro 5×5 • 25 Caixas</p>
</div>
""", unsafe_allow_html=True)

# Layout principal
col_board, col_panel = st.columns([1.3, 1])

# ============================================
# COLUNA DO TABULEIRO
# ============================================
with col_board:
    # Obter sugestões
    suggestions = get_best_positions(st.session_state.revealed, st.session_state.mines)
    suggested_indices = {s['idx'] for s in suggestions[:3]}
    
    # Controles superiores
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        if st.button("🔄 NOVO JOGO", use_container_width=True, key="new_game"):
            st.session_state.revealed = set()
            st.session_state.history = []
            st.session_state.game_over = False
            st.rerun()
    with c2:
        if st.button("↩️ DESFAZER", use_container_width=True, key="undo"):
            if st.session_state.history:
                last = st.session_state.history.pop()
                st.session_state.revealed.discard(last)
                st.rerun()
    with c3:
        if st.button("⭐ SUGESTÃO", use_container_width=True, key="auto"):
            if len(st.session_state.revealed) < TOTAL_CELLS and not st.session_state.game_over:
                best = get_best_positions(st.session_state.revealed, st.session_state.mines, 1)
                if best:
                    st.session_state.revealed.add(best[0]['idx'])
                    st.session_state.history.append(best[0]['idx'])
                    st.rerun()
    with c4:
        if st.button("💣 PARAR", use_container_width=True, key="stop"):
            st.session_state.game_over = True
            st.rerun()
    
    # Tabuleiro
    st.markdown("""
    <div class="board-container">
        <div class="board-title">🎯 TABULEIRO DE MINAS</div>
    """, unsafe_allow_html=True)
    
    # Renderizar grid do tabuleiro visual
    for row in range(GRID_SIZE):
        st.markdown('<div class="mines-row">', unsafe_allow_html=True)
        
        cols = st.columns(GRID_SIZE)
        
        for col in range(GRID_SIZE):
            cell_idx = row * GRID_SIZE + col
            cell_num = cell_idx + 1
            is_revealed = cell_idx in st.session_state.revealed
            is_suggested = cell_idx in suggested_indices
            
            with cols[col]:
                # Determinar classes CSS
                css_class = "mines-cell"
                if is_revealed:
                    css_class += " revealed"
                elif is_suggested:
                    css_class += " suggested"
                
                # Conteúdo da célula
                if is_revealed:
                    content = "💎"
                    disabled = True
                elif is_suggested:
                    content = "⭐"
                    disabled = False
                else:
                    content = f"{cell_num:02d}"
                    disabled = False
                
                # Renderizar botão
                if disabled:
                    st.markdown(f"""
                    <div class="{css_class}">{content}</div>
                    """, unsafe_allow_html=True)
                else:
                    if st.button(
                        content,
                        key=f"cell_{cell_idx}",
                        use_container_width=True
                    ):
                        if not st.session_state.game_over:
                            st.session_state.revealed.add(cell_idx)
                            st.session_state.history.append(cell_idx)
                            st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Legenda
    l1, l2, l3, l4 = st.columns(4)
    with l1:
        st.markdown("💎 **Diamante**")
    with l2:
        st.markdown("⭐ **Sugestão**")
    with l3:
        st.markdown("🔢 **Disponível**")
    with l4:
        st.markdown("💣 **Mina**")

# ============================================
# PAINEL LATERAL
# ============================================
with col_panel:
    st.markdown('<div class="side-panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">📊 PAINEL DE CONTROLE</div>', unsafe_allow_html=True)
    
    # Estatísticas
    revealed_count = len(st.session_state.revealed)
    remaining = TOTAL_CELLS - revealed_count
    mines = st.session_state.mines
    
    s1, s2, s3 = st.columns(3)
    
    with s1:
        st.markdown(f"""
        <div class="stat-box">
            <div class="stat-label">Reveladas</div>
            <div class="stat-number">{revealed_count}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with s2:
        st.markdown(f"""
        <div class="stat-box">
            <div class="stat-label">Restantes</div>
            <div class="stat-number">{remaining}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with s3:
        risk_pct = (mines / remaining * 100) if remaining > 0 else 100
        risk_color = get_risk_color(risk_pct)
        st.markdown(f"""
        <div class="stat-box">
            <div class="stat-label">Risco</div>
            <div class="stat-number" style="color: {risk_color};">{risk_pct:.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Medidor de risco
    st.markdown("#### 🎚️ Nível de Perigo")
    if remaining > 0:
        risk = (mines / remaining) * 100
        risk_color = get_risk_color(risk)
        st.markdown(f"""
        <div class="risk-meter">
            <div class="risk-fill" style="width: {min(risk, 100)}%; background: {risk_color};"></div>
        </div>
        """, unsafe_allow_html=True)
        
        if risk < 15:
            st.success("🟢 **MUITO SEGURO**")
        elif risk < 30:
            st.info("🔵 **SEGURO**")
        elif risk < 45:
            st.warning("🟡 **MODERADO**")
        elif risk < 60:
            st.warning("🟠 **ALTO**")
        else:
            st.error("🔴 **CRÍTICO - PARE!**")
    
    # Configuração de minas
    st.markdown("---")
    st.markdown("#### ⚙️ CONFIGURAÇÃO")
    new_mines = st.select_slider(
        "Minas no tabuleiro:",
        options=[1, 2, 3, 4, 5, 6, 7, 8],
        value=mines,
        help="Selecione o número de minas igual ao jogo"
    )
    
    if new_mines != mines:
        st.session_state.mines = new_mines
        st.rerun()
    
    # Mostrar minas selecionadas
    st.markdown(f"""
    <div style="text-align: center; margin: 10px 0;">
        <span style="font-size: 1.5rem;">{'💣' * new_mines}</span>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Melhores jogadas
    st.markdown("#### 🎯 MELHORES JOGADAS")
    
    if not st.session_state.game_over and remaining > 0:
        for i, pos in enumerate(suggestions, 1):
            medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(i, f"#{i}")
            safety = pos['safety']
            
            if safety > 80:
                card_class = ""
            elif safety > 60:
                card_class = "warning"
            else:
                card_class = "danger"
            
            st.markdown(f"""
            <div class="rec-card {card_class}">
                <span class="rec-number">{medal}</span>
                <strong style="color: #fff;">Caixa {pos['number']}</strong>
                <span class="rec-position">({pos['row']}, {pos['col']})</span>
                <br>
                <small style="color: #8b8baf;">
                    🛡️ {safety:.1f}% segura | ⚠️ {pos['risk']:.1f}% risco
                </small>
            </div>
            """, unsafe_allow_html=True)
    elif st.session_state.game_over:
        st.info("🎮 Jogo finalizado!")
    else:
        st.info("🎉 Todas as caixas reveladas!")
    
    st.markdown("---")
    
    # Dicas
    st.markdown("#### 💡 DICAS")
    
    tips = []
    if mines <= 3:
        tips.append("🎯 Até 10 acertos seguro")
    elif mines <= 5:
        tips.append("⚠️ Pare com 5-7 acertos")
    else:
        tips.append("🔴 Máximo 2-4 acertos")
    
    tips += [
        "⭐ Prefira os cantos",
        "📊 Risco 30% = cash out",
        "💰 Consistência > ganância"
    ]
    
    for tip in tips:
        st.markdown(f"- {tip}")
    
    st.markdown("---")
    
    # Histórico
    st.markdown("#### 📝 HISTÓRICO")
    if st.session_state.history:
        for i, cell in enumerate(reversed(list(st.session_state.history)[-5:]), 1):
            row, col = divmod(cell, GRID_SIZE)
            num = cell + 1
            st.text(f"#{len(st.session_state.history)-i+1}: Caixa {num} ({row},{col})")
    else:
        st.text("Nenhuma jogada")
    
    st.markdown('</div>', unsafe_allow_html=True)

# Rodapé
st.markdown("---")
st.markdown(f"""
<div style="text-align: center; color: #6a6a9a; padding: 20px;">
    <p>💎 Mines Predictor Pro v4.0 • Tabuleiro 5×5 = 25 Caixas</p>
    <p style="font-size: 0.8rem;">🕒 {datetime.now().strftime('%d/%m/%Y %H:%M')} • Ferramenta auxiliar</p>
</div>
""", unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)
