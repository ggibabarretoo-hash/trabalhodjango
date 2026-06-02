import os
import random
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import database

app = Flask(__name__)
# Chave secreta para gerenciar sessões locais de forma segura
app.secret_key = 'chave_secreta_futreddit_2026_super_segura'

# Definição das comunidades globais para fácil acesso em todas as rotas e templates
COMMUNITIES = {
    'brasileirao': {
        'id': 'brasileirao',
        'name': 'Campeonato Brasileiro',
        'icon': '🏆',
        'desc': 'Debates, zoações e análises do Brasileirão Série A e B.',
        'color': 'from-green-500 to-yellow-500'
    },
    'mercadodabola': {
        'id': 'mercadodabola',
        'name': 'Mercado da Bola',
        'icon': '💸',
        'desc': 'Quem chega? Quem sai? Especulações, rumores e contratações oficiais.',
        'color': 'from-blue-500 to-indigo-600'
    },
    'selecao': {
        'id': 'selecao',
        'name': 'Seleção Brasileira',
        'icon': '🇧🇷',
        'desc': 'A caminhada rumo ao Hexa, convocações e debates táticos.',
        'color': 'from-yellow-400 to-green-600'
    },
    'champions': {
        'id': 'champions',
        'name': 'Futebol Europeu',
        'icon': '🇪🇺',
        'desc': 'Champions League, Premier League, La Liga e os craques no exterior.',
        'color': 'from-blue-600 to-cyan-500'
    },
    'var': {
        'id': 'var',
        'name': 'VAR & Resenha (Memes)',
        'icon': '📺',
        'desc': 'Polêmicas de arbitragem, cornetas de torcedor, piadas e resenhas gerais.',
        'color': 'from-red-500 to-yellow-500'
    }
}

def generate_fun_username():
    """Gera um nome de futebol divertido, único e aleatório para o visitante."""
    prefixes = [
        'Craque', 'Professor', 'Boleiro', 'Camisa10', 'PernaDePau', 'Artilheiro', 
        'Mito', 'Ney', 'Deyvinho', 'Luva', 'Zagueiro', 'Goleiro', 'Galdino', 
        'Ribamar', 'Gandula', 'Torcedor', 'Dinizista', 'Casimiro'
    ]
    suffixes = [
        'DaMassa', 'DoVAR', 'DaPelada', 'DoCruzamento', 'DeChuteira', 'SemGrife', 
        'DeLuva', 'DoGolaço', 'Fiel', 'Maluco', 'Cansado', 'DoBanhoMaria', 'DoDrible',
        'DaArquibancada', 'Estrela', 'DeOuro', 'Guerreiro', 'Iluminado'
    ]
    # Nome + número aleatório
    return f"{random.choice(prefixes)}{random.choice(suffixes)}{random.randint(10, 99)}"

@app.before_request
def ensure_user_session():
    """Garante que todo visitante tenha um usuário registrado e salvo na sessão."""
    # Evitar loops ou problemas em arquivos estáticos
    if request.path.startswith('/static/'):
        return

    if 'user_id' not in session:
        # Tentar gerar um nome único
        attempts = 0
        user = None
        while attempts < 10:
            username = generate_fun_username()
            user = database.get_or_create_user(username)
            if user:
                break
            attempts += 1
            
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['avatar_color'] = user['avatar_color']

@app.context_processor
def inject_global_data():
    """Injeta comunidades e dados do usuário logado em todos os templates automaticamente."""
    return {
        'COMMUNITIES': COMMUNITIES,
        'current_user': {
            'id': session.get('user_id'),
            'username': session.get('username'),
            'avatar_color': session.get('avatar_color')
        }
    }

from datetime import datetime

@app.template_filter('time_ago')
def time_ago_filter(value):
    """Converte um timestamp de string do SQLite em tempo relativo amigável."""
    if not value:
        return ""
    try:
        if isinstance(value, str):
            # SQLite gera string no formato YYYY-MM-DD HH:MM:SS
            dt = datetime.strptime(value, '%Y-%m-%d %H:%M:%S')
        else:
            dt = value
            
        now = datetime.utcnow()
        diff = now - dt
        
        seconds = diff.total_seconds()
        if seconds < 0: # Caso haja uma pequena diferença de relógio local/banco
            return "agora mesmo"
        if seconds < 60:
            return "agora mesmo"
        
        minutes = seconds // 60
        if minutes < 60:
            return f"há {int(minutes)}m"
            
        hours = minutes // 60
        if hours < 24:
            return f"há {int(hours)}h"
            
        days = hours // 24
        if days < 30:
            return f"há {int(days)}d"
            
        months = days // 30
        if months < 12:
            return f"há {int(months)} meses"
            
        years = months // 12
        return f"há {int(years)} anos"
    except Exception as e:
        return str(value)

# --- ROTAS DA APLICAÇÃO ---

