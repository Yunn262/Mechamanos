# bot_acide_fixed.py
import streamlit as st
import pandas as pd
import numpy as np
import random
from datetime import datetime
import matplotlib.pyplot as plt

# ===== CONFIGURAÇÃO =====
st.set_page_config(
    page_title="Acide 2.5 Analyzer",
    page_icon="🎰",
    layout="wide"
)

# ===== DADOS =====
RTP = 96.32
BASE = 1.47

# ===== TÍTULO =====
st.title("🎰 Analisador Acide 2.5")
st.caption(f"RTP: {RTP}% | Multiplicador Base: {BASE}x")

# ===== SIDEBAR =====
with st.sidebar:
    st.header("⚙️ Configurações")
    
    num_jogos = st.number_input(
        "Quantidade de simulações",
        min_value=50,
        max_value=5000,
        value=500,
        step=50
    )
    
    volatilidade = st.select_slider(
        "Nível de Volatilidade",
        options=["Baixa", "Média", "Alta"],
        value="Média"
    )
    
    st.divider()
    
    simular = st.button("🎰 SIMULAR", use_container_width=True, type="primary")

# ===== FUNÇÕES =====
def gerar_multiplicador(base, vol):
    """Gera um multiplicador aleatório"""
    r = random.random()
    
    # Distribuição baseada no RTP
    if r < 0.35:  # 35% perda
        mult = 0
    elif r < 0.55:  # 20% pequeno
        mult = base * random.uniform(0.8, 1.2)
    elif r < 0.75:  # 20% médio
        mult = base * random.uniform(1.2, 2.5)
    elif r < 0.90:  # 15% grande
        mult = base * random.uniform(2.5, 5)
    else:  # 10% especial
        max_mult = {"Baixa": 5, "Média": 15, "Alta": 50}[vol]
        mult = random.uniform(5, max_mult)
    
    # Ajuste RTP
    mult *= (RTP / 100) * random.uniform(0.92, 1.08)
    
    # Ajuste volatilidade
    spread = {"Baixa": 0.2, "Média": 0.4, "Alta": 0.6}[vol]
    mult *= random.uniform(1 - spread, 1 + spread)
    
    return max(0, round(mult, 2))

def simular_jogos(n, base, vol):
    """Simula N jogos"""
    dados = []
    ganhos = 0
    
    for i in range(n):
        mult = gerar_multiplicador(base, vol)
        if mult > 0:
            ganhos += 1
        
        # Classificação
        if mult == 0:
            tipo = "Perda"
        elif mult < base * 1.2:
            tipo = "Pequeno"
        elif mult < base * 2.5:
            tipo = "Médio"
        elif mult < base * 5:
            tipo = "Grande"
        else:
            tipo = "Especial"
        
        dados.append({
            'Jogo': i + 1,
            'Multiplicador': mult,
            'Ganhou': mult > 0,
            'Tipo': tipo
        })
    
    return pd.DataFrame(dados)

