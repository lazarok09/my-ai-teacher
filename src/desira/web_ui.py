"""Self-contained offline HTML/CSS/JS UI served by localhost server."""

HTML_APP = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>desira — Revisão FSRS &amp; Quiz Refutacional</title>
<style>
  :root {
    --bg: #0f1117;
    --surface: #171a23;
    --surface-2: #1f2430;
    --border: #2c3344;
    --text: #e6ebf5;
    --muted: #9aa5b8;
    --accent: #6c8cff;
    --ok: #38c172;
    --warn: #f5b942;
    --bad: #f05a65;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
    background: var(--bg); color: var(--text); line-height: 1.5;
  }
  header {
    display: flex; align-items: center; justify-content: space-between;
    padding: 1rem 1.5rem; border-bottom: 1px solid var(--border);
    background: var(--surface);
  }
  header h1 { margin: 0; font-size: 1.15rem; letter-spacing: 0.02em; }
  nav { display: flex; gap: 0.5rem; }
  button {
    cursor: pointer; border: 1px solid var(--border); background: var(--surface-2);
    color: var(--text); padding: 0.5rem 0.9rem; border-radius: 8px; font-size: 0.9rem;
  }
  button:hover { border-color: var(--accent); }
  button.active { background: var(--accent); color: #0b0e14; border-color: var(--accent); font-weight: 600; }
  button.primary { background: var(--accent); color: #0b0e14; border-color: var(--accent); font-weight: 600; }
  main { max-width: 880px; margin: 1.5rem auto; padding: 0 1rem 3rem; }
  .panel { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 1.25rem; margin-bottom: 1rem; }
  .hidden { display: none !important; }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 0.75rem; }
  .stat { background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 0.9rem; }
  .stat .num { font-size: 1.6rem; font-weight: 700; }
  .stat .lbl { color: var(--muted); font-size: 0.82rem; }
  .badge {
    display: inline-block; padding: 0.15rem 0.55rem; border-radius: 999px;
    font-size: 0.75rem; font-weight: 600; background: var(--surface-2); border: 1px solid var(--border);
  }
  .badge.mastered { color: var(--ok); border-color: var(--ok); }
  .badge.warn { color: var(--warn); border-color: var(--warn); }
  .badge.bad { color: var(--bad); border-color: var(--bad); }
  .option-btn {
    display: block; width: 100%; text-align: left; padding: 0.85rem 1rem;
    margin-bottom: 0.5rem; background: var(--surface-2); border: 1px solid var(--border);
  }
  .option-btn.selected { border-color: var(--accent); background: #222a40; }
  .conf-row, .rating-row { display: flex; gap: 0.5rem; flex-wrap: wrap; margin-top: 0.85rem; }
  .conf-btn.selected { background: var(--accent); color: #0b0e14; font-weight: 600; }
  .feedback { margin-top: 1rem; padding: 1rem; border-radius: 10px; border: 1px solid var(--border); background: var(--surface-2); }
  .feedback.ok { border-color: var(--ok); }
  .feedback.bad { border-color: var(--bad); }
  .feedback.warn { border-color: var(--warn); }
  .muted { color: var(--muted); font-size: 0.88rem; }
  .toolbar { display: flex; gap: 0.75rem; align-items: center; flex-wrap: wrap; margin-bottom: 1rem; }
  select { background: var(--surface-2); color: var(--text); border: 1px solid var(--border); border-radius: 8px; padding: 0.45rem 0.7rem; }
  ul.clean { list-style: none; padding: 0; margin: 0.5rem 0 0; }
  ul.clean li { padding: 0.45rem 0; border-bottom: 1px solid var(--border); display: flex; justify-content: space-between; align-items: center; gap: 0.5rem; }
</style>
</head>
<body>
<header>
  <h1>desira</h1>
  <nav>
    <button id="tab-dash" class="active" onclick="showTab('dash')">Painel</button>
    <button id="tab-fsrs" onclick="showTab('fsrs')">Trilha A: FSRS</button>
    <button id="tab-quiz" onclick="showTab('quiz')">Trilha B: Quiz</button>
  </nav>
</header>

<main>
  <section id="view-dash">
    <div class="grid" id="dash-stats"></div>
    <div class="panel" id="dash-retests"></div>
    <div id="dash-topics"></div>
  </section>

  <section id="view-fsrs" class="hidden">
    <div class="panel">
      <div class="muted" id="fsrs-meta">Carregando fila FSRS (Trilha A)...</div>
      <h2 id="fsrs-front" style="margin-top:0.6rem;"></h2>
      <div id="fsrs-back-wrap" class="hidden feedback">
        <div class="muted">Resposta esperada:</div>
        <div id="fsrs-back" style="margin-top:0.35rem; white-space:pre-wrap;"></div>
      </div>
      <div style="margin-top:1rem;">
        <button id="fsrs-reveal" class="primary" onclick="revealCard()">Mostrar Resposta</button>
      </div>
      <div id="fsrs-ratings" class="rating-row hidden">
        <button onclick="rateCard(1)">1 · Errei (Again)</button>
        <button onclick="rateCard(2)">2 · Difícil (Hard)</button>
        <button class="primary" onclick="rateCard(3)">3 · Bom (Good)</button>
        <button onclick="rateCard(4)">4 · Fácil (Easy)</button>
      </div>
    </div>
  </section>

  <section id="view-quiz" class="hidden">
    <div class="toolbar">
      <select id="quiz-topic" onchange="loadQuiz()"><option value="">Todos os tópicos</option></select>
      <label class="muted"><input type="checkbox" id="quiz-interleaved" onchange="loadQuiz()" /> Modo Intercalado (só temas confundíveis já vistos)</label>
    </div>
    <div class="panel" id="quiz-box">
      <div class="muted" id="quiz-meta">Carregando questões...</div>
      <h3 id="quiz-question" style="white-space:pre-wrap;"></h3>
      <div id="quiz-options"></div>
      <div id="quiz-conf-wrap" class="hidden">
        <div class="muted" style="margin-top:0.75rem;">Qual sua confiança ANTES de ver o gabarito?</div>
        <div class="conf-row">
          <button class="conf-btn" data-conf="guess" onclick="pickConfidence('guess')">Chute</button>
          <button class="conf-btn" data-conf="unsure" onclick="pickConfidence('unsure')">Dúvida</button>
          <button class="conf-btn" data-conf="sure" onclick="pickConfidence('sure')">Certeza</button>
        </div>
        <div style="margin-top:0.85rem;">
          <button id="quiz-submit" class="primary" onclick="submitQuizAnswer()" disabled>Confirmar Resposta</button>
        </div>
      </div>
      <div id="quiz-feedback" class="feedback hidden"></div>
      <div id="quiz-next-wrap" class="hidden" style="margin-top:0.85rem;">
        <button class="primary" onclick="nextQuizItem()">Próxima Questão</button>
      </div>
    </div>
  </section>
</main>

<script>
let dueQueue = [];
let quizQueue = [];
let quizIdx = 0;
let selectedOpt = null;
let selectedConf = null;

function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text !== undefined && text !== null) node.textContent = String(text);
  if (cls) node.className = cls;
  return node;
}

function showTab(name) {
  for (const t of ['dash', 'fsrs', 'quiz']) {
    document.getElementById('view-' + t).classList.toggle('hidden', t !== name);
    document.getElementById('tab-' + t).classList.toggle('active', t === name);
  }
  if (name === 'dash') loadStatus();
  if (name === 'fsrs') loadDue();
  if (name === 'quiz') loadQuiz();
}

async function loadStatus() {
  const res = await fetch('/api/status');
  const data = await res.json();

  const stats = document.getElementById('dash-stats');
  stats.innerHTML = '';
  const totalConcepts = data.topics.reduce((a, t) => a + t.concepts.length, 0);
  const mastered = data.topics.reduce((a, t) => a + t.concepts.filter(c => c.stage === 'mastered').length, 0);
  for (const [num, lbl] of [
    [data.due_cards_count, 'Cards FSRS vencidos (Trilha A)'],
    [data.pending_retests.length, 'Alertas de revisão / re-teste'],
    [mastered + '/' + totalConcepts, 'Conceitos dominados'],
    [data.topics.length, 'Tópicos ativos']
  ]) {
    const box = el('div', null, 'stat');
    box.appendChild(el('div', num, 'num'));
    box.appendChild(el('div', lbl, 'lbl'));
    stats.appendChild(box);
  }

  const retBox = document.getElementById('dash-retests');
  retBox.innerHTML = '';
  retBox.appendChild(el('strong', 'Re-testes e Revisões Pendentes (Trilha B)'));
  if (!data.pending_retests.length) {
    retBox.appendChild(el('div', 'Nenhum alerta de erro de alta confiança pendente.', 'muted'));
  } else {
    const ul = el('ul', null, 'clean');
    for (const r of data.pending_retests) {
      const li = el('li');
      li.appendChild(el('span', r.topic_slug + ' / ' + r.title));
      li.appendChild(el('span', r.retest_due_at ? 'Re-teste 24h' : 'Revisar', 'badge bad'));
      ul.appendChild(li);
    }
    retBox.appendChild(ul);
  }

  const topicsBox = document.getElementById('dash-topics');
  topicsBox.innerHTML = '';
  const topicSel = document.getElementById('quiz-topic');
  const prevTopic = topicSel.value;
  topicSel.innerHTML = '<option value="">Todos os tópicos</option>';
  for (const t of data.topics) {
    const opt = el('option', t.title + ' (' + t.mode + ')');
    opt.value = t.slug;
    topicSel.appendChild(opt);

    const p = el('div', null, 'panel');
    p.appendChild(el('strong', t.title + ' '));
    p.appendChild(el('span', t.mode, 'badge'));
    p.appendChild(el('span', ' · ' + t.facts_count + ' fontes', 'muted'));
    const ul = el('ul', null, 'clean');
    for (const c of t.concepts) {
      const li = el('li');
      li.appendChild(el('span', c.title + (c.confusable_group ? ' [' + c.confusable_group + ']' : '')));
      const badgeCls = c.stage === 'mastered' ? 'badge mastered' : (c.needs_review ? 'badge bad' : 'badge');
      li.appendChild(el('span', c.stage, badgeCls));
      ul.appendChild(li);
    }
    p.appendChild(ul);
    topicsBox.appendChild(p);
  }
  topicSel.value = prevTopic;
}

async function loadDue() {
  const res = await fetch('/api/due');
  const data = await res.json();
  dueQueue = data.cards || [];
  renderCurrentCard();
}

function renderCurrentCard() {
  const meta = document.getElementById('fsrs-meta');
  const front = document.getElementById('fsrs-front');
  const backWrap = document.getElementById('fsrs-back-wrap');
  const revealBtn = document.getElementById('fsrs-reveal');
  const ratings = document.getElementById('fsrs-ratings');

  backWrap.classList.add('hidden');
  ratings.classList.add('hidden');

  if (!dueQueue.length) {
    meta.textContent = 'Trilha A concluída por hoje.';
    front.textContent = 'Nenhum card FSRS vencido agora.';
    revealBtn.classList.add('hidden');
    return;
  }
  const card = dueQueue[0];
  meta.textContent = card.topic_slug + ' / ' + card.concept_title + ' · restam ' + dueQueue.length + ' · S=' + Number(card.stability).toFixed(2) + ' D=' + Number(card.difficulty).toFixed(2);
  front.textContent = card.front;
  document.getElementById('fsrs-back').textContent = card.back;
  revealBtn.classList.remove('hidden');
}

function revealCard() {
  document.getElementById('fsrs-back-wrap').classList.remove('hidden');
  document.getElementById('fsrs-ratings').classList.remove('hidden');
  document.getElementById('fsrs-reveal').classList.add('hidden');
}

async function rateCard(rating) {
  const card = dueQueue.shift();
  await fetch('/api/review', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({card_id: card.id, rating})
  });
  renderCurrentCard();
}

