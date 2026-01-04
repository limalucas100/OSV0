from flask import Flask, render_template, request, redirect, url_for, send_from_directory, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import os
from datetime import datetime
from werkzeug.utils import secure_filename
import cloudinary
import cloudinary.uploader
from cloudinary.utils import cloudinary_url

# ---------------- CONFIGURAÇÃO CLOUDINARY ----------------
cloudinary.config( 
  cloud_name = "dtvvlz67u", 
  api_key = "521315364146754", 
  api_secret = "JL2E4F5lRUCFn6OVW8oYV0LNtxo",
  secure = True
)

# ---------------- CONFIGURAÇÃO FLASK ----------------
app = Flask(__name__)
app.secret_key = "chave_segura"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///ordens_servico.db"
app.config["UPLOAD_FOLDER"] = "static/uploads"

db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.init_app(app)

# ---------------- MODELOS ----------------

class Usuario(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    usuario = db.Column(db.String(50), unique=True, nullable=False)
    senha = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(20), default='leitor') # 'admin' ou 'leitor'

class OrdemServico(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cliente = db.Column(db.String(100))
    endereco = db.Column(db.String(200))
    descricao = db.Column(db.String(500), nullable=False, default="")
    solucao = db.Column(db.Text)
    tecnico = db.Column(db.String(100))
    data_exec = db.Column(db.String(20))
    before_photos = db.Column(db.Text)
    after_photos = db.Column(db.Text)
    checklist = db.Column(db.Text)
    criado_em = db.Column(db.DateTime, default=datetime.now)

# ---------------- LOGIN ----------------
@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

@app.route('/login', methods=['GET', 'POST'])
def login():
    erro = None
    if request.method == 'POST':
        usuario = request.form.get('usuario')
        senha = request.form.get('senha')

        if not usuario or not senha:
            erro = "Por favor, preencha todos os campos."
        else:
            user = Usuario.query.filter_by(usuario=usuario, senha=senha).first()
            if user:
                login_user(user)
                return redirect(url_for('index'))
            else:
                erro = 'Usuário ou senha incorretos'
    return render_template('login.html', erro=erro)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

# ---------------- ROTAS PRINCIPAIS ----------------
@app.route("/")
@login_required
def index():
    ordens = OrdemServico.query.order_by(OrdemServico.criado_em.desc()).all()
    return render_template("index.html", ordens=ordens)

@app.route("/nova_os", methods=["GET", "POST"])
@login_required
def nova_os():
    if request.method == "POST":
        cliente = request.form.get("cliente")
        endereco = request.form.get("endereco")
        descricao = request.form.get("descricao")
        solucao = request.form.get("solucao")
        tecnico = request.form.get("tecnico")
        data_exec = request.form.get("data_exec")

        # --- NOVA LÓGICA PARA JUNTAR O CHECKLIST ---
        # Coletando dados do Checklist do formulário
        resp_tecnico = request.form.get("responsavel_tecnico", "")
        tel = request.form.get("telefone", "")
        ambientes = request.form.getlist("ambiente") # getlist pois é checkbox
        qtd_cameras = request.form.get("qtd_cameras", "")
        leitores = request.form.getlist("leitor")

        # Montando o texto formatado para salvar na coluna 'checklist'
        texto_checklist = f"""
        DADOS DO LOCAL:
        - Responsável: {resp_tecnico}
        - Telefone: {tel}
        - Ambientes: {', '.join(ambientes)}
        
        SISTEMA CFTV:
        - Qtd Câmeras: {qtd_cameras}
        
        CONTROLE DE ACESSO:
        - Leitores: {', '.join(leitores)}
        """.strip()
        # ------------------------------------------

        # Upload de fotos (Cloudinary)
        before_files = request.files.getlist("before_photos")
        after_files = request.files.getlist("after_photos")
        before_urls = []
        after_urls = []

        for file in before_files:
            if file and file.filename:
                res = cloudinary.uploader.upload(file)
                before_urls.append(res['secure_url'])

        for file in after_files:
            if file and file.filename:
                res = cloudinary.uploader.upload(file)
                after_urls.append(res['secure_url'])

        nova = OrdemServico(
            cliente=cliente,
            endereco=endereco,
            descricao=descricao,
            solucao=solucao,
            tecnico=tecnico,
            data_exec=data_exec,
            before_photos=",".join(before_urls),
            after_photos=",".join(after_urls),
            checklist=texto_checklist # Salvando o texto montado aqui
        )
        db.session.add(nova)
        db.session.commit()
        flash("Ordem de serviço criada com sucesso!", "success")
        return redirect(url_for("index"))

    return render_template("new_os.html")

@app.route("/ver_os/<int:id>")
@login_required
def ver_os(id):
    os_item = OrdemServico.query.get_or_404(id)
    # Divide as strings de URLs em listas para o HTML percorrer
    before_list = os_item.before_photos.split(",") if os_item.before_photos else []
    after_list = os_item.after_photos.split(",") if os_item.after_photos else []
    return render_template("view_os.html", os=os_item, before_list=before_list, after_list=after_list)

# ---------------- INIT DB ----------------
@app.before_request
def criar_db():
    db.create_all()
    if not Usuario.query.filter_by(usuario="admin").first():
        admin = Usuario(usuario="admin", senha="123", role="admin")
        db.session.add(admin)
        
        visitante = Usuario(usuario="visitante", senha="123", role="leitor")
        db.session.add(visitante)
        
        db.session.commit()

# ---------------- MAIN ----------------
if __name__ == "__main__":
        # Garante que a pasta de uploads exista (caso queira usar local algum dia)
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
        app.run(debug=True, use_reloader=False)

        if __name__ == "__main__":
        # Garante que a pasta de uploads exista
          os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    
        # Pega a porta da variável de ambiente (Render) ou usa 5000 (Local)
        port = int(os.environ.get("PORT", 5000))
    
        # host='0.0.0.0' é necessário para que o servidor externo consiga acessar o app
        app.run(host='0.0.0.0', port=port)