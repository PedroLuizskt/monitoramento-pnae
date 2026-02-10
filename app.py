# --- BLOCO 1: IMPORTS E CONFIGURAÇÃO ---
import os
import re
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from fpdf import FPDF
from fpdf.enums import XPos, YPos
from datetime import datetime

st.set_page_config(
    page_title="AgroAnalytics - Monitoramento",
    layout="wide",
    initial_sidebar_state="expanded",
    page_icon="🌱"
)

AGRO_PALETTE = ["#00E676", "#FFD700", "#00B8D4", "#69F0AE", "#B2FF59"]

SIGLAS_MAP = {
    "Programa Nacional de Alimentação Escolar (PNAE)": "PNAE",
    "Programa de Aquisição de Alimentos (PAA)": "PAA",
    "Programas estaduais": "Estaduais",
    "Programas próprios": "Próprios",
    "Não informado": "N/I",
    "Total": "Total"
}

# --- BLOCO 2: CARGA E ENGENHARIA DE DADOS ---
@st.cache_data(ttl=3600)
def load_data() -> pd.DataFrame:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(base_dir, 'data', 'processed', 'tabela10384_processed.parquet')

    if not os.path.exists(file_path):
        st.error(f"Base de dados não encontrada: {file_path}")
        st.stop()

    df = pd.read_parquet(file_path)

    df['sigla'] = df['tipo_programa'].map(SIGLAS_MAP).fillna(df['tipo_programa'])

    def extract_uf(text: str) -> str:
        match = re.search(r'\(([A-Z]{2})\)$', text)
        return match.group(1) if match else "BR/Reg"
    
    df['uf_filtro'] = df['nome_territorio'].apply(extract_uf)

    return df

# --- BLOCO 3: SIDEBAR ---
def sidebar_filters(df: pd.DataFrame):
    st.sidebar.markdown("## 🛰️ Filtros Avançados")
    
    opts_nivel = df['nivel_territorial'].unique()
    sel_nivel = st.sidebar.selectbox("Nível de Análise", opts_nivel, index=0)
    df_step1 = df[df['nivel_territorial'] == sel_nivel].copy()

    opts_local = sorted(df_step1['nome_territorio'].unique())
    sel_local = st.sidebar.multiselect("Território Alvo", opts_local, default=opts_local[:1])
    
    opts_prog = sorted(df['sigla'].unique())
    def_prog = [p for p in opts_prog if p not in ['Total', 'N/I']]
    sel_prog = st.sidebar.multiselect("Programas", opts_prog, default=def_prog)

    if sel_local:
        df_step1 = df_step1[df_step1['nome_territorio'].isin(sel_local)]
    
    return df_step1, sel_prog

# --- BLOCO 4: KPIS ---
def render_kpis(df: pd.DataFrame, sel_prog: list):
    df_total_row = df[df['sigla'] == 'Total']
    univ_val = df_total_row['total'].sum() if not df_total_row.empty else df['total'].max()

    df_adh = df[(df['sigla'].isin(sel_prog)) & (df['sigla'] != 'Total')]
    adh_val = df_adh['total'].sum()

    if not df_adh.empty:
        grp = df_adh.groupby('sigla')['total'].sum()
        lid_nome = grp.idxmax()
        lid_val = grp.max()
        lid_share = (lid_val / univ_val * 100) if univ_val > 0 else 0
    else:
        lid_nome = "-"
        lid_share = 0

    cols = st.columns(4)
    kpi_style = """
    <div style='background-color: #1E1E1E; padding: 15px; border-radius: 8px; border-left: 5px solid #00E676;'>
        <p style='color: #888; font-size: 14px; margin:0;'>{}</p>
        <h3 style='color: #FFF; font-size: 24px; margin:0;'>{}</h3>
    </div>
    """
    
    with cols[0]:
        st.markdown(kpi_style.format("Municípios Monitorados", f"{univ_val:,.0f}"), unsafe_allow_html=True)
    with cols[1]:
        st.markdown(kpi_style.format("Total de Adesões", f"{adh_val:,.0f}"), unsafe_allow_html=True)
    with cols[2]:
        val_display = f"{lid_share:.1f}%"
        st.markdown(kpi_style.format(f"Share Líder ({lid_nome})", val_display), unsafe_allow_html=True)
    with cols[3]:
        ratio = (adh_val / univ_val) if univ_val > 0 else 0
        st.markdown(kpi_style.format("Densidade (Prog/Mun)", f"{ratio:.2f}"), unsafe_allow_html=True)

    return univ_val, lid_nome, adh_val

