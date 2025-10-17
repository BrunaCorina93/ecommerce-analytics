import sqlite3
import pandas as pd


def complete_ecommerce_analysis():
    conn = sqlite3.connect('database/ecommerce.db')
    
    print("🛍️ ANÁLISE COMPLETA DO E-COMMERCE")
    print("=" * 60)
    
    # 1. 📈 PERFORMANCE DE VENDAS POR MÊS
    print("\n1. 📈 PERFORMANCE DE VENDAS POR MÊS")
    query1 = """
    SELECT 
        strftime('%Y-%m', o.order_purchase_timestamp) as mes,
        COUNT(DISTINCT o.order_id) as total_pedidos,
        SUM(oi.price) as receita_total,
        AVG(oi.price) as ticket_medio
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY mes
    ORDER BY mes;
    """
    df1 = pd.read_sql_query(query1, conn)
    print(df1.to_string(index=False))
    
    # 2. 🏆 TOP 10 CLIENTES QUE MAIS COMPRAM
    print("\n2. 🏆 TOP 10 CLIENTES QUE MAIS COMPRAM")
    query2 = """
    SELECT 
        c.customer_id,
        COUNT(DISTINCT o.order_id) as total_pedidos,
        SUM(oi.price) as total_gasto
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY c.customer_id
    ORDER BY total_gasto DESC
    LIMIT 10;
    """
    df2 = pd.read_sql_query(query2, conn)
    print(df2.to_string(index=False))
    
    # 3. 📊 MÉTODOS DE PAGAMENTO
    print("\n3. 📊 ANÁLISE DE MÉTODOS DE PAGAMENTO")
    query3 = """
    SELECT 
        payment_type,
        COUNT(*) as total_transacoes,
        SUM(payment_value) as valor_total,
        AVG(payment_value) as valor_medio
    FROM order_payments
    GROUP BY payment_type
    ORDER BY valor_total DESC;
    """
    df3 = pd.read_sql_query(query3, conn)
    print(df3.to_string(index=False))
    
    # 4. 🚚 ANÁLISE DE FRETE
    print("\n4. 🚚 ANÁLISE DE FRETE")
    query4 = """
    SELECT 
        ROUND(AVG(freight_value), 2) as frete_medio,
        ROUND(MAX(freight_value), 2) as frete_maximo,
        ROUND(MIN(freight_value), 2) as frete_minimo,
        ROUND(SUM(freight_value), 2) as total_frete
    FROM order_items;
    """
    df4 = pd.read_sql_query(query4, conn)
    print(df4.to_string(index=False))
    
    # 5. 📦 STATUS DOS PEDIDOS
    print("\n5. 📦 DISTRIBUIÇÃO DE STATUS DOS PEDIDOS")
    query5 = """
    SELECT 
        order_status,
        COUNT(*) as total_pedidos,
        ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM orders), 2) as percentual
    FROM orders
    GROUP BY order_status
    ORDER BY total_pedidos DESC;
    """
    df5 = pd.read_sql_query(query5, conn)
    print(df5.to_string(index=False))
    
    # 6. 🗺️ VENDAS POR ESTADO
    print("\n6. 🗺️ TOP 10 ESTADOS COM MAIS VENDAS")
    query6 = """
    SELECT 
        c.customer_state as estado,
        COUNT(DISTINCT o.order_id) as total_pedidos,
        SUM(oi.price) as receita_total
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY c.customer_state
    ORDER BY receita_total DESC
    LIMIT 10;
    """
    df6 = pd.read_sql_query(query6, conn)
    print(df6.to_string(index=False))
    
    # 7. ⏱️ TEMPO DE ENTREGA
    print("\n7. ⏱️ ANÁLISE DE TEMPO DE ENTREGA")
    query7 = """
    SELECT 
        ROUND(AVG(JULIANDAY(o.order_delivered_customer_date) - 
              JULIANDAY(o.order_purchase_timestamp)), 2) as dias_entrega_medio,
        ROUND(MAX(JULIANDAY(o.order_delivered_customer_date) - 
              JULIANDAY(o.order_purchase_timestamp)), 2) as dias_entrega_maximo
    FROM orders o
    WHERE o.order_status = 'delivered' 
    AND o.order_delivered_customer_date IS NOT NULL;
    """
    df7 = pd.read_sql_query(query7, conn)
    print(df7.to_string(index=False))
    
    conn.close()
    print("\n🎉 ANÁLISE CONCLUÍDA!")

if __name__ == "__main__":
    complete_ecommerce_analysis()