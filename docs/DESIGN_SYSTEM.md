# My AI Teacher Design System — *Obsidian Studio* & *Alabaster Studio*

Design system minimalista, sem dependências externas (CSS puro em `src/my_ai_teacher/web_ui.py`), com **detecção automática de tema do sistema (`prefers-color-scheme`)** + alternância manual instantânea via `data-theme="light|dark"` (persistida em `localStorage["my_ai_teacher_theme_v1"]`).

## 1. Tokens de Cor (Dark & Light)

- **Escuro (`Obsidian Studio`, padrão):** `--bg-canvas: #090b10`, `--bg-surface: #0f131b`, `--bg-elevated: #151b26`, `--bg-code: #07090e`, `--text-primary: #eef2f9`, `--accent: #7c96ff`.
- **Claro (`Alabaster Studio`, automático em `@media (prefers-color-scheme: light)` ou `[data-theme="light"]`):** `--bg-canvas: #f5f7fb`, `--bg-surface: #ffffff`, `--bg-elevated: #f8fafd`, `--bg-code: #f1f5f9`, `--text-primary: #0f172a`, `--accent: #3b5bdb`.

| Token | Escuro | Claro | Uso |
|---|---|---|---|
| `--bg-canvas` | `#090b10` | `#f5f7fb` | Fundo base da aplicação |
| `--bg-surface` | `#0f131b` | `#ffffff` | Header, sidebar de conceitos e painel do tutor |
| `--bg-elevated` | `#151b26` | `#f8fafd` | Cards de aula, blocos de quiz e mensagens do tutor |
| `--bg-interactive` | `#1c2433` | `#edf1f8` | Botões, selects, inputs e hover de itens |
| `--bg-code` | `#07090e` | `#f1f5f9` | Blocos `<pre class="code-block">` |
| `--text-primary` | `#eef2f9` | `#0f172a` | Títulos, Mapa Mental, enunciados e texto principal |
| `--text-secondary` | `#9aa7bd` | `#475569` | Metadados, legendas e explicações secundárias |
| `--accent` | `#7c96ff` | `#3b5bdb` | Ação primária, item selecionado, foco e estágio em estudo |
| `--ok` | `#34d399` | `#059669` | Conceito dominado (`mastered`) e resposta correta |
| `--warn` | `#fbbf24` | `#b45309` | Transferência, contraste confundível e acerto no chute |
| `--bad` | `#fb7185` | `#e11d48` | Erro de alta confiança e alerta de re-teste 24h |

## 2. Hierarquia Tipográfica (Editorial + Q&A)

- **Sans (`--font-sans`):** `'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif` (com `-webkit-font-smoothing: antialiased`).
- **Mono (`--font-mono`):** `'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`.
- **Mapa Mental (`.mental-map-heading` + `.mental-map-body`):** título em escala `h2` (`1.38rem`, peso `750`, barra lateral índigo) com corpo em evidência (`1.08rem`, `line-height: 1.78`, peso `500`).
- **Dinâmica de Perguntas e Respostas:**
  - Enunciado de Quiz (`.qa-question`): `1.22rem`, peso `650`, `line-height: 1.52`.
  - Alternativas (`.option-btn`): `0.97rem`, peso `500`, `line-height: 1.58`.
  - Perguntas de Autoexplicação / Prática (`.qa-prompt`): `1.06rem`, peso `500`, `line-height: 1.72`.
  - Mensagens do Chat (`.msg`) e Feedback Refutacional (`.feedback`): `0.95rem–0.96rem`, `line-height: 1.65–1.66`.
  - Frente do Flashcard FSRS (`#fsrs-front`): `1.32rem`, peso `700`.
- **Raios:** `--radius-sm: 6px`, `--radius-md: 10px`, `--radius-lg: 14px`, `--radius-pill: 999px`.
- **Foco acessível:** `--focus-ring` aplicado em `:focus-visible`.

## 3. Scrollbars Customizadas (`.scroll-y` e globais)

Todas as áreas roláveis (`sidebar`, `lesson-pane`, `chat-messages`, `standalone`, `code-block`) usam:
- `scrollbar-width: thin` e `scrollbar-color: var(--sb-thumb-idle) transparent` (acende para `var(--sb-thumb-panel)` no `:hover` do container).
- `scrollbar-gutter: stable` nos painéis verticais para eliminar saltos de layout.
- Em Chromium/WebKit: trilho transparente (`width: 8px; height: 8px`), polegar arredondado flutuante (`border: 2px solid transparent; background-clip: content-box`) usando os tokens semânticos `--sb-thumb-idle` (`rgba(148, 163, 184, 0.14)` escuro / `rgba(15, 23, 42, 0.13)` claro), `--sb-thumb-panel` (`0.30` / `0.28` no hover do painel) e `--sb-thumb-hover` (`rgba(124, 150, 255, 0.62)` / `rgba(59, 91, 219, 0.56)` ao passar/arrastar sobre a barra).

