import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime
import random
import sys

# Configuração da página
st.set_page_config(
    page_title="Bot Analyzer - Acide 2.5",
    page_icon="🎰",
    layout="wide"
)

# Título e descrição
st.title("🎰 Bot Analyzer - Acide 2.5")
st.markdown("""
### Análise de Padrões e Probabilidades
**RTP: 96.32% | Multiplicador Base: 1.47x**
""")

# Sidebar - Configurações
st.sidebar.header("⚙️ Configurações")

# Parâmetros do jogo
RTP = 96.32
BASE_MULTIPLIER = 1.47

# Configurações de simulação
num_simulations = st.sidebar.slider(
    "Número de Simulações",
    min_value=100,
    max_value=10000,
    value=1000,
    step=100
)

# Parâmetros de análise
volatility = st.sidebar.selectbox(
    "Nível de Volatilidade",
    ["Baixa", "Média", "Alta"],
    index=1
)

# Configurações de volatilidade
volatility_config = {
    "Baixa": {"spread": 0.3, "max_multiplier": 5},
    "Média": {"spread": 0.5, "max_multiplier": 15},
    "Alta": {"spread": 0.7, "max_multiplier": 50}
}

# Função para simular resultados do jogo
def simulate_game(rtp, base_mult, volatility_level, num_games):
    results = []
    
    # Distribuição de probabilidades baseada no RTP
    rtp_factor = rtp / 100
    
    config = volatility_config[volatility_level]
    
    for i in range(num_games):
        try:
            # Gerar resultado baseado em distribuição de probabilidade
            rand = random.random()
            
            # Distribuição de resultados
            if rand < 0.35:  # 35% de chance de perda
                multiplier = 0
            elif rand < 0.55:  # 20% de chance de win pequeno
                multiplier = base_mult * random.uniform(0.8, 1.2)
            elif rand < 0.75:  # 20% de chance de win médio
                multiplier = base_mult * random.uniform(1.2, 2.5)
            elif rand < 0.90:  # 15% de chance de win grande
                multiplier = base_mult * random.uniform(2.5, 5)
            else:  # 10% de chance de win especial
                multiplier = random.uniform(5, config["max_multiplier"])
            
            # Ajustar para o RTP alvo
            adjustment = rtp_factor * (1 + random.uniform(-0.1, 0.1))
            multiplier *= adjustment
            
            # Adicionar variação de volatilidade
            spread = config["spread"]
            multiplier *= (1 + random.uniform(-spread, spread))
            
            # Garantir que não seja negativo
            multiplier = max(0, multiplier)
            
            results.append({
                'jogo': i + 1,
                'multiplicador': round(multiplier, 2),
                'ganhou': multiplier > 0,
                'valor': round(multiplier * 10, 2),
                'tipo': get_tipo_jogada(multiplier, base_mult)
            })
        except Exception as e:
            st.error(f"Erro na simulação {i}: {str(e)}")
            continue
    
    return pd.DataFrame(results)

# Função para classificar tipo de jogada
def get_tipo_jogada(multiplier, base_mult):
    if multiplier == 0:
        return "Perda"
    elif multiplier < base_mult * 1.2:
        return "Pequeno"
    elif multiplier < base_mult * 2.5:
        return "Médio"
    elif multiplier < base_mult * 5:
        return "Grande"
    else:
        return "Especial"

# Função para detectar padrões
def detect_patterns(df, window=10):
    patterns = {}
    
    try:
        # Sequência de vitórias/derrotas
        if len(df) >= window:
            win_sequence = df['ganhou'].rolling(window=window).sum()
            patterns['maior_sequencia_vitorias'] = int(win_sequence.max())
            patterns['maior_sequencia_derrotas'] = int(window - win_sequence.min())
        else:
            patterns['maior_sequencia_vitorias'] = 0
            patterns['maior_sequencia_derrotas'] = 0
        
        # Médias móveis
        if len(df) >= 5:
            df['media_movel_5'] = df['multiplicador'].rolling(window=5, min_periods=1).mean()
        if len(df) >= 10:
            df['media_movel_10'] = df['multiplicador'].rolling(window=10, min_periods=1).mean()
        if len(df) >= 20:
            df['media_movel_20'] = df['multiplicador'].rolling(window=20, min_periods=1).mean()
        
        # Tendência
        if len(df) >= 20:
            recent_avg = df['multiplicador'].tail(20).mean()
            overall_avg = df['multiplicador'].mean()
            patterns['tendencia'] = "Alta" if recent_avg > overall_avg * 1.1 else "Baixa" if recent_avg < overall_avg * 0.9 else "Neutra"
        else:
            patterns['tendencia'] = "Neutra"
        
        # Volatilidade atual
        patterns['volatilidade_atual'] = df['multiplicador'].tail(min(20, len(df))).std() if len(df) > 0 else 0
        
    except Exception as e:
        st.error(f"Erro na detecção de padrões: {str(e)}")
        patterns = {
            'maior_sequencia_vitorias': 0,
            'maior_sequencia_derrotas': 0,
            'tendencia': 'Neutra',
            'volatilidade_atual': 0
        }
    
    return patterns

