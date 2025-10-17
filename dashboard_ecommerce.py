import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np

# Configuração da página
st.set_page_config(
    page_title="E-commerce Analytics",
    page_icon="🛍️",
    layout="wide"
)

# Título
st.title("🛍️ E-commerce Analytics Dashboard")
st.markdown("Análise de dados reais do e-commerce brasileiro")

# Conectar ao banco
@st.cache_data
def load_data():
    conn = sqlite3.connect('database/ecommerce.db')
    
    # Carregar dados
    customers = pd.read_sql("SELECT * FROM customers", conn)
    orders = pd.read_sql("SELECT * FROM orders", conn)
    order_items = pd.read_sql("SELECT * FROM order_items", conn)
    products = pd.read_sql("SELECT * FROM products", conn)
    order_payments = pd.read_sql("SELECT * FROM order_payments", conn)
    
    conn.close()
    
    # Juntar dados
    df = order_items.merge(orders, on='order_id')\
                   .merge(customers, on='customer_id')\
                   .merge(products, on='product_id')\
                   .merge(order_payments, on='order_id')
    
    return df

# 1. FUNIL DE VENDAS
def analise_funil_vendas(df):
    st.header("🔄 Funil de Vendas")
    
    # Simular dados do funil (na prática, viriam do seu banco)
    funil_data = {
        'Estágio': ['Visitantes', 'Produtos Visualizados', 'Carrinho', 'Checkout', 'Compra Finalizada'],
        'Quantidade': [10000, 4000, 1500, 800, 650],
        'Taxa_Conversao': [100, 40, 15, 8, 6.5]
    }
    funil_df = pd.DataFrame(funil_data)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Gráfico de funil
        fig = px.funnel(funil_df, x='Quantidade', y='Estágio', 
                       title='Funil de Conversão de Vendas',
                       color='Taxa_Conversao')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📊 Métricas do Funil")
        
        # Calcular taxas entre estágios
        st.metric("Taxa Carrinho → Checkout", 
                 f"{(funil_data['Quantidade'][3]/funil_data['Quantidade'][2]*100):.1f}%")
        st.metric("Taxa Checkout → Compra", 
                 f"{(funil_data['Quantidade'][4]/funil_data['Quantidade'][3]*100):.1f}%")
        st.metric("Conversão Total", 
                 f"{(funil_data['Quantidade'][4]/funil_data['Quantidade'][0]*100):.1f}%")
        
        # Recomendações
        with st.expander("💡 Recomendações"):
            st.write("""
            - **Otimizar checkout**: 8% de conversão pode ser melhorado
            - **Recuperar carrinhos abandonados**: 1.500 oportunidades
            - **Melhorar UX mobile**: Aumentar taxa de visualização → carrinho
            """)

# 2. ANÁLISE RFM
def analise_rfm(df):
    st.header("👥 Segmentação RFM de Clientes")
    
    # Calcular RFM
    df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'])
    max_date = df['order_purchase_timestamp'].max()
    
    rfm = df.groupby('customer_id').agg({
        'order_purchase_timestamp': lambda x: (max_date - x.max()).days,
        'order_id': 'nunique',
        'price': 'sum'
    }).rename(columns={
        'order_purchase_timestamp': 'Recencia',
        'order_id': 'Frequencia', 
        'price': 'Monetario'
    })
    
    # Classificar em quintis
    rfm['R_Score'] = pd.qcut(rfm['Recencia'], 5, labels=[5, 4, 3, 2, 1])
    rfm['F_Score'] = pd.qcut(rfm['Frequencia'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5])
    rfm['M_Score'] = pd.qcut(rfm['Monetario'], 5, labels=[1, 2, 3, 4, 5])
    
    rfm['RFM_Score'] = rfm['R_Score'].astype(str) + rfm['F_Score'].astype(str) + rfm['M_Score'].astype(str)
    
    # Segmentação baseada no RFM
    def segmentar_rfm(row):
        if row['R_Score'] >= 4 and row['F_Score'] >= 4 and row['M_Score'] >= 4:
            return 'Clientes Ouro'
        elif row['R_Score'] >= 3 and row['F_Score'] >= 3 and row['M_Score'] >= 3:
            return 'Clientes Prata'
        elif row['R_Score'] >= 2 and row['F_Score'] >= 2:
            return 'Clientes Bronze'
        else:
            return 'Clientes Inativos'
    
    rfm['Segmento'] = rfm.apply(segmentar_rfm, axis=1)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Gráfico de segmentos
        segment_counts = rfm['Segmento'].value_counts()
        fig = px.pie(values=segment_counts.values, 
                    names=segment_counts.index,
                    title='Distribuição de Segmentos de Clientes',
                    color=segment_counts.index,
                    color_discrete_map={
                        'Clientes Ouro': 'gold',
                        'Clientes Prata': 'silver', 
                        'Clientes Bronze': 'peru',
                        'Clientes Inativos': 'gray'
                    })
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📈 Métricas RFM")
        
        for segmento in ['Clientes Ouro', 'Clientes Prata', 'Clientes Bronze', 'Clientes Inativos']:
            count = len(rfm[rfm['Segmento'] == segmento])
            percent = (count / len(rfm)) * 100
            st.metric(segmento, f"{count} clientes", f"{percent:.1f}%")
        
        with st.expander("🎯 Ações por Segmento"):
            st.write("""
            **Clientes Ouro**: Fidelização, programas VIP, ofertas exclusivas
            **Clientes Prata**: Upsell, frequência de compra, cross-sell  
            **Clientes Bronze**: Re-engajamento, ofertas pontuais
            **Clientes Inativos**: Campanhas de reactivação, desconto agressivo
            """)