## 4. Componentes-Chave

- **Topbar + Segmented Nav:** barra compacta com seletor de tópico e alternância clara entre *Sala de Aula*, *Trilha B: Quiz* e *Trilha A: FSRS*.
- **Concept Rail (Sidebar):** itens clicáveis com indicador lateral ativo (`::before`), barra de progresso de maestria e pílulas de estado (`Aula ✓`, `N quiz`, estágio).
- **Lesson Cards & Fade-Out:** separação visual clara entre *Mapa Mental*, *Exemplo Resolvido* (`code-block`), *Contraste* (`contrast-card`) e *Checagem de Autoexplicação* (`prompt-card`). Quando `auto_explain_faded == true` (≥2 acertos seguidos), o card de autoexplicação colapsa automaticamente para o estado concluído (`#lesson-self-explain-faded`) evitando *Expertise Reversal*.
- **Selection Hover Popover (`.selection-popover`):** ao selecionar texto em qualquer aula, quiz, flashcard ou resposta do tutor, exibe um botão flutuante (`✦ Explicar no Tutor` / `✦ Ask Tutor to explain`) que preenche a caixa do chat e abre o painel do tutor automaticamente.
- **Alternância Instantânea EN / PT-BR (`localStorage["my_ai_teacher_lang_v1"]`):** botão `PT-BR` / `EN` na barra superior traduz toda a interface (navegação, mapa, aulas, quiz, feedback refutacional, FSRS, chat e popover de layout) e envia `lang` para `/api/chat` e `/api/lesson/generate`.
- **Tutor Chat Stream:** bolhas distintas para aluno e tutor, renderização segura de blocos de código via `textContent` (zero `innerHTML` inseguro), pílulas de confiança (*Chute / Dúvida / Certeza*) e atalho `/example`.
- **Refutational Quiz:** opções com badge de letra (`A/B/C`), seleção obrigatória de confiança pré-gabarito e cards semânticos de feedback imediato (`ok`, `warn`, `bad`).
- **Syntax Highlighting Zero-Dependência (Dracula / Leitura / IDEs Claras / P&B):** tokenizador DOM seguro (`textContent` apenas) aplicado ao *Exemplo Resolvido* e aos blocos de código do chat, com seletor de linguagem (`Auto`, `TSX / JS`, `Python`, `SQL`, `HTML / CSS`, `JSON`, `Bash`, `Texto puro`), botão `Copiar` e seletor de tema do bloco:
  - `Auto (Tema)` (sincroniza automaticamente entre **Dracula** e **Alabaster/GitHub Light** ao trocar o tema da tela)
  - `Dracula` (`#282a36`), `Claro (GitHub)` (`#f6f8fa`)
  - **Leitura (estilo Readest):** `Readest Sépia` (amarronzado quente `#f4ecd8` / texto `#433422`) e `Readest Papel` (marfim suave `#fbf8f1`)
  - **IDEs brancões clássicos:** `IntelliJ Light` (`#ffffff`, azul `#0033b3`, verde `#067d17`, roxo `#871094`) e `Eclipse Classic` (`#ffffff`, vinho `#7f0055`, comentários verde `#3f7f5f`, strings `#2a00ff`)
  - **Monocromáticos:** `P&B Escuro` e `P&B Claro`.

## 5. Layout Responsivo, Painéis Colapsáveis e Controles de Largura

- **Tokens ajustáveis pelo usuário (salvos em `localStorage["my_ai_teacher_layout_v1"]`):**
  - `--content-max-w`: presets `760px`, `920px` (padrão), `1180px`, `1440px` e `100%` (aplicados à área central `.lesson-inner` e às views standalone `.standalone`).
  - `--sidebar-w`: `200px`–`460px` (padrão `280px`), ajustável via slider ou divisória arrastável (`.resize-handle[data-resize="sidebar"]`).
  - `--chat-w`: `280px`–`680px` (padrão `390px`), ajustável via slider ou divisória arrastável (`.resize-handle[data-resize="chat"]`).
- **Ocultação independente & Modo Foco:**
  - `Mapa` (`Alt+1`) oculta/exibe a sidebar esquerda; `Tutor` (`Alt+2`) oculta/exibe o chat direito.
  - `Foco` (`Alt+F`) ou **Só o Quiz no meio** oculta ambas as laterais e centraliza exclusivamente a Aula ou o Quiz no meio da tela.
- **Responsividade (`<= 1024px`):** sidebar e chat viram *drawers* sobrepostos com `.drawer-backdrop` clicável (`Esc` fecha), preservando 100% da largura da tela para leitura e resolução do quiz.

