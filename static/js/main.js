/* ----------------------------------------------------
   FUTREDDIT - LÓGICA DE INTERAÇÕES E AJAX (VANILLA JS)
   ---------------------------------------------------- */

document.addEventListener('DOMContentLoaded', () => {
    initUsernameEditor();
});

/**
 * 1. GERENCIAMENTO DA MUDANÇA DE APELIDO (USERNAME)
 */
function initUsernameEditor() {
    const btnEdit = document.getElementById('btn-edit-username');
    const btnCancel = document.getElementById('btn-cancel-username');
    const formEdit = document.getElementById('form-change-username');
    const displayUsername = document.getElementById('display-username');
    const inputNew = document.getElementById('input-new-username');
    const errorMsg = document.getElementById('username-error-msg');

    if (!btnEdit || !formEdit) return;

    // Mostrar formulário de edição
    btnEdit.addEventListener('click', () => {
        formEdit.classList.remove('hidden');
        inputNew.focus();
        inputNew.select();
        errorMsg.textContent = '';
    });

    // Cancelar edição
    btnCancel.addEventListener('click', () => {
        formEdit.classList.add('hidden');
        errorMsg.textContent = '';
    });

    // Enviar alteração via AJAX (POST)
    formEdit.addEventListener('submit', (e) => {
        e.preventDefault();
        const newName = inputNew.value.trim();
        errorMsg.textContent = '';

        if (!newName) {
            errorMsg.textContent = 'O apelido não pode ser vazio!';
            return;
        }

        const formData = new FormData();
        formData.append('username', newName);

        fetch('/change_username', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Atualizar apelido na interface
                displayUsername.textContent = data.username;
                inputNew.value = data.username;
                formEdit.classList.add('hidden');
                
                // Opcional: Recarregar a página para atualizar o nome nos comentários visíveis
                setTimeout(() => {
                    window.location.reload();
                }, 400);
            } else {
                errorMsg.textContent = data.message || 'Erro ao alterar o apelido!';
            }
        })
        .catch(err => {
            console.error('Erro na requisição:', err);
            errorMsg.textContent = 'Erro de conexão com a arquibancada!';
        });
    });
}

/**
 * 2. VOTAÇÃO DE POSTS (UPVOTE / DOWNVOTE) VIA AJAX
 */
function votePost(postId, voteType) {
    // Buscar referências aos botões no card específico
    const postCard = document.querySelector(`.post-card[data-post-id="${postId}"]`);
    if (!postCard) return;

    const btnUp = postCard.querySelector('.vote-up');
    const btnDown = postCard.querySelector('.vote-down');
    const scoreDisplay = postCard.querySelector('.vote-score');

    // Desabilitar cliques temporariamente para evitar spam
    btnUp.style.pointerEvents = 'none';
    btnDown.style.pointerEvents = 'none';

    fetch(`/api/vote_post/${postId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ vote_type: voteType })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Atualizar o número do score
            scoreDisplay.textContent = data.score;

            // Resetar estados das classes
            btnUp.classList.remove('active');
            btnDown.classList.remove('active');
            scoreDisplay.classList.remove('score-up', 'score-down');

            // Aplicar novos estados
            if (data.user_vote === 'up') {
                btnUp.classList.add('active');
                scoreDisplay.classList.add('score-up');
            } else if (data.user_vote === 'down') {
                btnDown.classList.add('active');
                scoreDisplay.classList.add('score-down');
            }
        } else {
            alert(data.message || 'Erro ao registrar voto!');
        }
    })
    .catch(err => {
        console.error('Erro ao votar:', err);
    })
    .finally(() => {
        // Reabilitar botões
        btnUp.style.pointerEvents = 'auto';
        btnDown.style.pointerEvents = 'auto';
    });
}

/**
 * 3. VOTAÇÃO DE COMENTÁRIOS VIA AJAX
 */
function voteComment(commentId, voteType) {
    const container = document.getElementById(`comment-container-${commentId}`);
    if (!container) return;

    const btnUp = container.querySelector('.cv-up');
    const btnDown = container.querySelector('.cv-down');
    const scoreDisplay = document.getElementById(`comment-score-${commentId}`);

    btnUp.style.pointerEvents = 'none';
    btnDown.style.pointerEvents = 'none';

    fetch(`/api/vote_comment/${commentId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ vote_type: voteType })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Atualizar score na tela
            scoreDisplay.textContent = `${data.score} pontos`;

            btnUp.classList.remove('active');
            btnDown.classList.remove('active');
            scoreDisplay.classList.remove('score-up', 'score-down');

            if (data.user_vote === 'up') {
                btnUp.classList.add('active');
                scoreDisplay.classList.add('score-up');
            } else if (data.user_vote === 'down') {
                btnDown.classList.add('active');
                scoreDisplay.classList.add('score-down');
            }
        } else {
            alert(data.message || 'Erro ao votar no comentário!');
        }
    })
    .catch(err => {
        console.error('Erro ao votar no comentário:', err);
    })
    .finally(() => {
        btnUp.style.pointerEvents = 'auto';
        btnDown.style.pointerEvents = 'auto';
    });
}

/**
 * 4. EXIBIÇÃO / OCULTAÇÃO DE FORMULÁRIO DE RESPOSTA (REPLY)
 */
function showReplyForm(commentId) {
    const form = document.getElementById(`reply-form-${commentId}`);
    if (form) {
        // Fechar qualquer outro formulário de resposta aberto para manter limpo
        document.querySelectorAll('.reply-comment-form').forEach(f => {
            if (f.id !== `reply-form-${commentId}`) {
                f.classList.add('hidden');
            }
        });
        
        form.classList.remove('hidden');
        const textarea = form.querySelector('textarea');
        if (textarea) {
            textarea.focus();
        }
    }
}

function hideReplyForm(commentId) {
    const form = document.getElementById(`reply-form-${commentId}`);
    if (form) {
        form.classList.add('hidden');
    }
}

/**
 * 5. COLAPSAR / RECOLHER COMENTÁRIOS (ESTILO REDDIT)
 * Quando clica na linha guia à esquerda, recolhe o conteúdo do comentário e todas as respostas filhas.
 */
function toggleCommentCollapse(commentId) {
    const body = document.getElementById(`comment-body-${commentId}`);
    if (!body) return;

    // Verificar se já está colapsado
    const isCollapsed = body.classList.contains('hidden');

    if (isCollapsed) {
        body.classList.remove('hidden');
        // Restaurar opacidade do avatar e da linha
        const container = document.getElementById(`comment-container-${commentId}`);
        if (container) {
            const avatar = container.querySelector('.comment-avatar');
            const line = container.querySelector('.comment-guide-line');
            if (avatar) avatar.style.opacity = '1';
            if (line) line.style.opacity = '1';
        }
    } else {
        body.classList.add('hidden');
        // Esmaecer o avatar e a linha para indicar colapso
        const container = document.getElementById(`comment-container-${commentId}`);
        if (container) {
            const avatar = container.querySelector('.comment-avatar');
            const line = container.querySelector('.comment-guide-line');
            if (avatar) avatar.style.opacity = '0.3';
            if (line) line.style.opacity = '0.3';
        }
    }
}
