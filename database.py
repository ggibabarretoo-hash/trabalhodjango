import sqlite3
import os
import random
from datetime import datetime

DATABASE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'futreddit.db')

# Lista de cores hexadecimais vibrantes estilo futebol/premium para os avatares dos usuários
AVATAR_COLORS = [
    '#10b981', # Verde Gramado
    '#0ea5e9', # Azul Seleção
    '#f59e0b', # Amarelo Ouro
    '#ef4444', # Vermelho Cartão
    '#8b5cf6', # Roxo Mágico
    '#ec4899', # Rosa Chique
    '#f43f5e', # Vermelho Rosado
    '#14b8a6', # Turquesa
    '#84cc16', # Verde Limão
    '#a855f7', # Violeta
]

def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    schema_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'schema.sql')
    
    with get_db_connection() as conn:
        with open(schema_path, 'r', encoding='utf-8') as f:
            conn.executescript(f.read())
        
        # Verificar se o banco já tem usuários para não duplicar o seed
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            seed_data(conn)
        conn.commit()

def seed_data(conn):
    cursor = conn.cursor()
    
    # 1. Inserir Usuários Mock
    mock_users = [
        ('CraqueNeto', '#ef4444'),     # Neto bravo (vermelho cartão)
        ('NeymarDaMassa', '#f59e0b'),  # Ney (amarelo)
        ('DinizistaRoxo', '#8b5cf6'),  # Dinizismo (roxo)
        ('CasimiroDaGalera', '#0ea5e9'),# Caze (azul)
        ('ZicoRei', '#10b981'),        # Zico (verde flamengo/seleção)
        ('LuvaDePedreiro', '#84cc16'), # Receba!
        ('GoleiroMuralha', '#14b8a6'), # Muralha
    ]
    
    user_ids = {}
    for username, color in mock_users:
        cursor.execute(
            "INSERT INTO users (username, avatar_color) VALUES (?, ?)",
            (username, color)
        )
        user_ids[username] = cursor.lastrowid
        
    # 2. Inserir Posts Mock
    posts = [
        {
            'title': '🚨 URGENTE: Neymar aceita reduzir salário em 80% e está de volta ao Santos!',
            'content': 'Segundo informações quentíssimas de bastidores, o craque aceitou assinar um contrato de produtividade com o Peixe para disputar o Brasileirão e a Libertadores do ano que vem. Ele quer se preparar para a Copa no clube onde tudo começou.\n\nE aí, boleiros, o que acham? É o retorno triunfal do Menino da Vila ou vai ser só festa e DM?',
            'community': 'mercadodabola',
            'author': 'NeymarDaMassa',
            'upvotes': 42,
            'downvotes': 2
        },
        {
            'title': 'O Botafogo é o time mais organizado do Brasil atualmente ou o Palmeiras ainda assusta?',
            'content': 'Sinceramente, o futebol que o Botafogo está apresentando é um absurdo de bonito. Transição ultra rápida, defesa sólida e meio campo dinâmico. O Palmeiras do Abel sempre corre por fora e cresce na hora H, mas esse ano sinto que a Estrela Solitária brilha mais forte.\n\nQual é a opinião sincera de vocês sem clubismo?',
            'community': 'brasileirao',
            'author': 'CasimiroDaGalera',
            'upvotes': 31,
            'downvotes': 4
        },
        {
            'title': 'Se você pudesse adicionar APENAS 1 regra nova no futebol mundial, qual seria?',
            'content': 'Eu começo:\n\nSe o jogador simular falta de forma escandalosa e o VAR detectar na revisão, ele leva cartão amarelo automático e fica suspenso por 5 minutos no banco de reservas (estilo punição do hóquei no gelo). Quero ver jogador ficar rolando no chão por nada!\n\nDeixem suas ideias mais malucas aí embaixo.',
            'community': 'var',
            'author': 'CraqueNeto',
            'upvotes': 58,
            'downvotes': 1
        },
        {
            'title': 'Qual deve ser a dupla de ataque titular da Seleção Brasileira para as Eliminatórias?',
            'content': 'Vini Jr. e Estêvão abertos com Rodrygo flutuando pelo meio? Ou deveríamos testar o Igor Jesus fixo na área? A Seleção tem muitas peças individuais brilhantes, mas o coletivo ainda patina. Quem vocês escalariam na frente para amassar os adversários?',
            'community': 'selecao',
            'author': 'ZicoRei',
            'upvotes': 25,
            'downvotes': 3
        },
        {
            'title': 'Real Madrid é favorito absoluto na Champions League com Mbappé ou o City segura?',
            'content': 'O elenco do Real Madrid com Mbappé, Vini Jr, Bellingham, Valverde e Rodrygo chega a ser uma apelação absurda. Porém, o Manchester City de Pep Guardiola e Erling Haaland continua jogando um futebol de xadrez impecável.\n\nVocês acham que a taça fica em Madrid, Manchester ou teremos uma grande surpresa (tipo Arsenal, Bayern ou PSG)?',
            'community': 'champions',
            'author': 'DinizistaRoxo',
            'upvotes': 19,
            'downvotes': 5
        }
    ]
    
    post_ids = []
    for p in posts:
        author_id = user_ids[p['author']]
        cursor.execute(
            "INSERT INTO posts (title, content, community, author_id, upvotes, downvotes) VALUES (?, ?, ?, ?, ?, ?)",
            (p['title'], p['content'], p['community'], author_id, p['upvotes'], p['downvotes'])
        )
        pid = cursor.lastrowid
        post_ids.append(pid)
        
        # Criar votos correspondentes para fazer sentido nos totais
        # Voto do próprio autor (sempre upvote)
        cursor.execute(
            "INSERT INTO votes (user_id, post_id, vote_type) VALUES (?, ?, 'up')",
            (author_id, pid)
        )
        
    # 3. Inserir Comentários Mock
    comments = [
        # Comentários para o post do Neymar (post_ids[0])
        {
            'post_idx': 0,
            'parent_idx': None,
            'author': 'CraqueNeto',
            'content': 'SE O NEYMAR VOLTAR PRO SANTOS EU APRESENTO O PROGRAMA VESTIDO DE SEREIA! É brincadeira, garotinho! Ele joga muito, mas tem que querer jogar bola e parar de ficar no TikTok!',
            'upvotes': 22,
            'downvotes': 1
        },
        {
            'post_idx': 0,
            'parent_idx': 0, # Filho do primeiro comentário (Neto)
            'author': 'NeymarDaMassa',
            'content': 'Calma, Netão! A sereia vai ficar linda em você kkkkkkk. Receba o retorno do rei!',
            'upvotes': 15,
            'downvotes': 2
        },
        {
            'post_idx': 0,
            'parent_idx': None,
            'author': 'LuvaDePedreiro',
            'content': 'RECEBA! O melhor do mundo de volta ao Brasil! Graças a Deus, pai! O Santos vai ser campeão de tudo de novo!',
            'upvotes': 18,
            'downvotes': 3
        },
        
        # Comentários para o post do Botafogo (post_ids[1])
        {
            'post_idx': 1,
            'parent_idx': None,
            'author': 'DinizistaRoxo',
            'content': 'O Botafogo joga bem porque tem posse vertical. É lindo. Mas o Palmeiras do Abel tem um pacto tático. Eles podem jogar mal o jogo todo, mas fazem dois gols de escanteio e ganham de 2 a 1 aos 48 do segundo tempo.',
            'upvotes': 14,
            'downvotes': 0
        },
        {
            'post_idx': 1,
            'parent_idx': 3, # Filho do comentário do Dinizista
            'author': 'GoleiroMuralha',
            'content': 'Pior que é verdade. A bola parada do Palmeiras é um pesadelo para qualquer goleiro. É escanteio no primeiro pau e gol de cabeça de zagueiro.',
            'upvotes': 8,
            'downvotes': 1
        },
        
        # Comentários para o post de regras do Neto (post_ids[2])
        {
            'post_idx': 2,
            'parent_idx': None,
            'author': 'CasimiroDaGalera',
            'content': 'Minha regra: Acabar com a cobrança de lateral com as mãos. Tinha que ser com o pé! Ia agilizar o jogo e gerar muito mais chances de gol na área.',
            'upvotes': 35,
            'downvotes': 2
        },
        {
            'post_idx': 2,
            'parent_idx': None,
            'author': 'ZicoRei',
            'content': 'O relógio de jogo deveria parar toda vez que a bola saísse ou o jogo fosse interrompido. 30 minutos de tempo de bola rolando real em cada tempo. Acabaria com a cera na hora!',
            'upvotes': 29,
            'downvotes': 1
        }
    ]
    
    comment_ids = {}
    for i, c in enumerate(comments):
        pid = post_ids[c['post_idx']]
        author_id = user_ids[c['author']]
        parent_id = comment_ids[c['parent_idx']] if c['parent_idx'] is not None else None
        
        cursor.execute(
            "INSERT INTO comments (post_id, parent_id, author_id, content, upvotes, downvotes) VALUES (?, ?, ?, ?, ?, ?)",
            (pid, parent_id, author_id, c['content'], c['upvotes'], c['downvotes'])
        )
        cid = cursor.lastrowid
        comment_ids[i] = cid
        
        # Voto do autor no próprio comentário
        cursor.execute(
            "INSERT INTO votes (user_id, comment_id, vote_type) VALUES (?, ?, 'up')",
            (author_id, cid)
        )

