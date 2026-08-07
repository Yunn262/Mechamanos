# bot_acide_light.py
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime
import random

# ===== CONFIGURAÇÃO LEVE =====
st.set_page_config(
    page_title="Acide 2.5",
    page_icon="🎰",
    layout="wide"
)

# ===== DADOS DO JOGO =====
RTP = 96.32
BASE = 1.47

# ===== TÍTULO =====
st.title("🎰 Analisador Acide 2.5")
st.caption(f"RTP: {RTP}% | Base: {BASE}x")

# ===== SIDEBAR LEVE =====
with st.sidebar:
    st.header("⚙️ Controles")
    
    num_jogos = st.number_input(
        "Quantas simulações?",
        min_value=50,
        max_value=5000,
        value=500,
        step=50
    )
    
    volatilidade = st.select_slider(
        "Volatilidade",
        options=["Baixa", "Média", "Alta"],
        value="Média"
    )
    
    simular = st.button("▶️ SIMULAR", use_container_width=True, type="primary")

# ===== FUNÇÕES LEVES =====
def gerar_jogada(base, vol_config):
    """Gera uma jogada individual (leve e rápida)"""
    r = random.random()
    
    if r < 0.35:
        mult = 0
    elif r < 0.55:
        mult = base * random.uniform(0.8, 1.2)
    elif r < 0.75:
        mult = base * random.uniform(1.2, 2.5)
    elif r < 0.90:
        mult = base * random.uniform(2.5, 5)
    else:
        max_mult = {"Baixa": 5, "Média": 15, "Alta": 50}[vol_config]
        mult = random.uniform(5, max_mult)
    
    # Ajuste RTP
    mult *= (RTP/100) * random.uniform(0.9, 1.1)
    
    # Volatilidade
    spread = {"Baixa": 0.3, "Média": 0.5, "Alta": 0.7}[vol_config]
    mult *= random.uniform(1 - spread, 1 + spread)
    
    return max(0, round(mult, 2))

def simular_jogos(n, base, vol):
    """Simula N jogos de forma eficiente"""
    resultados = []
    ganhos = 0
    
    for i in range(n):
        mult = gerar_jogada(base, vol)
        ganhou = mult > 0
        if ganhou:
            ganhos += 1
        
        resultados.append({
            'Jogo': i + 1,
            'Multiplicador': mult,
            'Ganhou': ganhou,
            'Tipo': classificar(mult, base)
        })
    
    return pd.DataFrame(resultados)

def classificar(mult, base):
    """Classifica o tipo de jogada"""
    if mult == 0:
        return "😢 Perda"
    elif mult < base * 1.2:
        return "😐 Pequeno"
    elif mult < base * 2.5:
        return "🙂 Médio"
    elif mult < base * 5:
        return "😃 Grande"
    else:
        return "🤩 Especial"

def analisar_tendencia(df):
    """Análise simples de tendência"""
    if len(df) < 20:
        return "Neutra", 0
    
    ultimos = df['Multiplicador'].tail(20).mean()
    total = df['Multiplicador'].mean()
    
    if ultimos > total * 1.1:
        return "🔼 Alta", (ultimos/total - 1) * 100
    elif ultimos < total * 0.9:
        return "🔽 Baixa", (1 - ultimos/total) * 100
    else:
        return "➡️ Neutra", 0

