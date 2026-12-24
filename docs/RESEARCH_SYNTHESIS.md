# Síntese de Evidência Científica — Ensino com LLMs, Ciência Cognitiva e Psicometria

Este documento registra a base empírica (2001–2026) que fundamenta o `my-ai-teacher`, incluindo **tanto os efeitos positivos quanto as condições de contorno onde cada técnica falha ou reverte**.

---

## 1. LLMs como Tutores: O que os RCTs Realmente Provam

### 1.1 O Efeito Muleta (Por que chat livre com LLM prejudica o aprendizado)
* **Bastani, Bastani, Sungu et al. (*PNAS*, Wharton/UPenn, $N \approx 1{,}000$ estudantes):**
  * **GPT Base (sem guardrails):** elevou as notas de *prática* em **+48%**, mas fez os alunos pontuarem **17% pior** que o grupo controle (sem IA) nas provas sem ajuda.
  * **GPT Tutor (com guardrails pedagógicos e dicas graduais):** elevou a prática em **+127%** e eliminou a penalidade de **-17%** na prova final.
* **Por que LLMs puros falham como professores humanos** (*MRBench* — Maurya et al., **NAACL 2025**; *MathTutorBench* — Macina et al., **EMNLP 2025**):
  * O alinhamento RLHF padrão otimiza *satisfação imediata* e *ausência de atrito*, produzindo três modos de falha crônicos:
    1. **Vazamento prematuro de resposta:** no MRBench, mesmo o GPT-4 revela a resposta cedo demais em ~47% dos turnos de erro.
    2. **Sycophancy (bajulação):** valida premissas erradas do aluno em vez de confrontá-las.
    3. **Diagnóstico raso de misconcepção:** reage à superfície textual em vez de isolar a regra mental quebrada.

### 1.2 Quando Tutores de IA Igualam ou Superam Aulas Ativas
* **Harvard *PS2 Pal* — Kestin, Miller et al. (*Scientific Reports*, junho/2025, $N = 194$, crossover RCT):**
  * Comparado às aulas presenciais de aprendizagem ativa da própria Harvard: **ganhos medianos >2× maiores** (mediana pós-teste **4,5 vs. 3,5**; tamanho de efeito **$d = 0.63\text{ a }1.3$**) em **menos tempo** (**49 min vs. 60 min**), maior engajamento (**4,1 vs. 3,6**) e **83%** avaliando explicações $\ge$ instrutores humanos.
  * **Condição crítica de validade:** funcionou *porque* professores de física **pré-autoraram** roteiros passo a passo e frameworks de problema — não foi um prompt solto inventando currículo da cabeça.
* **Harvard CS50.ai / Duck Debugger — Liu, Zenke, Malan et al. (*SIGCSE 2024*):**
  * Escalou para **>115.000 usuários** e milhões de prompts; **88%** de acurácia curricular nos fóruns.
  * Baseado em restrição estrita de não emitir soluções prontas + RAG sobre transcrições de aula, manuais e especificações.
* **Google DeepMind LearnLM (2024–2025 + RCT no Reino Unido com Eedi):**
  * Treinado em **Pedagogical Instruction Following** (5 pilares: aprendizagem ativa, gestão de carga cognitiva, adaptação ao aluno, metacognição e curiosidade).
  * Preferência de avaliadores especialistas em testes cegos: **+31% sobre GPT-4o**, **+11% sobre Claude 3.5 Sonnet**, **+13% sobre Gemini 1.5 Pro**. Em sala de aula, respostas diretas caíram para **<2–3%** dos turnos.
* **Stanford *Tutor CoPilot* — Wang, Demszky et al. (2024/2025 RCT):**
  * Sugerir movimentos pedagógicos de tutores especialistas elevou a maestria em **+4 pontos percentuais** no geral ($p < 0.01$) e **+9 pontos percentuais** para alunos pareados com tutores iniciantes.