# --- FUNÇÕES DE MANIPULAÇÃO DO BANCO DE DADOS ---

def get_or_create_user(username):
    username = username.strip()
    if not username:
        return None
        
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        
        if user:
            return dict(user)
            
        # Criar novo usuário com uma cor aleatória
        color = random.choice(AVATAR_COLORS)
        try:
            cursor.execute(
                "INSERT INTO users (username, avatar_color) VALUES (?, ?)",
                (username, color)
            )
            conn.commit()
            cursor.execute("SELECT * FROM users WHERE id = ?", (cursor.lastrowid,))
            return dict(cursor.fetchone())
        except sqlite3.IntegrityError:
            # Caso ocorra corrida de concorrência, pega o existente
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            return dict(cursor.fetchone())

def create_post(title, content, community, author_id):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO posts (title, content, community, author_id, upvotes) VALUES (?, ?, ?, ?, 1)",
            (title, content, community, author_id)
        )
        post_id = cursor.lastrowid
        
        # Auto-upvote do autor
        cursor.execute(
            "INSERT INTO votes (user_id, post_id, vote_type) VALUES (?, ?, 'up')",
            (author_id, post_id)
        )
        conn.commit()
        return post_id

def get_posts(sort_by='hot', community=None, search_query=None, current_user_id=None):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Construção básica da query com joins
        # Se current_user_id for fornecido, também descobrimos se o usuário votou nesse post
        query_select = """
            SELECT p.*, u.username as author_name, u.avatar_color as author_color,
                   (p.upvotes - p.downvotes) as score
        """
        
        if current_user_id:
            query_select += ", v.vote_type as user_vote "
        else:
            query_select += ", NULL as user_vote "
            
        query_from = " FROM posts p JOIN users u ON p.author_id = u.id "
        
        if current_user_id:
            query_from += f" LEFT JOIN votes v ON p.id = v.post_id AND v.user_id = {int(current_user_id)} "
            
        where_clauses = []
        params = []
        
        if community:
            where_clauses.append("p.community = ?")
            params.append(community)
            
        if search_query:
            where_clauses.append("(p.title LIKE ? OR p.content LIKE ?)")
            search_param = f"%{search_query}%"
            params.append(search_param)
            params.append(search_param)
            
        where_sql = ""
        if where_clauses:
            where_sql = " WHERE " + " AND ".join(where_clauses)
            
        # Lógica de Ordenação
        if sort_by == 'new':
            order_sql = " ORDER BY p.created_at DESC "
        elif sort_by == 'top':
            order_sql = " ORDER BY score DESC, p.created_at DESC "
        else: # 'hot'
            # Simples aproximação de Hot: Score maior com bônus de data de criação
            order_sql = " ORDER BY score DESC, p.created_at DESC "
            
        full_query = query_select + query_from + where_sql + order_sql
        cursor.execute(full_query, params)
        return [dict(row) for row in cursor.fetchall()]