# ===== EXECUÇÃO =====
if simular:
    with st.spinner(f"🎰 Simulando {num_jogos} jogos..."):
        # 1. Simular
        df = simular_jogos(num_jogos, BASE, volatilidade)
        
        # 2. Métricas principais
        col1, col2, col3, col4, col5 = st.columns(5)
        
        rtp_real = (df['Multiplicador'].mean() / BASE) * 100
        
        with col1:
            st.metric("🎯 RTP", f"{rtp_real:.1f}%", 
                     delta=f"{rtp_real - RTP:.1f}%")
        
        with col2:
            taxa_win = (df['Ganhou'].sum() / len(df)) * 100
            st.metric("🏆 Vitórias", f"{taxa_win:.1f}%",
                     delta=f"{taxa_win - 40:.1f}%")
        
        with col3:
            st.metric("📊 Média", f"{df['Multiplicador'].mean():.2f}x",
                     delta=f"{df['Multiplicador'].mean() - BASE:.2f}x")
        
        with col4:
            st.metric("⭐ Máximo", f"{df['Multiplicador'].max():.2f}x")
        
        with col5:
            tendencia, forca = analisar_tendencia(df)
            st.metric("📈 Tendência", tendencia,
                     delta=f"{forca:.1f}%")
        
        # 3. Gráfico principal (leve)
        st.subheader("📈 Evolução")
        
        fig = go.Figure()
        
        # Linha principal
        fig.add_trace(go.Scatter(
            x=df['Jogo'],
            y=df['Multiplicador'],
            mode='lines+markers',
            name='Multiplicador',
            line=dict(color='#1f77b4', width=1),
            marker=dict(size=3, opacity=0.6)
        ))
        
        # Linha base
        fig.add_hline(y=BASE, line_dash="dash", line_color="red",
                     annotation_text=f"Base {BASE}x")
        
        # Média móvel (apenas se tiver dados suficientes)
        if len(df) > 10:
            media_movel = df['Multiplicador'].rolling(10, min_periods=1).mean()
            fig.add_trace(go.Scatter(
                x=df['Jogo'],
                y=media_movel,
                mode='lines',
                name='Média 10 jogos',
                line=dict(color='green', width=2)
            ))
        
        fig.update_layout(
            height=400,
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis_title="Jogada",
            yaxis_title="Multiplicador",
            hovermode='x unified',
            showlegend=True
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # 4. Estatísticas rápidas
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Distribuição")
            
            # Dados para o gráfico de pizza
            tipos = df['Tipo'].value_counts()
            
            fig2 = go.Figure(data=[go.Pie(
                labels=tipos.index,
                values=tipos.values,
                hole=0.4,
                textinfo='percent',
                textposition='auto'
            )])
            fig2.update_layout(height=300, margin=dict(l=0, r=0, t=0, b=0))
            st.plotly_chart(fig2, use_container_width=True)
        
        with col2:
            st.subheader("📋 Resumo")
            
            # Estatísticas em tabela compacta
            stats = pd.DataFrame({
                'Métrica': ['Total Jogos', 'Jogos Ganhos', 'Perdas', 'Maior Sequência'],
                'Valor': [
                    len(df),
                    df['Ganhou'].sum(),
                    len(df) - df['Ganhou'].sum(),
                    df['Ganhou'].rolling(10).sum().max() if len(df) >= 10 else 0
                ]
            })
            st.dataframe(stats, hide_index=True, use_container_width=True)
            
            # Sugestão
            st.subheader("💡 Sugestão")
            
            if tendencia == "🔼 Alta" and rtp_real > RTP:
                st.success("✅ Momento favorável! Tendência de alta.")
            elif tendencia == "🔽 Baixa" or rtp_real < RTP * 0.95:
                st.warning("⚠️ Momento desfavorável. Aguarde.")
            else:
                st.info("📊 Mercado neutro. Observe mais.")
        
        # 5. Dados brutos (opcional)
        with st.expander("📋 Ver dados completos"):
            # Formatar para exibição
            display_df = df.copy()
            display_df['Multiplicador'] = display_df['Multiplicador'].apply(lambda x: f"{x:.2f}x")
            display_df['Ganhou'] = display_df['Ganhou'].apply(lambda x: "✅" if x else "❌")
            st.dataframe(display_df, use_container_width=True, height=300)
            
            # Download
            csv = df.to_csv(index=False)
            st.download_button(
                label="📥 Baixar CSV",
                data=csv,
                file_name=f"acide_{datetime.now().strftime('%H%M')}.csv",
                mime="text/csv"
            )

else:
    # Tela inicial
    st.info("👈 Configure os parâmetros e clique em SIMULAR")
    
    # Exemplo visual
    st.subheader("🎯 Como funciona")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("RTP", "96.32%", "Retorno ao Jogador")
    with col2:
        st.metric("Base", "1.47x", "Multiplicador base")
    with col3:
        st.metric("Volatilidade", "Média", "Risco médio")
    
    st.caption("""
    📌 **Dica:** Aumente o número de simulações para melhor precisão.
    ⚠️ **Aviso:** Ferramenta educacional. Não garante resultados reais.
    """)

# ===== FOOTER =====
st.divider()
st.caption("🎰 Acide 2.5 Analyzer - Versão Leve | Data: " + datetime.now().strftime("%d/%m/%Y %H:%M"))
