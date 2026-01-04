# Sistema de Ordem de Serviço (Flask) - Versão pronta para deploy

**Resumo**
- Flask + SQLite
- Login (Flask-Login)
- Upload de fotos para **Cloudinary**
- Pronto para deploy em Render / Railway / PythonAnywhere (veja instruções)

**Variáveis de ambiente necessárias**
- SECRET_KEY: chave secreta do Flask
- DATABASE_URL: (opcional) caminho do sqlite, default `os.db`
- CLOUDINARY_CLOUD_NAME
- CLOUDINARY_API_KEY
- CLOUDINARY_API_SECRET

**Como rodar localmente**
1. Criar e ativar venv:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```
2. Instalar dependências:
   ```bash
   pip install -r requirements.txt
   ```
3. Exportar variáveis (Linux/macOS):
   ```bash
   export SECRET_KEY='troque-esta-chave'
   export CLOUDINARY_CLOUD_NAME='sua-cloud'
   export CLOUDINARY_API_KEY='sua-key'
   export CLOUDINARY_API_SECRET='seu-secret'
   ```
   No Windows (PowerShell):
   ```powershell
   $env:SECRET_KEY='troque-esta-chave'
   ```
4. Inicializar banco (vai criar usuário admin com senha `admin123`):
   ```bash
   python init_db.py
   ```
5. Rodar:
   ```bash
   gunicorn app:app
   ```
   ou para desenvolvimento:
   ```bash
   python app.py
   ```

**Deploy no Render**
- Faça push do repositório no GitHub
- Em Render, crie um Web Service apontando para o repositório
- Build command:
  ```
  pip install -r requirements.txt && python init_db.py
  ```
- Start command:
  ```
  gunicorn app:app
  ```
- Configure as variáveis de ambiente no painel do Render (SECRET_KEY e Cloudinary).

**Observações**
- As imagens são enviadas para Cloudinary; quando uma OS ou imagem for removida, o arquivo também será removido do Cloudinary (se possível).
- Você pode trocar os dados iniciais do usuário no script `init_db.py`.