* **Calibração de linha de base — VanLehn (2011):**
  * Revisou o mito dos "2 sigma" de Bloom ($d = 2.0$): tutoria humana 1:1 real tem **$d = 0.79$**, e Sistemas Tutores Inteligentes (ITS) bem projetados já atingem **$d = 0.76$**.

### 1.3 O Limite de Verificadores Multi-Agente
* **Yasir et al. (2026, *When Verification Hurts*, arXiv:2603.27076):** loops multi-agente de verificação ajudam tutores fracos (<70% de acurácia), mas **degradam tutores fortes em 4–6 pontos percentuais** por excesso de rejeições e rigidez indevida.

---

## 2. Ciência Cognitiva: Efeitos Reais e Suas Condições de Contorno

| Técnica | Efeito Principal | Condição de Contorno / Onde Reverte | Regra no `my-ai-teacher` |
| :--- | :--- | :--- | :--- |
| **ICAP** (Chi & Wylie, 2014) | $\text{Interactive} > \text{Constructive} > \text{Active} > \text{Passive}$ | Marcar múltipla escolha é *Active* (reconhecimento), inferior à geração de código/texto/prova (*Constructive*). | Prática construtiva é o padrão; MCQ só como complemento diagnóstico rápido ou treino literal de prova. |
| **Prática de Recuperação** (Dunlosky et al., 2013; Donoghue & Hattie, 2021) | Utilidade "Alta"; $d \approx 0.50\text{–}0.67$. | Sem feedback corretivo, erros repetidos podem se fixar. | Recuperação ativa obrigatória + feedback corretivo imediato. |
| **Worked Examples + Carga Cognitiva** (Kirschner, Sweller & Clark, 2006; Ashman, Kalyuga & Sweller, 2020) | Para iniciantes com alta interatividade de elementos, instrução explícita + exemplo resolvido (**I-PS**) supera problema-primeiro (**PS-I**) em prática e transferência. | **Expertise Reversal (Kalyuga, 2007):** à medida que o esquema amadurece, exemplos completos viram redundância e devem desaparecer (*fading*). | Conceito novo começa em **I-PS** e migra para problema independente assim que a base firma. |
| **Productive Failure (PS-I)** (Sinha & Kapur, 2021 — 53 estudos, 166 comparações) | $g = 0.36$ geral; $g = 0.37\text{–}0.58$ com alta fidelidade ($g = 0.87$ ajustado). | **Inverte a favor de I-PS** quando faltam blocos fundacionais ou em habilidades gerais. | Acionado **seletivamente**: só com pré-requisitos dominados e conceitos contraintuitivos (máx. 2 turnos). |
| **Autoexplicação** (Chi et al., 1989; Bisra et al., 2018 — 64 estudos) | $g \approx 0.55$ geral. | Vantagem cai frente a boas explicações; sofre *Expertise Reversal*; autoexplicação errada sem correção imediata consolida erro. | 1 pergunta curta de autoexplicação após exemplo resolvido, verificada na hora e desligada após 2 acertos. |
| **Interleaving** (Brunmair & Richter, 2019 — 59 estudos, 238 ES; Rohrer et al., 2020) | $g = 0.42$ geral ($g = 0.34$ matemática; outlier de $d = 0.83$ em RCT de 4 meses de discriminação de estratégia). | **Palavras: $g = -0.39$ (bloco vence!)**; texto expositivo: não-significativo; baixa similaridade / aquisição inicial: bloco vence (Carvalho & Goldstone, 2014). | Intercalar **somente** conceitos já adquiridos e **confundíveis entre si**, nunca na 1ª exposição. |
| **Casos Contrastantes** (Schwartz & Bransford, 1998; Alfieri et al., 2013) | $d \approx 0.50$ quando bem estruturado. | Iniciantes fixam em ruído superficial se o par mínimo não isolar 1 invariante claro. | Sob demanda, apenas em pares clássicos de confusão. |
| **Hypercorrection Effect** (Butterfield & Metcalfe, 2001, 2006) | Erros de alta confiança corrigidos capturam atenção imediata. | **Butler, Fazio & Marsh (2011):** após 1 semana, quando o feedback apaga, **erros de alta confiança retornam em taxa MAIOR**. Em misconcepções conceituais profundas falha sem **texto refutacional explícito** (van Loon et al., 2015). | 3 botões de confiança (`Chute / Dúvida / Certeza`): erro com `Certeza` dispara texto refutacional + re-teste curto. |
| **FSRS** (Ye et al., KDD 2022 — modelo DSR) | Reduz carga de revisão em **20–30%** vs. SM-2 mantendo ~90% de retenção; elimina *Ease Hell*. | Pressupõe **item estacionário** (dificuldade fixa entre revisões). | FSRS restrito à **Trilha A** (cards atômicos fixos); questões inéditas rodam na **Trilha B** desacoplada. |