async function loadQuiz() {
  const topic = document.getElementById('quiz-topic').value;
  const inter = document.getElementById('quiz-interleaved').checked;
  const qs = new URLSearchParams();
  if (topic) qs.set('topic', topic);
  if (inter) qs.set('interleaved', '1');
  const res = await fetch('/api/quiz?' + qs.toString());
  const data = await res.json();
  quizQueue = data.items || [];
  quizIdx = 0;
  renderQuizItem();
}

function renderQuizItem() {
  selectedOpt = null;
  selectedConf = null;
  const meta = document.getElementById('quiz-meta');
  const qEl = document.getElementById('quiz-question');
  const optsEl = document.getElementById('quiz-options');
  const confWrap = document.getElementById('quiz-conf-wrap');
  const fbEl = document.getElementById('quiz-feedback');
  const nextWrap = document.getElementById('quiz-next-wrap');
  const submitBtn = document.getElementById('quiz-submit');

  optsEl.innerHTML = '';
  fbEl.classList.add('hidden');
  nextWrap.classList.add('hidden');
  submitBtn.disabled = true;
  document.querySelectorAll('.conf-btn').forEach(b => b.classList.remove('selected'));

  if (!quizQueue.length || quizIdx >= quizQueue.length) {
    meta.textContent = 'Trilha B — Quiz Refutacional';
    qEl.textContent = 'Nenhuma questão disponível para este filtro.';
    confWrap.classList.add('hidden');
    return;
  }

  const item = quizQueue[quizIdx];
  const inter = document.getElementById('quiz-interleaved').checked;
  meta.textContent = 'Questão ' + (quizIdx + 1) + '/' + quizQueue.length + ' · modo: ' + item.exam_mode + (inter ? ' · (tópico oculto — interleaving)' : ' · ' + item.topic_slug);
  qEl.textContent = item.question;
  confWrap.classList.remove('hidden');

  const letters = ['A', 'B', 'C', 'D', 'E'];
  item.options.forEach((optText, i) => {
    const btn = el('button', letters[i] + ') ' + optText, 'option-btn');
    btn.onclick = () => {
      selectedOpt = i;
      optsEl.querySelectorAll('.option-btn').forEach(b => b.classList.remove('selected'));
      btn.classList.add('selected');
      submitBtn.disabled = (selectedOpt === null || selectedConf === null);
    };
    optsEl.appendChild(btn);
  });
}

