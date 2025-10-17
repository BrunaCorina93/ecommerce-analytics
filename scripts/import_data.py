import sqlite3
import pandas as pd
import os
from pathlib import Path

def import_ecommerce_data():
    # Configurar caminhos
    base_dir = Path(__file__).parent.parent
    data_dir = base_dir / "database" / "data"
    db_path = base_dir / "database" / "ecommerce.db"
    
    # Conectar ao banco
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Mapeamento de arquivos para tabelas
    file_to_table = {
        "olist_customers_dataset.csv": "customers",
        "olist_products_dataset.csv": "products", 
        "olist_orders_dataset.csv": "orders",
        "olist_order_items_dataset.csv": "order_items",
        "olist_order_payments_dataset.csv": "order_payments"
    }
    
    # Importar cada arquivo
    for file_name, table_name in file_to_table.items():
        file_path = data_dir / file_name
        if file_path.exists():
            print(f"📥 Importando {file_name} para tabela {table_name}...")
            
            # Ler CSV
            df = pd.read_csv(file_path)
            
            # Inserir no banco
            df.to_sql(table_name, conn, if_exists='replace', index=False)
            print(f"✅ {len(df)} registros importados!")
        else:
            print(f"⚠️ Arquivo {file_name} não encontrado!")
    
    conn.commit()
    conn.close()
    print("🎉 Importação concluída!")

if __name__ == "__main__":
    import_ecommerce_data()