# ===== EXECUÇÃO PRINCIPAL =====
if simular:
    try:
        with st.spinner(f"🎰 Simulando {num_jogos} jogos..."):
            # Simular
            df = simular_jogos(num_jogos, BASE, volatilidade)
            
            # ===== MÉTRICAS =====
            st.subheader("📊 Métricas Principais")
            
            col1, col2, col3, col4, col5 = st.columns(5)
            
            rtp_real = (df['Multiplicador'].mean() / BASE) * 100 if BASE > 0 else 0
            taxa_win = (df['Ganhou'].sum() / len(df)) * 100
            media = df['Multiplicador'].mean()
            maximo = df['Multiplicador'].max()
            
            # Tendência simples
            if len(df) >= 20:
                media_recente = df['Multiplicador'].tail(20).mean()
                if media_recente > media * 1.1:
                    tendencia = "🔼 Alta"
                    forca = ((media_recente / media) - 1) * 100
                elif media_recente < media * 0.9:
                    tendencia = "🔽 Baixa"
                    forca = (1 - (media_recente / media)) * 100
                else:
                    tendencia = "➡️ Neutra"
                    forca = 0
            else:
                tendencia = "➡️ Neutra"
                forca = 0
            
            with col1:
                st.metric("🎯 RTP", f"{rtp_real:.1f}%", 
                         delta=f"{rtp_real - RTP:.1f}%")
            
            with col2:
                st.metric("🏆 Vitórias", f"{taxa_win:.1f}%",
                         delta=f"{taxa_win - 40:.1f}%")
            
            with col3:
                st.metric("📊 Média", f"{media:.2f}x",
                         delta=f"{media - BASE:.2f}x")
            
            with col4:
                st.metric("⭐ Máximo", f"{maximo:.2f}x")
            
            with col5:
                st.metric("📈 Tendência", tendencia,
                         delta=f"{forca:.1f}%")
            
            # ===== GRÁFICO 1: Evolução (MATPLOTLIB) =====
            st.subheader("📈 Evolução dos Multiplicadores")
            
            fig, ax = plt.subplots(figsize=(12, 4))
            
            # Plotar dados
            ax.plot(df['Jogo'], df['Multiplicador'], 
                   color='blue', linewidth=1, alpha=0.7, label='Multiplicador')
            
            # Linha base
            ax.axhline(y=BASE, color='red', linestyle='--', 
                      linewidth=2, label=f'Base {BASE}x')
            
            # Média móvel (se tiver dados suficientes)
            if len(df) >= 10:
                media_movel = df['Multiplicador'].rolling(10, min_periods=1).mean()
                ax.plot(df['Jogo'], media_movel, 
                       color='green', linewidth=2, label='Média 10 jogos')
            
            ax.set_xlabel('Número da Jogada')
            ax.set_ylabel('Multiplicador')
            ax.legend(loc='upper left')
            ax.grid(True, alpha=0.3)
            
            st.pyplot(fig)
            plt.close()
            
            # ===== GRÁFICO 2: Distribuição =====
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("📊 Distribuição dos Tipos")
                
                # Contagem dos tipos
                tipos_count = df['Tipo'].value_counts()
                
                # Cores para cada tipo
                cores = {
                    'Perda': '#ff6b6b',
                    'Pequeno': '#ffd93d',
                    'Médio': '#6bcb77',
                    'Grande': '#4d96ff',
                    'Especial': '#9b59b6'
                }
                
                fig2, ax2 = plt.subplots(figsize=(6, 4))
                cores_usadas = [cores.get(tipo, '#95a5a6') for tipo in tipos_count.index]
                ax2.pie(tipos_count.values, labels=tipos_count.index, 
                       autopct='%1.1f%%', colors=cores_usadas, startangle=90)
                ax2.axis('equal')
                st.pyplot(fig2)
                plt.close()
            
            with col2:
                st.subheader("📋 Estatísticas Rápidas")
                
                # Estatísticas em tabela
                stats_data = {
                    'Métrica': [
                        'Total de Jogos',
                        'Jogos Ganhos',
                        'Jogos Perdidos',
                        'Maior Sequência de Vitórias',
                        'Menor Multiplicador',
                        'Maior Multiplicador',
                        'Desvio Padrão'
                    ],
                    'Valor': [
                        len(df),
                        df['Ganhou'].sum(),
                        len(df) - df['Ganhou'].sum(),
                        df['Ganhou'].rolling(10, min_periods=1).sum().max() if len(df) >= 10 else 0,
                        df['Multiplicador'].min(),
                        df['Multiplicador'].max(),
                        f"{df['Multiplicador'].std():.2f}"
                    ]
                }
                stats_df = pd.DataFrame(stats_data)
                st.dataframe(stats_df, hide_index=True, use_container_width=True)
            
            # ===== SUGESTÃO =====
            st.subheader("💡 Análise e Sugestão")
            
            # Determinar sugestão baseada nos dados
            if tendencia == "🔼 Alta" and rtp_real > RTP * 0.98:
                st.success("""
                ✅ **Momento Favorável!**
                - Tendência de alta identificada
                - RTP acima da média esperada
                - Considere aumentar gradualmente as apostas
                """)
            elif tendencia == "🔽 Baixa" or rtp_real < RTP * 0.92:
                st.warning("""
                ⚠️ **Momento Desfavorável**
                - Tendência de baixa identificada
                - RTP abaixo da média esperada
                - Recomendado reduzir ou pausar apostas
                """)
            else:
                st.info("""
                📊 **Mercado Neutro**
                - Sem tendência clara identificada
                - Mantenha a estratégia atual
                - Aguarde próximos sinais
                """)
            
            # ===== DADOS COMPLETOS =====
            with st.expander("📋 Ver Dados Completos"):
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
                    file_name=f"acide_25_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
    
    except Exception as e:
        st.error(f"❌ Erro durante a simulação: {str(e)}")
        st.info("Tente diminuir o número de simulações ou reiniciar o aplicativo.")

else:
    # ===== TELA INICIAL =====
    st.info("👈 Configure os parâmetros no menu lateral e clique em SIMULAR")
    
    st.subheader("🎯 Sobre o Analisador")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("🎰 Jogo", "Acide 2.5")
    with col2:
        st.metric("📊 RTP", "96.32%")
    with col3:
        st.metric("⚡ Base", "1.47x")
    
    st.caption("""
    ### Como funciona:
    1. **Configure** o número de simulações e volatilidade
    2. **Clique em SIMULAR** para gerar os resultados
    3. **Analise** as métricas e gráficos
    4. **Use** as sugestões para tomar decisões
    
    ⚠️ **Aviso:** Ferramenta educacional. Não garante resultados em jogos reais.
    """)

# ===== FOOTER =====
st.divider()
st.caption(f"🕐 Última atualização: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
