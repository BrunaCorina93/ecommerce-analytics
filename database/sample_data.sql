-- Inserir clientes de exemplo
INSERT INTO customers VALUES 
('cust_001', 'unique_001', 101, 'São Paulo', 'SP'),
('cust_002', 'unique_002', 102, 'Rio de Janeiro', 'RJ'),
('cust_003', 'unique_003', 103, 'Belo Horizonte', 'MG');

-- Inserir produtos de exemplo  
INSERT INTO products VALUES
('prod_001', 'Eletrônicos', 50, 200, 3, 500, 20, 10, 15),
('prod_002', 'Livros', 30, 150, 1, 300, 15, 2, 10),
('prod_003', 'Roupas', 40, 180, 2, 400, 18, 5, 12);

-- Inserir pedidos de exemplo
INSERT INTO orders VALUES
('order_001', 'cust_001', 'entregue', '2024-01-15 10:00:00', '2024-01-15 10:30:00', '2024-01-18 14:00:00', '2024-01-20 09:00:00', '2024-01-22 00:00:00'),
('order_002', 'cust_002', 'processando', '2024-01-16 11:00:00', '2024-01-16 11:15:00', NULL, NULL, '2024-01-25 00:00:00');