function pickConfidence(conf) {
  selectedConf = conf;
  document.querySelectorAll('.conf-btn').forEach(b => b.classList.toggle('selected', b.dataset.conf === conf));
  document.getElementById('quiz-submit').disabled = (selectedOpt === null || selectedConf === null);
}

async function submitQuizAnswer() {
  const item = quizQueue[quizIdx];
  const res = await fetch('/api/quiz-answer', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
      quiz_item_id: item.id,
      selected_index: selectedOpt,
      confidence: selectedConf
    })
  });
  const data = await res.json();
  document.getElementById('quiz-conf-wrap').classList.add('hidden');

  const fb = document.getElementById('quiz-feedback');
  fb.innerHTML = '';
  fb.className = 'feedback ' + (data.passed ? (data.false_positive_risk ? 'warn' : 'ok') : 'bad');

  if (data.passed && data.false_positive_risk) {
    fb.appendChild(el('strong', 'Acertou — mas marcado como CHUTE (risco de falso positivo). '));
  } else if (data.passed) {
    fb.appendChild(el('strong', 'Correto! '));
  } else if (data.hypercorrection_retest_scheduled) {
    fb.appendChild(el('strong', 'Erro de ALTA CONFIANÇA — re-teste curto (24h) agendado automaticamente. '));
  } else {
    fb.appendChild(el('strong', 'Incorreto. '));
  }

  if (!data.passed && data.refutation) {
    fb.appendChild(el('p', 'Por que sua alternativa está errada: ' + data.refutation));
  }
  fb.appendChild(el('p', 'Gabarito: ' + data.correct_option));
  fb.appendChild(el('p', 'Explicação: ' + data.explanation, 'muted'));
  fb.classList.remove('hidden');
  document.getElementById('quiz-next-wrap').classList.remove('hidden');
}

function nextQuizItem() {
  quizIdx += 1;
  renderQuizItem();
}

loadStatus();
</script>
</body>
</html>
"""
