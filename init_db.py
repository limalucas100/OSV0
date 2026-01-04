import sqlite3

conn = sqlite3.connect('database.db')
conn.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    password TEXT
);
''')

conn.execute('''
CREATE TABLE IF NOT EXISTS ordem_servico (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente TEXT,
    endereco TEXT,
    descricao_problema TEXT,
    solucao_executada TEXT,
    tecnico TEXT,
    data_execucao TEXT,
    criado_em TEXT
);
''')

conn.execute('''
CREATE TABLE IF NOT EXISTS imagens (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    os_id INTEGER,
    tipo TEXT,
    arquivo_url TEXT,
    public_id TEXT
);
''')

conn.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("admin", "123"))
conn.commit()
conn.close()
print("Banco e usuário admin criados com sucesso!")