# 3. MÉTRICAS DE MARKETING
def metricas_marketing(df):
    st.header("📢 Métricas de Marketing")
    
    # Calcular métricas básicas
    total_clientes = df['customer_id'].nunique()
    total_vendas = df['price'].sum()
    ticket_medio = total_vendas / df['order_id'].nunique()
    
    # Simular métricas de marketing (em um caso real viriam de outras fontes)
    cac_estimado = 45.00  # Custo de Aquisição por Cliente
    ltv_medio = df.groupby('customer_id')['price'].sum().mean()
    roi_estimado = (ltv_medio / cac_estimado - 1) * 100
    churn_estimado = 12.5  # Percentual
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("💸 CAC Estimado", f"R$ {cac_estimado:.2f}")
    
    with col2:
        st.metric("💰 LTV Médio", f"R$ {ltv_medio:.2f}")
    
    with col3:
        st.metric("📈 ROI Estimado", f"{roi_estimado:.1f}%")
    
    with col4:
        st.metric("📉 Churn Rate", f"{churn_estimado:.1f}%")
    
    # Análise de ROI por segmento
    st.subheader("📊 Análise de Retorno por Segmento")
    
    roi_data = {
        'Segmento': ['Google Ads', 'Facebook Ads', 'Email Marketing', 'Influencers', 'SEO'],
        'Investimento': [50000, 35000, 8000, 20000, 15000],
        'Retorno': [75000, 42000, 25000, 18000, 45000],
        'ROI': [50, 20, 212.5, -10, 200]
    }
    roi_df = pd.DataFrame(roi_data)
    
    fig = px.bar(roi_df, x='Segmento', y='ROI',
                title='ROI por Canal de Marketing',
                color='ROI',
                color_continuous_scale='RdYlGn')
    st.plotly_chart(fig, use_container_width=True)
    
    # Recomendações de investimento
    with st.expander("💡 Recomendações de Marketing"):
        st.write("""
        **🎯 Priorizar Alto ROI:**
        - Email Marketing (ROI: 212.5%)
        - SEO (ROI: 200%)
        
        **📊 Otimizar:**
        - Google Ads (ROI: 50%) - testar novas audiences
        - Facebook Ads (ROI: 20%) - revisar criativos
        
        **🚨 Revisar:**
        - Influencers (ROI: -10%) - reconsiderar parcerias
        """)