def get_post(post_id, current_user_id=None):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        query = """
            SELECT p.*, u.username as author_name, u.avatar_color as author_color,
                   (p.upvotes - p.downvotes) as score
        """
        if current_user_id:
            query += ", v.vote_type as user_vote "
            query_from = f" FROM posts p JOIN users u ON p.author_id = u.id LEFT JOIN votes v ON p.id = v.post_id AND v.user_id = {int(current_user_id)} "
        else:
            query += ", NULL as user_vote "
            query_from = " FROM posts p JOIN users u ON p.author_id = u.id "
            
        query += query_from + " WHERE p.id = ?"
        cursor.execute(query, (post_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

def create_comment(post_id, parent_id, author_id, content):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO comments (post_id, parent_id, author_id, content, upvotes) VALUES (?, ?, ?, ?, 1)",
            (post_id, parent_id, author_id, content)
        )
        comment_id = cursor.lastrowid
        
        # Auto-upvote do autor
        cursor.execute(
            "INSERT INTO votes (user_id, comment_id, vote_type) VALUES (?, ?, 'up')",
            (author_id, comment_id)
        )
        conn.commit()
        return comment_id

def get_comments(post_id, current_user_id=None):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        query = """
            SELECT c.*, u.username as author_name, u.avatar_color as author_color,
                   (c.upvotes - c.downvotes) as score
        """
        if current_user_id:
            query += ", v.vote_type as user_vote "
            query_from = f" FROM comments c JOIN users u ON c.author_id = u.id LEFT JOIN votes v ON c.id = v.comment_id AND v.user_id = {int(current_user_id)} "
        else:
            query += ", NULL as user_vote "
            query_from = " FROM comments c JOIN users u ON c.author_id = u.id "
            
        query += query_from + " WHERE c.post_id = ? ORDER BY c.created_at ASC"
        cursor.execute(query, (post_id,))
        comments = [dict(row) for row in cursor.fetchall()]
        
        # Estruturar os comentários em árvore (aninhados)
        # Retorna uma lista de comentários de nível raiz, cada um tendo uma propriedade 'replies'
        comment_dict = {c['id']: c for c in comments}
        for c in comments:
            c['replies'] = []
            
        root_comments = []
        for c in comments:
            parent_id = c['parent_id']
            if parent_id and parent_id in comment_dict:
                comment_dict[parent_id]['replies'].append(c)
            else:
                root_comments.append(c)
                
        return root_comments

def vote_post(user_id, post_id, vote_type):
    """
    Registra ou altera o voto de um usuário em um post.
    vote_type pode ser 'up' ou 'down'. Se o usuário clicar no mesmo tipo de voto já registrado, cancela o voto (remove).
    Retorna o novo score e o tipo de voto atual (ou None).
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Verificar se já existe voto
        cursor.execute(
            "SELECT id, vote_type FROM votes WHERE user_id = ? AND post_id = ?",
            (user_id, post_id)
        )
        existing = cursor.fetchone()
        
        if existing:
            vote_id, existing_type = existing['id'], existing['vote_type']
            if existing_type == vote_type:
                # Cancelar voto
                cursor.execute("DELETE FROM votes WHERE id = ?", (vote_id,))
                current_vote = None
            else:
                # Alterar direção do voto
                cursor.execute(
                    "UPDATE votes SET vote_type = ? WHERE id = ?",
                    (vote_type, vote_id)
                )
                current_vote = vote_type
        else:
            # Criar novo voto
            cursor.execute(
                "INSERT INTO votes (user_id, post_id, vote_type) VALUES (?, ?, ?)",
                (user_id, post_id, vote_type)
            )
            current_vote = vote_type
            
        conn.commit()
        
        # Recalcular e atualizar cache de upvotes/downvotes na tabela de posts
        cursor.execute("SELECT COUNT(*) FROM votes WHERE post_id = ? AND vote_type = 'up'", (post_id,))
        ups = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM votes WHERE post_id = ? AND vote_type = 'down'", (post_id,))
        downs = cursor.fetchone()[0]
        
        cursor.execute(
            "UPDATE posts SET upvotes = ?, downvotes = ? WHERE id = ?",
            (ups, downs, post_id)
        )
        conn.commit()
        
        return (ups - downs), current_vote

def vote_comment(user_id, comment_id, vote_type):
    """
    Registra ou altera o voto de um usuário em um comentário.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Verificar se já existe voto
        cursor.execute(
            "SELECT id, vote_type FROM votes WHERE user_id = ? AND comment_id = ?",
            (user_id, comment_id)
        )
        existing = cursor.fetchone()
        
        if existing:
            vote_id, existing_type = existing['id'], existing['vote_type']
            if existing_type == vote_type:
                # Cancelar voto
                cursor.execute("DELETE FROM votes WHERE id = ?", (vote_id,))
                current_vote = None
            else:
                # Alterar direção do voto
                cursor.execute(
                    "UPDATE votes SET vote_type = ? WHERE id = ?",
                    (vote_type, vote_id)
                )
                current_vote = vote_type
        else:
            # Criar novo voto
            cursor.execute(
                "INSERT INTO votes (user_id, comment_id, vote_type) VALUES (?, ?, ?)",
                (user_id, comment_id, vote_type)
            )
            current_vote = vote_type
            
        conn.commit()
        
        # Recalcular e atualizar cache de upvotes/downvotes na tabela de comentários
        cursor.execute("SELECT COUNT(*) FROM votes WHERE comment_id = ? AND vote_type = 'up'", (comment_id,))
        ups = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM votes WHERE comment_id = ? AND vote_type = 'down'", (comment_id,))
        downs = cursor.fetchone()[0]
        
        cursor.execute(
            "UPDATE comments SET upvotes = ?, downvotes = ? WHERE id = ?",
            (ups, downs, comment_id)
        )
        conn.commit()
        
        return (ups - downs), current_vote