# --- BLOCO 5: PDF REPORT ---
def generate_pdf(df: pd.DataFrame, univ: int, lider: str):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "Relatorio Executivo - AgroAnalytics", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 10, f"Gerado em: {datetime.now().strftime('%d/%m/%Y')}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    
    pdf.ln(5)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 10, f"Resumo: {univ} Municipios | Lider: {lider}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    
    pdf.ln(5)
    col_w = [80, 40, 40]
    headers = ["Localidade", "Programa", "Adesoes"]
    
    for i, h in enumerate(headers):
        pdf.cell(col_w[i], 8, h, 1, align='C', new_x=(XPos.RIGHT if i<2 else XPos.LMARGIN), new_y=(YPos.TOP if i<2 else YPos.NEXT))
    
    pdf.set_font("Helvetica", "", 10)
    df_p = df[df['sigla'] != 'Total'].sort_values('total', ascending=False).head(20)
    
    for _, r in df_p.iterrows():
        loc = str(r['nome_territorio']).encode('latin-1', 'replace').decode('latin-1')
        sig = str(r['sigla']).encode('latin-1', 'replace').decode('latin-1')
        val = str(r['total'])
        
        pdf.cell(col_w[0], 7, loc, 1)
        pdf.cell(col_w[1], 7, sig, 1, align='C')
        pdf.cell(col_w[2], 7, val, 1, align='R', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        
    return bytes(pdf.output())

# --- BLOCO 6: MAIN APP ---
def main():
    df = load_data()
    
    st.markdown("<h1 style='text-align: center; color: #00E676;'>🌱 Monitoramento de Políticas Públicas (SIDRA)</h1>", unsafe_allow_html=True)
    
    st.markdown("""
    <div style='background-color: #1E1E1E; padding: 15px; border-radius: 5px; margin-bottom: 20px; border-left: 5px solid #00E676;'>
        <p style='color: #E0E0E0; font-size: 16px; margin: 0;'>
            <b>📡 Contexto Estratégico:</b> Painel analítico baseado na Pesquisa de Informações Básicas Municipais (<b>MUNIC/IBGE</b>). 
            Monitora a capilaridade do <b>PNAE</b> (Lei nº 11.947/2009 - Alimentação Escolar) e 
            <b>PAA</b> (Lei nº 14.628/2023 - Aquisição de Alimentos), instrumentos essenciais para a segurança alimentar e fortalecimento da agricultura familiar.
        </p>
    </div>
    """, unsafe_allow_html=True)

    df_geo, sel_prog = sidebar_filters(df)
    
    if df_geo.empty:
        st.warning("Sem dados para os filtros aplicados.")
        return

    univ, lid, adh = render_kpis(df_geo, sel_prog)
    st.markdown("---")

    df_viz = df_geo[df_geo['sigla'].isin(sel_prog)].copy()
    
    tab1, tab2 = st.tabs(["📊 Dashboard Estratégico", "💾 Extração de Dados"])

    with tab1:
        c1, c2 = st.columns([1, 1])
        
        with c1:
            st.markdown("### 🏆 Ranking de Adesão")
            df_rank = df_viz.groupby('sigla')['total'].sum().reset_index().sort_values('total')
            
            fig_bar = px.bar(
                df_rank, x='total', y='sigla', orientation='h', text_auto=True,
                color='sigla', color_discrete_sequence=AGRO_PALETTE
            )
            fig_bar.update_layout(
                template="plotly_dark", 
                paper_bgcolor="rgba(0,0,0,0)", 
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=False,
                margin=dict(l=0, r=0, t=30, b=0)
            )
            st.plotly_chart(fig_bar, use_container_width=True)

        with c2:
            st.markdown("### 🇧🇷 Distribuição Geográfica (Top 10)")
            # Novo Gráfico de Donut
            df_geo_rank = df_viz.groupby('nome_territorio')['total'].sum().reset_index().sort_values('total', ascending=False).head(10)
            
            fig_donut = px.pie(
                df_geo_rank, 
                values='total', 
                names='nome_territorio',
                hole=0.4, # Transforma Pizza em Donut
                color_discrete_sequence=px.colors.sequential.Greens_r # Gradiente verde reverso (mais forte = maior)
            )
            
            fig_donut.update_traces(textposition='inside', textinfo='percent+label')
            fig_donut.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=False,
                margin=dict(l=0, r=0, t=30, b=0)
            )
            st.plotly_chart(fig_donut, use_container_width=True)

        st.markdown("### 🔥 Mapa de Calor: Programa x Porte do Município")
        
        # Parágrafo Explicativo (Nova Inserção)
        st.markdown("""
        <p style='color: #888; font-size: 14px; margin-bottom: 10px;'>
            <i>Esta matriz de densidade permite identificar nichos de atuação. Cores mais intensas indicam maior concentração de adesões, 
            revelando se um programa é focado em pequenas cidades (<b>< 5k</b>) ou grandes metrópoles.</i>
        </p>
        """, unsafe_allow_html=True)
        
        cols_fx = [c for c in df_viz.columns if any(x in c for x in ['ate_', 'de_', 'mais_'])]
        df_melt = df_viz.melt(id_vars=['sigla'], value_vars=cols_fx, var_name='faixa', value_name='qtd')
        
        lbl_map = {
            'ate_5000': '< 5k', 'de_5001_a_10000': '5k-10k', 'de_10001_a_20000': '10k-20k',
            'de_20001_a_50000': '20k-50k', 'de_50001_a_100000': '50k-100k',
            'de_100001_a_500000': '100k-500k', 'mais_de_500000': '> 500k'
        }
        df_melt['faixa'] = df_melt['faixa'].map(lbl_map)
        
        df_heat = df_melt.groupby(['sigla', 'faixa'])['qtd'].sum().reset_index()
        
        order_fx = ['< 5k', '5k-10k', '10k-20k', '20k-50k', '50k-100k', '100k-500k', '> 500k']
        
        fig_heat = go.Figure(data=go.Heatmap(
            z=df_heat['qtd'],
            x=df_heat['faixa'],
            y=df_heat['sigla'],
            colorscale='Greens',
            text=df_heat['qtd'],
            texttemplate="%{text}",
            xgap=2, ygap=2
        ))
        
        fig_heat.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis={'categoryarray': order_fx, 'categoryorder': 'array', 'title': 'Porte Populacional'},
            yaxis={'title': ''},
            height=400
        )
        st.plotly_chart(fig_heat, use_container_width=True)

    with tab2:
        st.dataframe(df_viz, use_container_width=True)
        c_dl1, c_dl2 = st.columns(2)
        
        with c_dl1:
            st.download_button("💾 CSV", df_viz.to_csv(index=False).encode('utf-8'), "data.csv", "text/csv", use_container_width=True)
        with c_dl2:
            if st.button("📄 PDF Report", use_container_width=True):
                st.download_button("⬇️ Baixar PDF", generate_pdf(df_geo, univ, lid), "report.pdf", "application/pdf", use_container_width=True)
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; font-size: 14px; color: #888; margin-top: 20px;'>
        Desenvolvido por <b style='color: #00E676;'>Pedro Luiz</b> - Engenheiro Florestal & Cientista de Dados Geoespaciais.
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()