# 4. SISTEMA DE INSIGHTS AUTOMÁTICOS
def insights_automaticos(df):
    st.header("💡 Insights Automáticos")
    
    insights = []
    
    try:
        # Insight 1: Categoria em crescimento (corrigido)
        if 'product_category_name' in df.columns and 'mes' in df.columns:
            vendas_mensais = df.groupby(['product_category_name', 'mes'])['price'].sum().reset_index()
            
            # Calcular crescimento da última para a penúltima mês
            ultimos_meses = vendas_mensais['mes'].unique()[-2:]  # Pega os 2 últimos meses
            if len(ultimos_meses) == 2:
                vendas_ultimo = vendas_mensais[vendas_mensais['mes'] == ultimos_meses[1]].set_index('product_category_name')['price']
                vendas_anterior = vendas_mensais[vendas_mensais['mes'] == ultimos_meses[0]].set_index('product_category_name')['price']
                
                crescimento = ((vendas_ultimo - vendas_anterior) / vendas_anterior * 100).dropna()
                
                if not crescimento.empty:
                    categoria_crescimento = crescimento.idxmax()
                    taxa_crescimento = crescimento.max()
                    
                    insights.append({
                        'titulo': f'📈 Categoria em Alta: {categoria_crescimento}',
                        'descricao': f'Crescimento de {taxa_crescimento:.1f}% no último mês',
                        'impacto': 'Alto',
                        'acao': 'Aumentar investimento em marketing nesta categoria'
                    })
    except Exception as e:
        st.warning(f"Insight 1 com problema: {e}")
    
    try:
        # Insight 2: Estado com maior potencial (corrigido)
        if 'customer_state' in df.columns:
            vendas_estado = df.groupby('customer_state')['price'].sum()
            if not vendas_estado.empty:
                estado_menor_vendas = vendas_estado.idxmin()
                valor_menor_vendas = vendas_estado.min()
                
                insights.append({
                    'titulo': f'🎯 Oportunidade: Estado {estado_menor_vendas}',
                    'descricao': f'Estado com menor faturamento (R$ {valor_menor_vendas:,.2f}), alto potencial de crescimento',
                    'impacto': 'Médio',
                    'acao': 'Campanha regional específica para este estado'
                })
    except Exception as e:
        st.warning(f"Insight 2 com problema: {e}")
    
    try:
        # Insight 3: Sazonalidade (CORRIGIDO - sem idxmax)
        if 'order_purchase_timestamp' in df.columns:
            df['mes_num'] = pd.to_datetime(df['order_purchase_timestamp']).dt.month
            vendas_mes = df.groupby('mes_num')['price'].sum()
            
            if not vendas_mes.empty and len(vendas_mes) > 0:
                # Encontrar o mês com maior venda de forma segura
                mes_pico = vendas_mes.index[np.argmax(vendas_mes.values)]
                valor_pico = vendas_mes.max()
                
                # Mapear números para nomes dos meses
                meses_nomes = {
                    1: 'Janeiro', 2: 'Fevereiro', 3: 'Março', 4: 'Abril',
                    5: 'Maio', 6: 'Junho', 7: 'Julho', 8: 'Agosto',
                    9: 'Setembro', 10: 'Outubro', 11: 'Novembro (Black Friday)', 
                    12: 'Dezembro (Natal)'
                }
                
                nome_mes = meses_nomes.get(mes_pico, f'Mês {mes_pico}')
                
                insights.append({
                    'titulo': f'🎄 Pico de Vendas: {nome_mes}',
                    'descricao': f'Mês com maior volume de vendas (R$ {valor_pico:,.2f})',
                    'impacto': 'Alto', 
                    'acao': 'Preparar estoque e campanhas antecipadas para este período'
                })
    except Exception as e:
        st.warning(f"Insight 3 com problema: {e}")
    
    try:
        # Insight 4: Método de pagamento preferido (corrigido)
        if 'payment_type' in df.columns and 'order_id' in df.columns:
            pagamento_counts = df.groupby('payment_type')['order_id'].nunique()
            if not pagamento_counts.empty:
                pagamento_preferido = pagamento_counts.idxmax()
                total_pedidos = pagamento_counts.max()
                
                insights.append({
                    'titulo': f'💳 Pagamento Preferido: {pagamento_preferido}',
                    'descricao': f'Método mais utilizado ({total_pedidos} pedidos)',
                    'impacto': 'Médio',
                    'acao': 'Otimizar experiência e promover este método de pagamento'
                })
    except Exception as e:
        st.warning(f"Insight 4 com problema: {e}")
    
    try:
        # Insight 5: Categoria com maior ticket médio (corrigido)
        if 'product_category_name' in df.columns and 'price' in df.columns:
            ticket_categorias = df.groupby('product_category_name')['price'].mean()
            if not ticket_categorias.empty:
                categoria_alto_ticket = ticket_categorias.idxmax()
                valor_ticket = ticket_categorias.max()
                
                insights.append({
                    'titulo': f'💰 Alto Ticket: {categoria_alto_ticket}',
                    'descricao': f'Categoria com maior ticket médio (R$ {valor_ticket:.2f})',
                    'impacto': 'Alto',
                    'acao': 'Focar em cross-sell e up-sell para esta categoria'
                })
    except Exception as e:
        st.warning(f"Insight 5 com problema: {e}")
    
    # Insights de fallback caso alguns falhem
    if len(insights) < 3:
        try:
            # Insight fallback: Clientes recorrentes
            clientes_recorrentes = df.groupby('customer_id')['order_id'].nunique()
            if len(clientes_recorrentes[clientes_recorrentes > 1]) > 0:
                insights.append({
                    'titulo': '👑 Clientes Recorrentes',
                    'descricao': f'{len(clientes_recorrentes[clientes_recorrentes > 1])} clientes fizeram mais de 1 compra',
                    'impacto': 'Alto',
                    'acao': 'Criar programa de fidelidade para clientes recorrentes'
                })
        except:
            pass
    
    if len(insights) < 4:
        insights.append({
            'titulo': '🚚 Otimização de Entrega',
            'descricao': 'Analisar tempo de entrega por região para melhorar experiência',
            'impacto': 'Médio', 
            'acao': 'Otimizar logística para regiões com maior tempo de entrega'
        })
    
    # Mostrar insights
    if not insights:
        st.warning("Não foi possível gerar insights automáticos. Verifique os dados.")
        return
    
    for i, insight in enumerate(insights[:5], 1):
        with st.expander(f"🔍 Insight #{i}: {insight['titulo']}"):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.write(f"**Descrição**: {insight['descricao']}")
                st.write(f"**Ação Recomendada**: {insight['acao']}")
            with col2:
                cor = "🟢" if insight['impacto'] == 'Alto' else "🟡" if insight['impacto'] == 'Médio' else "🔴"
                st.metric("Impacto", f"{cor} {insight['impacto']}")
