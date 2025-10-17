import sqlite3
import pandas as pd
import os

def export_to_csv():
    conn = sqlite3.connect('database/ecommerce.db')
    
    # Lista de tabelas
    tables = ['customers', 'orders', 'order_items', 'products', 'order_payments']
    
    # Pasta para CSVs
    csv_dir = 'powerbi/csv_data'
    os.makedirs(csv_dir, exist_ok=True)
    
    for table in tables:
        df = pd.read_sql_query(f"SELECT * FROM {table}", conn)
        df.to_csv(f'{csv_dir}/{table}.csv', index=False, encoding='utf-8')
        print(f"✅ {table} exportada: {len(df)} registros")
    
    conn.close()
    print("🎉 Todos os CSVs exportados para powerbi/csv_data/")

export_to_csv()