---

## 3. Psicometria de Múltipla Escolha e Limites de LLMs

* **Negative Testing Effect (Roediger & Marsh, 2005):** distratores plausíveis implantam memórias falsas (*lure intrusions*); quanto mais alternativas plausíveis, maior a intrusão.
* **3 opções são ótimas (Rodriguez, 2005 — meta-análise de 80 anos):** 1 correta + 2 distratores maximizam eficiência psicométrica sem gerar enchimento. 5 opções só se justificam quando o próprio construto treinado é o formato literal de uma prova (ex.: ENEM).
* **Feedback imediato obrigatório (Butler & Roediger, 2008):** corrige e neutraliza intrusões de distratores; gabarito só no fim de um simulado longo amplifica contaminação.
* **Limites empíricos de LLMs gerando distratores:** *LookAlike* (2025, Eedi) obteve apenas **51,6%** de acurácia em distratores e **57,2%** em geração de erros; *DiVERT* (EMNLP 2024) confirmou dificuldade de modelos zero-shot em reproduzir erros humanos reais.
* **Flaw em "Solver Cego" (Balepur, Ravichander & Rudinger, ACL 2024):** LLMs acertam até **+33pp** acima do acaso vendo apenas as opções (por inferência abdutiva + conhecimento do mundo), invalidando filtros automáticos de "solver sem enunciado".
* **Limites do Two-Tier (Caleon & Subramaniam, 2010):** Two-Tier ainda sofre falsos positivos e confunde confiança no conteúdo com confiança na justificativa; em LLMs, a 2ª camada vaza pistas lexicais para a 1ª.

---

## 4. Panorama de Projetos Open-Source Auditados (2025–2026)

| Repositório | Maturidade Real | O que Aproveitamos | Por que Não Adotamos Inteiro |
| :--- | :--- | :--- | :--- |
| `cskwork/supertutor-skill` | ~31★, solo | Regra *Never-Vague*, `facts.json`, critic apenas nas fronteiras, foco em transferência inédita. | Sem FSRS real, sem UI de revisão, gate apenas estrutural. |
| `ArnaudGuiovanna/tutor-mcp` | ~124★, v0.7.x, bus factor 1 | Ideia de separar estado persistente (SQLite + FSRS) do chat. | ~70 tools MCP poluindo contexto global, instalador `curl \| sh`, BKT ruidoso em chat livre. |
| `skillcoco/skillcoco` | ~11★, MIT | Referência de SQLite WAL + verificação executável em terminal. | App desktop isolado (builds focados em macOS), SM-2 em vez de FSRS, Studio fechado. |
| `ltcd0475/lemma` | 1★ | Ideia de verificação simbólica + quadro interativo. | Projeto pessoal recém-criado, stack pesada (Neo4j/Qdrant/Node/Python), fora do CLI. |
| `vesperchinn/learn-anything-skill` | ~23–28★ | Organização limpa de progresso por tópico. | Markdown puro, sem código, sem FSRS, sem validação. |
| `nicyscaria/AEQG-MCQ-Distractors-Physics` | Protótipo acadêmico | Prompting de distratores a partir de misconcepções. | Restrito a física, sem validação psicométrica multi-domínio. |