# 5. RECOMENDAÇÕES DE AÇÕES
def recomendacoes_acoes(df):
    st.header("🎯 Plano de Ações Recomendadas")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("🚀 Prioridade Alta")
        st.write("""
        **1. Campanha Reactivação**
        - Clientes inativos há +90 dias
        - Desconto de 25% na primeira compra
        - Meta: 15% de reconversão
        
        **2. Otimização Checkout**  
        - Simplificar formulários
        - Adicionar mais opções de pagamento
        - Meta: +5% conversão
        """)
    
    with col2:
        st.subheader("📈 Prioridade Média")
        st.write("""
        **1. Programa Fidelidade**
        - Clientes Ouro e Prata
        - Benefícios exclusivos
        - Meta: +20% retenção
        
        **2. SEO Categorias**
        - Conteúdo para categorias em crescimento
        - Meta: +30% tráfego orgânico
        """)
    
    with col3:
        st.subheader("🔧 Manutenção")
        st.write("""
        **1. Monitoramento Diário**
        - Métricas-chave do funil
        - Alertas de performance
        
        **2. Relatórios Semanais**
        - Análise por segmento
        - Performance por canal
        """)
    
    # KPIs esperados
    st.subheader("📊 KPIs Esperados com Implementação")
    
    kpi_data = {
        'KPI': ['Conversão Total', 'Ticket Médio', 'Retenção 90 dias', 'CAC', 'ROI Marketing'],
        'Atual': ['6.5%', 'R$ 145,00', '45%', 'R$ 45,00', '62%'],
        'Meta_90_dias': ['8.0%', 'R$ 155,00', '52%', 'R$ 42,00', '75%']
    }
    st.dataframe(pd.DataFrame(kpi_data), use_container_width=True)

def main():
    # Carregar dados
    with st.spinner('Carregando dados do e-commerce...'):
        df = load_data()
    
    # Sidebar com filtros globais
    st.sidebar.header("🔧 Filtros Globais")
    
    # Filtro por data
    df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'])
    df['mes'] = df['order_purchase_timestamp'].dt.to_period('M').astype(str)
    
    min_date = df['order_purchase_timestamp'].min().date()
    max_date = df['order_purchase_timestamp'].max().date()
    
    date_range = st.sidebar.date_input(
        "Período de Análise",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )
    
    if len(date_range) == 2:
        start_date, end_date = date_range
        df = df[(df['order_purchase_timestamp'].dt.date >= start_date) & 
                (df['order_purchase_timestamp'].dt.date <= end_date)]
    
    # Filtro por estado
    estados = ['Todos'] + sorted(df['customer_state'].unique().tolist())
    estado_selecionado = st.sidebar.selectbox("Estado", estados)
    
    if estado_selecionado != 'Todos':
        df = df[df['customer_state'] == estado_selecionado]
    
    # Métricas principais
    st.header("📊 Visão Geral")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_vendas = df['price'].sum()
        st.metric("💰 Total em Vendas", f"R$ {total_vendas:,.2f}")
    
    with col2:
        total_pedidos = df['order_id'].nunique()
        st.metric("📦 Total de Pedidos", f"{total_pedidos:,}")
    
    with col3:
        ticket_medio = df['price'].mean()
        st.metric("🎫 Ticket Médio", f"R$ {ticket_medio:,.2f}")
    
    with col4:
        total_clientes = df['customer_id'].nunique()
        st.metric("👥 Total de Clientes", f"{total_clientes:,}")
    
    # Chamar todas as novas funções
    analise_funil_vendas(df)
    st.markdown("---")
    analise_rfm(df)
    st.markdown("---")
    metricas_marketing(df)
    st.markdown("---")
    insights_automaticos(df)
    st.markdown("---")
    recomendacoes_acoes(df)

if __name__ == "__main__":
    main()