# Função principal
def main():
    # Botão para simular
    if st.sidebar.button("🎰 Simular Agora", use_container_width=True):
        try:
            with st.spinner("Simulando resultados..."):
                # Executar simulação
                df = simulate_game(RTP, BASE_MULTIPLIER, volatility, num_simulations)
                
                if df.empty:
                    st.error("❌ Falha na simulação. Tente novamente.")
                    return
                
                # Análise de padrões
                patterns = detect_patterns(df)
                
                # Métricas principais
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    rtp_realizado = (df['multiplicador'].mean() / BASE_MULTIPLIER) * 100 if BASE_MULTIPLIER > 0 else 0
                    st.metric(
                        "🎯 RTP Realizado",
                        f"{rtp_realizado:.2f}%",
                        delta=f"{rtp_realizado - RTP:.2f}%"
                    )
                
                with col2:
                    total_win = df[df['ganhou']].shape[0]
                    win_rate = (total_win / len(df)) * 100 if len(df) > 0 else 0
                    st.metric(
                        "🏆 Taxa de Vitórias",
                        f"{win_rate:.1f}%",
                        delta=f"{win_rate - 40:.1f}%"
                    )
                
                with col3:
                    st.metric(
                        "📈 Multiplicador Médio",
                        f"{df['multiplicador'].mean():.2f}x",
                        delta=f"{df['multiplicador'].mean() - BASE_MULTIPLIER:.2f}x"
                    )
                
                with col4:
                    max_mult = df['multiplicador'].max()
                    st.metric(
                        "⭐ Maior Multiplicador",
                        f"{max_mult:.2f}x",
                        delta=f"{max_mult - BASE_MULTIPLIER:.2f}x"
                    )
                
                # Gráficos
                st.subheader("📊 Análise de Desempenho")
                
                # Gráfico de linha
                fig1 = go.Figure()
                fig1.add_trace(go.Scatter(
                    x=df['jogo'],
                    y=df['multiplicador'],
                    mode='lines+markers',
                    name='Multiplicador',
                    line=dict(color='blue', width=1),
                    marker=dict(size=4)
                ))
                
                fig1.add_hline(y=BASE_MULTIPLIER, line_dash="dash", line_color="red", 
                              annotation_text=f"Base: {BASE_MULTIPLIER}x")
                
                if len(df) > 10 and 'media_movel_10' in df.columns:
                    fig1.add_trace(go.Scatter(
                        x=df['jogo'],
                        y=df['media_movel_10'],
                        mode='lines',
                        name='Média Móvel 10',
                        line=dict(color='green', width=2)
                    ))
                
                fig1.update_layout(
                    title="Evolução dos Multiplicadores",
                    xaxis_title="Número do Jogo",
                    yaxis_title="Multiplicador",
                    hovermode='x unified'
                )
                st.plotly_chart(fig1, use_container_width=True)
                
                # Distribuição
                col1, col2 = st.columns(2)
                
                with col1:
                    multiplicadores_positivos = df[df['multiplicador'] > 0]['multiplicador']
                    if not multiplicadores_positivos.empty:
                        fig2 = go.Figure()
                        fig2.add_trace(go.Histogram(
                            x=multiplicadores_positivos,
                            nbinsx=30,
                            name='Distribuição'
                        ))
                        fig2.add_vline(x=BASE_MULTIPLIER, line_dash="dash", line_color="red")
                        fig2.update_layout(
                            title="Distribuição dos Multiplicadores",
                            xaxis_title="Multiplicador",
                            yaxis_title="Frequência"
                        )
                        st.plotly_chart(fig2, use_container_width=True)
                
                with col2:
                    tipo_counts = df['tipo'].value_counts()
                    if not tipo_counts.empty:
                        fig3 = go.Figure(data=[go.Pie(
                            labels=tipo_counts.index,
                            values=tipo_counts.values,
                            hole=.3
                        )])
                        fig3.update_layout(title="Distribuição dos Tipos de Jogada")
                        st.plotly_chart(fig3, use_container_width=True)
                
                # Padrões
                st.subheader("🔍 Padrões Detectados")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.info(f"""
                    **Sequências**
                    - Maior sequência de vitórias: {patterns['maior_sequencia_vitorias']}
                    - Maior sequência de derrotas: {patterns['maior_sequencia_derrotas']}
                    """)
                
                with col2:
                    st.warning(f"""
                    **Tendência Atual**
                    - Tendência: {patterns['tendencia']}
                    - Volatilidade atual: {patterns['volatilidade_atual']:.3f}
                    """)
                
                with col3:
                    sugestao = "🟢 Jogar" if patterns['tendencia'] == "Alta" else "🟡 Aguardar" if patterns['tendencia'] == "Neutra" else "🔴 Não jogar"
                    confianca = min(100, abs(patterns['volatilidade_atual'] / 0.5) * 100) if patterns['volatilidade_atual'] > 0 else 50
                    st.success(f"""
                    **Sugestão**
                    - Status: {sugestao}
                    - Confiança: {confianca:.1f}%
                    """)
                
                # Dados
                with st.expander("📋 Ver Dados Completos"):
                    st.dataframe(
                        df.style.background_gradient(subset=['multiplicador'], cmap='RdYlGn'),
                        use_container_width=True
                    )
                
                # Download
                csv = df.to_csv(index=False)
                st.download_button(
                    label="📥 Baixar Dados CSV",
                    data=csv,
                    file_name=f"acide_25_analise_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
                
        except Exception as e:
            st.error(f"❌ Erro: {str(e)}")
            st.info("Tente reiniciar o aplicativo ou diminuir o número de simulações.")

# Executar
if __name__ == "__main__":
    main()