@app.route('/')
def index():
    """Feed principal de posts."""
    sort_by = request.args.get('sort', 'hot')
    community_id = request.args.get('community')
    search_query = request.args.get('q')
    
    current_user_id = session.get('user_id')
    
    # Validação de comunidade
    active_community = COMMUNITIES.get(community_id) if community_id in COMMUNITIES else None
    
    # Buscar posts com base nos filtros
    posts = database.get_posts(
        sort_by=sort_by, 
        community=community_id if active_community else None, 
        search_query=search_query,
        current_user_id=current_user_id
    )
    
    return render_template(
        'index.html',
        posts=posts,
        sort_by=sort_by,
        active_community=active_community,
        search_query=search_query
    )

@app.route('/change_username', methods=['POST'])
def change_username():
    """Altera o nome de usuário do usuário atual."""
    new_username = request.form.get('username', '').strip()
    
    if not new_username:
        return jsonify({'success': False, 'message': 'O nome não pode ser vazio!'}), 400
        
    if len(new_username) < 3 or len(new_username) > 25:
        return jsonify({'success': False, 'message': 'O nome deve ter entre 3 e 25 caracteres!'}), 400
        
    current_user_id = session.get('user_id')
    if not current_user_id:
        return jsonify({'success': False, 'message': 'Sessão inválida!'}), 403
        
    try:
        # Atualizar no banco
        conn = database.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET username = ? WHERE id = ?", (new_username, current_user_id))
        conn.commit()
        
        # Atualizar na sessão
        session['username'] = new_username
        
        return jsonify({'success': True, 'username': new_username})
    except database.sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': 'Este nome de usuário já está em uso por outro craque!'}), 400

@app.route('/create', methods=['GET', 'POST'])
def create():
    """Página de criação de posts."""
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        community = request.form.get('community', '').strip()
        author_id = session.get('user_id')
        
        if not title or not content or not community:
            return render_template('create.html', error='Preencha todos os campos obrigatórios!', title=title, content=content, community_id=community)
            
        if community not in COMMUNITIES:
            return render_template('create.html', error='Comunidade selecionada é inválida!', title=title, content=content, community_id=community)
            
        post_id = database.create_post(title, content, community, author_id)
        return redirect(url_for('post_detail', post_id=post_id))
        
    community_id = request.args.get('community', 'brasileirao')
    return render_template('create.html', community_id=community_id)

@app.route('/post/<int:post_id>')
def post_detail(post_id):
    """Visualização de um post específico e seus comentários."""
    current_user_id = session.get('user_id')
    post = database.get_post(post_id, current_user_id=current_user_id)
    
    if not post:
        return render_template('base.html', error="Apito final! Este post não foi encontrado ou foi deletado."), 404
        
    comments = database.get_comments(post_id, current_user_id=current_user_id)
    
    # Pegar comunidade do post para exibição
    post_community = COMMUNITIES.get(post['community'])
    
    return render_template(
        'post.html',
        post=post,
        comments=comments,
        post_community=post_community
    )

@app.route('/post/<int:post_id>/comment', methods=['POST'])
def add_comment(post_id):
    """Adiciona um comentário (ou resposta) a um post."""
    content = request.form.get('content', '').strip()
    parent_id = request.form.get('parent_id') # None ou ID do comentário pai
    author_id = session.get('user_id')
    
    if not content:
        return redirect(url_for('post_detail', post_id=post_id))
        
    if parent_id == '':
        parent_id = None
    else:
        try:
            parent_id = int(parent_id)
        except (ValueError, TypeError):
            parent_id = None
            
    database.create_comment(post_id, parent_id, author_id, content)
    return redirect(url_for('post_detail', post_id=post_id))

# --- ENDPOINTS DE API (VOTOS E AJAX) ---

@app.route('/api/vote_post/<int:post_id>', methods=['POST'])
def vote_post_api(post_id):
    """Endpoint da API para dar upvote ou downvote em um post."""
    data = request.get_json() or {}
    vote_type = data.get('vote_type')
    
    if vote_type not in ['up', 'down']:
        return jsonify({'success': False, 'message': 'Tipo de voto inválido!'}), 400
        
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'Usuário não autenticado!'}), 401
        
    score, current_vote = database.vote_post(user_id, post_id, vote_type)
    return jsonify({
        'success': True,
        'score': score,
        'user_vote': current_vote
    })

@app.route('/api/vote_comment/<int:comment_id>', methods=['POST'])
def vote_comment_api(comment_id):
    """Endpoint da API para dar upvote ou downvote em um comentário."""
    data = request.get_json() or {}
    vote_type = data.get('vote_type')
    
    if vote_type not in ['up', 'down']:
        return jsonify({'success': False, 'message': 'Tipo de voto inválido!'}), 400
        
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'Usuário não autenticado!'}), 401
        
    score, current_vote = database.vote_comment(user_id, comment_id, vote_type)
    return jsonify({
        'success': True,
        'score': score,
        'user_vote': current_vote
    })

# --- INICIALIZADOR DO APP ---

if __name__ == '__main__':
    # Inicializar o banco de dados e aplicar o esquema + seeds
    print("Inicializando o banco de dados FutReddit...")
    database.init_db()
    print("Banco de dados pronto! Iniciando servidor de desenvolvimento...")
    
    # Rodar o Flask na porta 5000 por padrão
    app.run(debug=True, host='127.0.0.1', port=5000)
