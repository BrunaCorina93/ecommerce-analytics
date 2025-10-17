import sqlite3
import pandas as pd

def test_queries():
    conn = sqlite3.connect('database/ecommerce.db')
    
    # Consulta 1: Top 10 produtos mais vendidos
    query1 = """
    SELECT p.product_category_name, COUNT(oi.order_id) as total_vendas
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    GROUP BY p.product_category_name
    ORDER BY total_vendas DESC
    LIMIT 10
    """
    
    print("🛍️ TOP 10 Categorias Mais Vendidas:")
    df1 = pd.read_sql_query(query1, conn)
    print(df1)
    
    conn.close()

test_queries()