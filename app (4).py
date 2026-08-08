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
# CSS - TABULEIRO REALISTA ILUSTRADO
# ============================================
st.markdown("""
<style>
    .stApp {
        background: #0a0a1a;
    }
    
    .game-wrapper {
        display: flex;
        gap: 30px;
        max-width: 1400px;
        margin: 0 auto;
        padding: 20px;
    }
    
    .board-panel {
        background: linear-gradient(180deg, #1a1a2e 0%, #0f0f1e 100%);
        border-radius: 25px;
        padding: 30px;
        border: 2px solid #2a2a4a;
        box-shadow: 0 20px 60px rgba(0,0,0,0.6);
        flex: 1;
    }
    
    .board-title {
        text-align: center;
        color: #fff;
        font-size: 1.5rem;
        font-weight: 700;
        margin-bottom: 5px;
        letter-spacing: 3px;
        text-transform: uppercase;
    }
    
    .board-subtitle {
        text-align: center;
        color: #666;
        font-size: 0.85rem;
        margin-bottom: 25px;
    }
    
    .mines-board {
        display: flex;
        flex-direction: column;
        gap: 10px;
        max-width: 550px;
        margin: 0 auto;
        padding: 25px;
        background: linear-gradient(180deg, #1c1c35 0%, #12122a 100%);
        border-radius: 20px;
        border: 3px solid #2a2a55;
        box-shadow: 
            inset 0 2px 10px rgba(0,0,0,0.5),
            0 0 0 10px #0d0d20,
            0 0 0 13px #1a1a40,
            0 10px 40px rgba(0,0,0,0.8);
    }
    
    .board-row {
        display: flex;
        gap: 10px;
        justify-content: center;
    }
    
    .cell {
        width: 90px;
        height: 90px;
        border-radius: 15px;
        position: relative;
        cursor: pointer;
        transition: all 0.2s ease;
        background: linear-gradient(180deg, #2a2a50 0%, #1a1a3a 40%, #15152e 100%);
        border: 2px solid #3a3a60;
        border-bottom: 4px solid #0d0d1a;
        box-shadow: 
            0 6px 0 #0d0d1a,
            0 8px 15px rgba(0,0,0,0.5),
            inset 0 1px 0 rgba(255,255,255,0.05);
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 28px;
        color: #4a4a7a;
        text-shadow: 0 2px 3px rgba(0,0,0,0.5);
        user-select: none;
        text-decoration: none;
    }
    
    .cell::before {
        content: '';
        position: absolute;
        top: 4px;
        left: 8px;
        right: 8px;
        height: 30%;
        background: linear-gradient(180deg, rgba(255,255,255,0.08) 0%, transparent 100%);
        border-radius: 10px;
        pointer-events: none;
    }
    
    .cell::after {
        content: '';
        position: absolute;
        top: 3px;
        left: 3px;
        right: 3px;
        bottom: 3px;
        border-radius: 12px;
        border: 1px solid rgba(255,255,255,0.03);
        pointer-events: none;
    }
    
    .cell:hover {
        transform: translateY(-3px);
        border-color: #5a5a8a;
        box-shadow: 
            0 9px 0 #0d0d1a,
            0 12px 20px rgba(0,0,0,0.6),
            0 0 30px rgba(100, 100, 200, 0.2),
            inset 0 1px 0 rgba(255,255,255,0.1);
        background: linear-gradient(180deg, #35355a 0%, #222248 40%, #1a1a35 100%);
        color: #6a6a9a;
    }
    
    .cell.revealed {
        background: linear-gradient(180deg, #1a5a3a 0%, #0f3d25 40%, #0a2a18 100%) !important;
        border-color: #2a7a4a !important;
        border-bottom-color: #0a1a0f !important;
        box-shadow: 
            0 6px 0 #0a1a0f,
            0 8px 20px rgba(0,0,0,0.5),
            0 0 30px rgba(0, 200, 100, 0.3),
            inset 0 1px 0 rgba(0, 255, 100, 0.1) !important;
        color: #4ae0a0 !important;
        cursor: default;
        animation: revealPop 0.4s ease;
    }
    
    .cell.revealed:hover {
        transform: none;
    }
    
    .cell.suggested {
        border-color: #4a7ac0 !important;
        box-shadow: 
            0 6px 0 #0d0d1a,
            0 8px 20px rgba(0,0,0,0.5),
            0 0 25px rgba(66, 153, 225, 0.5),
            0 0 50px rgba(66, 153, 225, 0.2),
            inset 0 1px 0 rgba(255,255,255,0.1) !important;
        animation: suggestGlow 2s ease-in-out infinite;
        color: #6ab4ff !important;
    }
    
    @keyframes revealPop {
        0% { transform: scale(1); }
        50% { transform: scale(1.1); }
        100% { transform: scale(1); }
    }
    
    @keyframes suggestGlow {
        0%, 100% { 
            box-shadow: 0 6px 0 #0d0d1a, 0 8px 20px rgba(0,0,0,0.5), 0 0 25px rgba(66, 153, 225, 0.5);
        }
        50% { 
            box-shadow: 0 6px 0 #0d0d1a, 0 8px 20px rgba(0,0,0,0.5), 0 0 35px rgba(66, 153, 225, 0.7);
        }
    }
    
    .side-panel {
        background: linear-gradient(180deg, #1a1a2e 0%, #0f0f1e 100%);
        border-radius: 25px;
        padding: 25px;
        border: 2px solid #2a2a4a;
        box-shadow: 0 20px 60px rgba(0,0,0,0.6);
        width: 380px;
        min-width: 380px;
    }
    
    .panel-title {
        color: #fff;
        font-size: 1.2rem;
        font-weight: 700;
        text-align: center;
        margin-bottom: 20px;
        letter-spacing: 2px;
        text-transform: uppercase;
        padding-bottom: 15px;
        border-bottom: 1px solid #2a2a4a;
    }
    
    .stats-row {
        display: flex;
        gap: 10px;
        margin-bottom: 20px;
    }
    
    .stat-card {
        flex: 1;
        background: linear-gradient(180deg, #1e1e3a 0%, #15152a 100%);
        border-radius: 12px;
        padding: 15px 10px;
        text-align: center;
        border: 1px solid #2a2a50;
    }
    
    .stat-label {
        color: #5a5a7a;
        font-size: 0.7rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 8px;
    }
    
    .stat-value {
        font-size: 2rem;
        font-weight: 800;
        color: #fff;
    }
    
    .risk-section {
        margin: 20px 0;
    }
    
    .risk-label {
        color: #8a8aaa;
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 8px;
    }
    
    .risk-bar-outer {
        height: 10px;
        background: #15152a;
        border-radius: 10px;
        overflow: hidden;
        border: 1px solid #2a2a50;
    }
    
    .risk-bar-inner {
        height: 100%;
        border-radius: 10px;
        transition: all 0.5s ease;
    }
    
    .risk-text {
        text-align: center;
        font-weight: 700;
        margin-top: 8px;
        font-size: 0.9rem;
    }
    
    .rec-item {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 12px;
        margin: 8px 0;
        background: linear-gradient(180deg, #1e1e3a 0%, #15152a 100%);
        border-radius: 10px;
        border: 1px solid #2a2a50;
        border-left: 3px solid #4ae0a0;
    }
    
    .rec-item.warning {
        border-left-color: #f0c040;
    }
    
    .rec-item.danger {
        border-left-color: #e04040;
    }
    
    .rec-medal {
        font-size: 1.5rem;
        min-width: 35px;
        text-align: center;
    }
    
    .rec-info {
        flex: 1;
    }
    
    .rec-cell {
        color: #fff;
        font-weight: 700;
        font-size: 1rem;
    }
    
    .rec-stats {
        color: #6a6a8a;
        font-size: 0.8rem;
    }
    
    .stButton > button {
        width: 100%;
        padding: 10px;
        border-radius: 10px;
        border: 1px solid #3a3a60;
        background: linear-gradient(180deg, #252550 0%, #1a1a3a 100%);
        color: #fff;
        font-weight: 700;
        font-size: 0.85rem;
        cursor: pointer;
        text-transform: uppercase;
        letter-spacing: 1px;
        transition: all 0.3s;
    }
    
    .stButton > button:hover {
        background: linear-gradient(180deg, #303060 0%, #202048 100%);
        border-color: #5a5a8a;
        transform: translateY(-2px);
    }
    
    @media (max-width: 1000px) {
        .game-wrapper {
            flex-direction: column;
        }
        .side-panel {
            width: 100%;
            min-width: auto;
        }
        .cell {
            width: 55px;
            height: 55px;
            font-size: 18px;
            border-radius: 10px;
        }
        .board-row {
            gap: 5px;
        }
        .mines-board {
            gap: 5px;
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

init_state()

GRID_SIZE = 5
TOTAL_CELLS = 25

# ============================================
# LÓGICA DO PREDITOR
# ============================================
def calculate_risk(row, col, revealed, mines):
    hidden = TOTAL_CELLS - len(revealed)
    if hidden == 0:
        return 100
    
    base_risk = (mines / hidden) * 100
    
    corners = [(0,0), (0,4), (4,0), (4,4)]
    if (row, col) in corners:
        base_risk *= 0.5
    elif row == 0 or row == 4 or col == 0 or col == 4:
        base_risk *= 0.7
    elif 1 <= row <= 3 and 1 <= col <= 3:
        base_risk *= 1.4
    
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
        base_risk *= (1 + neighbors * 0.25)
    
    return min(base_risk, 100)

def get_best_positions(revealed, mines, n=5):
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
    if risk < 15:
        return "#10b981", "🟢 MUITO SEGURO"
    elif risk < 30:
        return "#34d399", "🔵 SEGURO"
    elif risk < 45:
        return "#fbbf24", "🟡 MODERADO"
    elif risk < 60:
        return "#f59e0b", "🟠 ALTO"
    else:
        return "#ef4444", "🔴 CRÍTICO"

# ============================================
// ... conteúdo continua aqui
# ============================================
