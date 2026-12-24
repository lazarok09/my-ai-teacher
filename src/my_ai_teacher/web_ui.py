"""Self-contained offline HTML/CSS/JS Web Classroom UI served by localhost server."""

HTML_APP = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>my-ai-teacher — Sala de Aula Web, Tutor Antigravity &amp; FSRS</title>
<style>
  /* ==========================================================================
     My AI Teacher Design System — Obsidian Studio (Dark) & Alabaster Studio (Light)
     Auto-detects OS prefers-color-scheme; toggle sets data-theme="light|dark".
     ========================================================================== */
  :root {
    color-scheme: dark;

    /* Surfaces */
    --bg-canvas: #090b10;
    --bg-surface: #0f131b;
    --bg-elevated: #151b26;
    --bg-interactive: #1c2433;
    --bg-code: #07090e;
    --bg-header: rgba(15, 19, 27, 0.94);
    --bg-chat-head: rgba(21, 27, 38, 0.55);
    --bg-compose: rgba(15, 19, 27, 0.96);
    --bg-backdrop: rgba(4, 6, 10, 0.62);

    /* Borders */
    --border-subtle: rgba(148, 163, 184, 0.12);
    --border-default: rgba(148, 163, 184, 0.20);
    --border-strong: rgba(148, 163, 184, 0.36);

    /* Text */
    --text-primary: #eef2f9;
    --text-secondary: #9aa7bd;
    --text-tertiary: #6b7890;
    --text-code: #dbe4f6;
    --text-on-accent: #080b12;
    --brand-gradient: linear-gradient(135deg, #eef2f9 0%, #a5b8ff 100%);

    /* Brand & Pedagogical Semantic Accents */
    --accent: #7c96ff;
    --accent-hover: #95abff;
    --accent-soft: rgba(124, 150, 255, 0.12);
    --accent-border: rgba(124, 150, 255, 0.38);

    --ok: #34d399;
    --ok-soft: rgba(52, 211, 153, 0.12);
    --ok-border: rgba(52, 211, 153, 0.38);

    --warn: #fbbf24;
    --warn-soft: rgba(251, 191, 36, 0.12);
    --warn-border: rgba(251, 191, 36, 0.40);

    --bad: #fb7185;
    --bad-soft: rgba(251, 113, 133, 0.12);
    --bad-border: rgba(251, 113, 133, 0.42);

    /* Typography */
    --font-sans: 'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
    --font-mono: 'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;

    /* Radii & Elevation */
    --radius-sm: 6px;
    --radius-md: 10px;
    --radius-lg: 14px;
    --radius-pill: 999px;
    --shadow-card: 0 1px 2px rgba(0, 0, 0, 0.35), 0 8px 24px rgba(0, 0, 0, 0.22);
    --focus-ring: 0 0 0 2px rgba(124, 150, 255, 0.40);

    /* Code Syntax Highlighting — Authentic Dracula (Dark Default) */
    --code-bg: #282a36;
    --code-head-bg: #21222c;
    --code-border: #44475a;
    --code-fg: #f8f8f2;
    --tok-comment: #6272a4;
    --tok-keyword: #ff79c6;
    --tok-string: #f1fa8c;
    --tok-number: #bd93f9;
    --tok-fn: #50fa7b;
    --tok-type: #8be9fd;
    --tok-attr: #ffb86c;
    --tok-op: #ff79c6;

    /* Scrollbar tokens */
    --sb-thumb-idle: rgba(148, 163, 184, 0.14);
    --sb-thumb-panel: rgba(148, 163, 184, 0.30);
    --sb-thumb-hover: rgba(124, 150, 255, 0.62);

    /* Responsive Layout Tokens (user-tunable via Layout popover & drag handles) */
    --sidebar-w: 280px;
    --chat-w: 390px;
    --content-max-w: 920px;
    --header-h: 56px;
  }

  /* Light Theme — Alabaster Studio (automatic OS detection) */
  @media (prefers-color-scheme: light) {
    :root:not([data-theme="dark"]) {
      color-scheme: light;
      --bg-canvas: #f5f7fb;
      --bg-surface: #ffffff;
      --bg-elevated: #f8fafd;
      --bg-interactive: #edf1f8;
      --bg-code: #f1f5f9;
      --bg-header: rgba(255, 255, 255, 0.92);
      --bg-chat-head: rgba(248, 250, 253, 0.92);
      --bg-compose: rgba(255, 255, 255, 0.97);
      --bg-backdrop: rgba(15, 23, 42, 0.32);

      --border-subtle: rgba(15, 23, 42, 0.09);
      --border-default: rgba(15, 23, 42, 0.16);
      --border-strong: rgba(15, 23, 42, 0.28);

      --text-primary: #0f172a;
      --text-secondary: #475569;
      --text-tertiary: #64748b;
      --text-code: #1e293b;
      --text-on-accent: #ffffff;
      --brand-gradient: linear-gradient(135deg, #0f172a 0%, #3b5bdb 100%);

      --accent: #3b5bdb;
      --accent-hover: #2f4bc4;
      --accent-soft: rgba(59, 91, 219, 0.10);
      --accent-border: rgba(59, 91, 219, 0.32);

      --ok: #059669;
      --ok-soft: rgba(5, 150, 105, 0.10);
      --ok-border: rgba(5, 150, 105, 0.34);

      --warn: #b45309;
      --warn-soft: rgba(217, 119, 6, 0.10);
      --warn-border: rgba(217, 119, 6, 0.35);

      --bad: #e11d48;
      --bad-soft: rgba(225, 29, 72, 0.09);
      --bad-border: rgba(225, 29, 72, 0.34);

      --shadow-card: 0 1px 2px rgba(15, 23, 42, 0.05), 0 6px 20px rgba(15, 23, 42, 0.06);
      --focus-ring: 0 0 0 2px rgba(59, 91, 219, 0.32);

      /* Code Syntax Highlighting — Alabaster Light (auto when OS is Light) */
      --code-bg: #f6f8fa;
      --code-head-bg: #eaeef4;
      --code-border: rgba(15, 23, 42, 0.14);
      --code-fg: #1f2328;
      --tok-comment: #6e7781;
      --tok-keyword: #cf222e;
      --tok-string: #0a3069;
      --tok-number: #0550ae;
      --tok-fn: #8250df;
      --tok-type: #116329;
      --tok-attr: #953800;
      --tok-op: #cf222e;

      --sb-thumb-idle: rgba(15, 23, 42, 0.13);
      --sb-thumb-panel: rgba(15, 23, 42, 0.28);
      --sb-thumb-hover: rgba(59, 91, 219, 0.56);
    }
  }

  /* Light Theme — Explicit manual toggle */
  :root[data-theme="light"] {
    color-scheme: light;
    --bg-canvas: #f5f7fb;
    --bg-surface: #ffffff;
    --bg-elevated: #f8fafd;
    --bg-interactive: #edf1f8;
    --bg-code: #f1f5f9;
    --bg-header: rgba(255, 255, 255, 0.92);
    --bg-chat-head: rgba(248, 250, 253, 0.92);
    --bg-compose: rgba(255, 255, 255, 0.97);
    --bg-backdrop: rgba(15, 23, 42, 0.32);

    --border-subtle: rgba(15, 23, 42, 0.09);
    --border-default: rgba(15, 23, 42, 0.16);
    --border-strong: rgba(15, 23, 42, 0.28);

    --text-primary: #0f172a;
    --text-secondary: #475569;
    --text-tertiary: #64748b;
    --text-code: #1e293b;
    --text-on-accent: #ffffff;
    --brand-gradient: linear-gradient(135deg, #0f172a 0%, #3b5bdb 100%);

    --accent: #3b5bdb;
    --accent-hover: #2f4bc4;
    --accent-soft: rgba(59, 91, 219, 0.10);
    --accent-border: rgba(59, 91, 219, 0.32);

    --ok: #059669;
    --ok-soft: rgba(5, 150, 105, 0.10);
    --ok-border: rgba(5, 150, 105, 0.34);

    --warn: #b45309;
    --warn-soft: rgba(217, 119, 6, 0.10);
    --warn-border: rgba(217, 119, 6, 0.35);

    --bad: #e11d48;
    --bad-soft: rgba(225, 29, 72, 0.09);
    --bad-border: rgba(225, 29, 72, 0.34);

    --shadow-card: 0 1px 2px rgba(15, 23, 42, 0.05), 0 6px 20px rgba(15, 23, 42, 0.06);
    --focus-ring: 0 0 0 2px rgba(59, 91, 219, 0.32);

    /* Code Syntax Highlighting — Alabaster Light (manual Light theme) */
    --code-bg: #f6f8fa;
    --code-head-bg: #eaeef4;
    --code-border: rgba(15, 23, 42, 0.14);
    --code-fg: #1f2328;
    --tok-comment: #6e7781;
    --tok-keyword: #cf222e;
    --tok-string: #0a3069;
    --tok-number: #0550ae;
    --tok-fn: #8250df;
    --tok-type: #116329;
    --tok-attr: #953800;
    --tok-op: #cf222e;

    --sb-thumb-idle: rgba(15, 23, 42, 0.13);
    --sb-thumb-panel: rgba(15, 23, 42, 0.28);
    --sb-thumb-hover: rgba(59, 91, 219, 0.56);
  }

  * {
    box-sizing: border-box;
    scrollbar-width: thin;
    scrollbar-color: var(--sb-thumb-idle) transparent;
  }
  *:hover {
    scrollbar-color: var(--sb-thumb-panel) transparent;
  }
  *::-webkit-scrollbar {
    width: 8px;
    height: 8px;
  }
  *::-webkit-scrollbar-track {
    background: transparent;
  }
  *::-webkit-scrollbar-corner {
    background: transparent;
  }
  *::-webkit-scrollbar-thumb {
    background-color: var(--sb-thumb-idle);
    border-radius: var(--radius-pill);
    border: 2px solid transparent;
    background-clip: content-box;
    transition: background-color 0.2s ease;
  }
  *:hover::-webkit-scrollbar-thumb {
    background-color: var(--sb-thumb-panel);
  }
  *::-webkit-scrollbar-thumb:hover,
  *::-webkit-scrollbar-thumb:active {
    background-color: var(--sb-thumb-hover);
  }

  html, body { height: 100%; }
  body {
    margin: 0;
    font-family: var(--font-sans);
    background: var(--bg-canvas);
    color: var(--text-primary);
    line-height: 1.58;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    display: flex;
    flex-direction: column;
  }

  /* Header / Topbar */
  header {
    position: relative;
    display: flex; align-items: center; justify-content: space-between; gap: 0.75rem;
    min-height: var(--header-h);
    padding: 0.55rem 1.15rem;
    border-bottom: 1px solid var(--border-subtle);
    background: var(--bg-header);
    backdrop-filter: blur(10px);
    flex-shrink: 0; flex-wrap: wrap;
    z-index: 30;
  }
  .brand { display: flex; align-items: center; gap: 0.65rem; }
  .brand h1 {
    margin: 0; font-size: 1.08rem; font-weight: 700; letter-spacing: 0.02em;
    background: var(--brand-gradient);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  }
  .brand .pill {
    font-size: 0.71rem; padding: 0.18rem 0.6rem; border-radius: var(--radius-pill);
    background: var(--accent-soft); color: var(--accent);
    border: 1px solid var(--accent-border); font-weight: 600; letter-spacing: 0.01em;
  }
  @media (max-width: 900px) { .brand .pill { display: none; } }
  nav { display: flex; gap: 0.38rem; align-items: center; flex-wrap: wrap; }
  .nav-sep { width: 1px; height: 22px; background: var(--border-subtle); margin: 0 0.2rem; }
  .panel-toggles { display: inline-flex; gap: 0.28rem; align-items: center; }
  button.toggle-on {
    background: var(--accent-soft);
    color: var(--accent);
    border-color: var(--accent-border);
    font-weight: 600;
  }
  button.icon-close {
    padding: 0.18rem 0.48rem; font-size: 0.85rem; line-height: 1.1;
    border-color: transparent; background: transparent; color: var(--text-tertiary);
  }
  button.icon-close:hover { color: var(--text-primary); background: var(--bg-interactive); }

  /* Layout Popover */
  .layout-popover {
    position: fixed; top: calc(var(--header-h) + 8px); right: 16px;
    width: min(330px, calc(100vw - 24px));
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: var(--radius-lg);
    padding: 1rem 1.05rem;
    box-shadow: 0 18px 48px rgba(0, 0, 0, 0.58);
    z-index: 60;
    display: flex; flex-direction: column; gap: 0.9rem;
  }
  .lp-head { display: flex; justify-content: space-between; align-items: center; }
  .lp-group { display: flex; flex-direction: column; gap: 0.4rem; }
  .lp-label {
    display: flex; justify-content: space-between; align-items: center;
    font-size: 0.78rem; color: var(--text-secondary); font-weight: 600;
  }
  .lp-presets { display: flex; gap: 0.3rem; flex-wrap: wrap; }
  .lp-presets button { flex: 1; min-width: 52px; padding: 0.32rem 0.45rem; font-size: 0.76rem; }
  input[type="range"] {
    width: 100%; accent-color: var(--accent); cursor: pointer;
  }
  .lp-actions {
    display: flex; gap: 0.4rem; flex-wrap: wrap;
    padding-top: 0.6rem; border-top: 1px solid var(--border-subtle);
  }

  /* Text Selection Hover Dialog */
  .selection-popover {
    position: fixed;
    z-index: 80;
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.3rem 0.38rem;
    background: var(--bg-surface);
    border: 1px solid var(--accent-border);
    border-radius: var(--radius-pill);
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.38), var(--focus-ring);
    transform: translateX(-50%);
    animation: selPopIn 0.12s ease-out;
  }
  @keyframes selPopIn {
    from { opacity: 0; transform: translateX(-50%) translateY(4px) scale(0.97); }
    to { opacity: 1; transform: translateX(-50%) translateY(0) scale(1); }
  }
  .selection-popover button {
    border-radius: var(--radius-pill);
    padding: 0.3rem 0.72rem;
    font-size: 0.78rem;
    font-weight: 600;
    white-space: nowrap;
  }
  .chat-input-flash {
    box-shadow: var(--focus-ring);
    border-color: var(--accent) !important;
  }

  /* Controls */
  button {
    cursor: pointer;
    border: 1px solid var(--border-default);
    background: var(--bg-elevated);
    color: var(--text-primary);
    padding: 0.46rem 0.85rem;
    border-radius: var(--radius-md);
    font-family: inherit;
    font-size: 0.84rem;
    font-weight: 500;
    transition: border-color 0.16s ease, background-color 0.16s ease, transform 0.1s ease, color 0.16s ease;
  }
  button:hover:not(:disabled) {
    border-color: var(--border-strong);
    background: var(--bg-interactive);
  }
  button:active:not(:disabled) { transform: translateY(0.5px); }
  button:focus-visible, select:focus-visible, textarea:focus-visible {
    outline: none;
    box-shadow: var(--focus-ring);
    border-color: var(--accent);
  }
  button:disabled { opacity: 0.45; cursor: not-allowed; }
  button.active, button.primary {
    background: var(--accent);
    color: var(--text-on-accent);
    border-color: var(--accent);
    font-weight: 600;
  }
  button.active:hover:not(:disabled), button.primary:hover:not(:disabled) {
    background: var(--accent-hover);
    border-color: var(--accent-hover);
  }
  button.ghost { background: transparent; border-color: var(--border-subtle); color: var(--text-secondary); }
  button.ghost:hover:not(:disabled) { color: var(--text-primary); border-color: var(--border-default); background: var(--bg-elevated); }
  button.sm { padding: 0.28rem 0.62rem; font-size: 0.76rem; border-radius: var(--radius-sm); }

  select, textarea {
    background: var(--bg-elevated);
    color: var(--text-primary);
    border: 1px solid var(--border-default);
    border-radius: var(--radius-md);
    padding: 0.48rem 0.72rem;
    font-family: inherit;
    font-size: 0.86rem;
    transition: border-color 0.16s ease, background-color 0.16s ease;
  }
  select:hover, textarea:hover { border-color: var(--border-strong); }
  textarea::placeholder { color: var(--text-tertiary); }

  .hidden { display: none !important; }
  .muted { color: var(--text-secondary); font-size: 0.84rem; }

  /* Semantic Badges */
  .badge {
    display: inline-flex; align-items: center; gap: 0.25rem;
    padding: 0.12rem 0.52rem; border-radius: var(--radius-pill);
    font-size: 0.71rem; font-weight: 600; letter-spacing: 0.01em;
    background: var(--bg-interactive); border: 1px solid var(--border-subtle);
    color: var(--text-secondary); white-space: nowrap;
  }
  .badge.mapped, .badge.guided {
    color: var(--accent); background: var(--accent-soft); border-color: var(--accent-border);
  }
  .badge.transfer_1 {
    color: var(--warn); background: var(--warn-soft); border-color: var(--warn-border);
  }
  .badge.mastered {
    color: var(--ok); background: var(--ok-soft); border-color: var(--ok-border);
  }
  .badge.bad {
    color: var(--bad); background: var(--bad-soft); border-color: var(--bad-border);
  }

  /* Classroom Resizable & Collapsible Layout */
  .classroom {
    position: relative;
    display: flex;
    flex: 1; min-height: 0; overflow: hidden;
  }
  .classroom.resizing, .classroom.resizing * {
    user-select: none !important;
    cursor: col-resize !important;
  }
  .resize-handle {
    width: 5px; flex-shrink: 0; cursor: col-resize;
    background: transparent; position: relative; z-index: 5;
    transition: background-color 0.15s ease;
  }
  .resize-handle::after {
    content: ''; position: absolute; top: 0; bottom: 0; left: 2px; width: 1px;
    background: var(--border-subtle); transition: background-color 0.15s ease, width 0.15s ease;
  }
  .resize-handle:hover::after, .resize-handle.active::after {
    background: var(--accent); width: 2px; left: 1.5px;
  }

  /* Left Concept Rail */
  .sidebar {
    width: var(--sidebar-w); flex-shrink: 0;
    background: var(--bg-surface);
    display: flex; flex-direction: column; min-height: 0;
    padding: 0.95rem 0.75rem 1.25rem 0.95rem;
    overflow-y: auto; scrollbar-gutter: stable;
    gap: 0.85rem;
  }
  .classroom.hide-sidebar .sidebar,
  .classroom.hide-sidebar .resize-handle[data-resize="sidebar"] {
    display: none;
  }
  .progress-bar {
    height: 5px; background: var(--bg-interactive);
    border-radius: var(--radius-pill); overflow: hidden; margin-top: 0.4rem;
  }
  .progress-fill {
    height: 100%;
    background: linear-gradient(90deg, var(--accent), var(--ok));
    transition: width 0.3s ease;
  }
  .concept-item {
    position: relative;
    display: flex; flex-direction: column; gap: 0.35rem;
    width: 100%; text-align: left;
    padding: 0.68rem 0.78rem;
    border-radius: var(--radius-md);
    background: transparent;
    border: 1px solid transparent;
    margin-bottom: 0.3rem;
  }
  .concept-item:hover {
    background: var(--bg-elevated);
    border-color: var(--border-subtle);
  }
  .concept-item.selected {
    background: var(--accent-soft);
    border-color: var(--accent-border);
  }
  .concept-item.selected::before {
    content: '';
    position: absolute; left: 0; top: 8px; bottom: 8px; width: 3px;
    border-radius: var(--radius-pill); background: var(--accent);
  }
  .concept-item .c-title { font-weight: 600; font-size: 0.84rem; color: var(--text-primary); line-height: 1.38; }
  .concept-item .c-meta { display: flex; gap: 0.32rem; flex-wrap: wrap; align-items: center; }

  /* Center Lesson & Concept Quiz Pane */
  .lesson-pane {
    flex: 1; min-width: 0; min-height: 0;
    padding: 1.4rem 1.65rem 3rem;
    overflow-y: auto; scrollbar-gutter: stable;
  }
  .lesson-inner {
    width: 100%;
    max-width: var(--content-max-w);
    margin: 0 auto;
    transition: max-width 0.18s ease;
  }
  .concept-header {
    display: flex; justify-content: space-between; align-items: flex-start; gap: 1rem;
    flex-wrap: wrap; margin-bottom: 1.15rem; padding-bottom: 0.95rem;
    border-bottom: 1px solid var(--border-subtle);
  }
  .concept-header h2 {
    margin: 0 0 0.4rem; font-size: 1.32rem; font-weight: 700; letter-spacing: -0.015em;
  }
  .subtabs {
    display: inline-flex; gap: 0.25rem; padding: 0.22rem;
    background: var(--bg-surface); border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
  }
  .subtabs button { border-color: transparent; background: transparent; padding: 0.36rem 0.78rem; }
  .subtabs button.active { background: var(--accent); color: var(--text-on-accent); }

  /* Cards & Elevated Editorial Typography */
  .card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    padding: 1.25rem 1.4rem;
    margin-bottom: 1.05rem;
    box-shadow: var(--shadow-card);
  }
  .card h3 {
    margin: 0 0 0.65rem;
    font-size: 0.82rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--accent);
  }
  .card.mental-map-card {
    border-color: var(--accent-border);
    background: linear-gradient(180deg, var(--accent-soft) 0%, var(--bg-surface) 42%);
    padding: 1.4rem 1.55rem;
  }
  .mental-map-heading {
    margin: 0 0 0.8rem;
    font-size: 1.38rem;
    font-weight: 750;
    letter-spacing: -0.02em;
    line-height: 1.25;
    color: var(--text-primary);
    display: flex;
    align-items: center;
    gap: 0.55rem;
  }
  .mental-map-heading::before {
    content: '';
    width: 4px;
    height: 1.25em;
    border-radius: var(--radius-pill);
    background: var(--accent);
    flex-shrink: 0;
  }
  .mental-map-body {
    white-space: pre-wrap;
    font-size: 1.08rem;
    line-height: 1.78;
    font-weight: 500;
    letter-spacing: -0.005em;
    color: var(--text-primary);
  }
  .card.prompt-card {
    border-color: var(--accent-border);
    background: linear-gradient(180deg, var(--accent-soft) 0%, var(--bg-surface) 100%);
  }
  .card.contrast-card {
    border-color: var(--warn-border);
    background: linear-gradient(180deg, var(--warn-soft) 0%, var(--bg-surface) 100%);
  }
  .card.contrast-card h3 { color: var(--warn); }

  /* Code Block Widget + Dracula / Light / Reading / IDE / Monochrome Syntax Highlighting */
  .code-wrap {
    margin: 0.7rem 0;
    border-radius: var(--radius-md);
    border: 1px solid var(--code-border);
    background: var(--code-bg);
    overflow: hidden;
  }
  :root[data-code-theme="dracula"],
  .code-wrap[data-code-theme="dracula"] {
    --code-bg: #282a36;
    --code-head-bg: #21222c;
    --code-border: #44475a;
    --code-fg: #f8f8f2;
    --tok-comment: #6272a4;
    --tok-keyword: #ff79c6;
    --tok-string: #f1fa8c;
    --tok-number: #bd93f9;
    --tok-fn: #50fa7b;
    --tok-type: #8be9fd;
    --tok-attr: #ffb86c;
    --tok-op: #ff79c6;
  }
  :root[data-code-theme="light"],
  .code-wrap[data-code-theme="light"] {
    --code-bg: #f6f8fa;
    --code-head-bg: #eaeef4;
    --code-border: rgba(15, 23, 42, 0.16);
    --code-fg: #1f2328;
    --tok-comment: #6e7781;
    --tok-keyword: #cf222e;
    --tok-string: #0a3069;
    --tok-number: #0550ae;
    --tok-fn: #8250df;
    --tok-type: #116329;
    --tok-attr: #953800;
    --tok-op: #cf222e;
  }
  :root[data-code-theme="sepia"],
  .code-wrap[data-code-theme="sepia"] {
    --code-bg: #f4ecd8;
    --code-head-bg: #e9dec2;
    --code-border: #d5c5a1;
    --code-fg: #433422;
    --tok-comment: #8a785f;
    --tok-keyword: #9e3b24;
    --tok-string: #4b6b3c;
    --tok-number: #8f5902;
    --tok-fn: #6d4522;
    --tok-type: #2c6a6b;
    --tok-attr: #a3521b;
    --tok-op: #8a3a22;
  }
  :root[data-code-theme="readest-paper"],
  .code-wrap[data-code-theme="readest-paper"] {
    --code-bg: #fbf8f1;
    --code-head-bg: #f1ebde;
    --code-border: #e1d8c6;
    --code-fg: #2f2a24;
    --tok-comment: #867c70;
    --tok-keyword: #8c3d2b;
    --tok-string: #3b6e47;
    --tok-number: #785094;
    --tok-fn: #355c7d;
    --tok-type: #2a6f73;
    --tok-attr: #9b5518;
    --tok-op: #7a4433;
  }
  :root[data-code-theme="intellij"],
  .code-wrap[data-code-theme="intellij"] {
    --code-bg: #ffffff;
    --code-head-bg: #f2f2f2;
    --code-border: #d1d1d1;
    --code-fg: #080808;
    --tok-comment: #8c8c8c;
    --tok-keyword: #0033b3;
    --tok-string: #067d17;
    --tok-number: #1750eb;
    --tok-fn: #00627a;
    --tok-type: #267f99;
    --tok-attr: #871094;
    --tok-op: #080808;
  }
  :root[data-code-theme="eclipse"],
  .code-wrap[data-code-theme="eclipse"] {
    --code-bg: #ffffff;
    --code-head-bg: #efefef;
    --code-border: #cccccc;
    --code-fg: #000000;
    --tok-comment: #3f7f5f;
    --tok-keyword: #7f0055;
    --tok-string: #2a00ff;
    --tok-number: #0000c0;
    --tok-fn: #0050a0;
    --tok-type: #005073;
    --tok-attr: #7f007f;
    --tok-op: #000000;
  }
  :root[data-code-theme="mono-dark"],
  .code-wrap[data-code-theme="mono-dark"] {
    --code-bg: #0a0a0a;
    --code-head-bg: #141414;
    --code-border: #2e2e2e;
    --code-fg: #f2f2f2;
    --tok-comment: #7c7c7c;
    --tok-keyword: #ffffff;
    --tok-string: #d6d6d6;
    --tok-number: #e5e5e5;
    --tok-fn: #ffffff;
    --tok-type: #e0e0e0;
    --tok-attr: #cccccc;
    --tok-op: #b8b8b8;
  }
  :root[data-code-theme="mono-light"],
  .code-wrap[data-code-theme="mono-light"] {
    --code-bg: #ffffff;
    --code-head-bg: #f3f3f3;
    --code-border: #d4d4d4;
    --code-fg: #141414;
    --tok-comment: #737373;
    --tok-keyword: #000000;
    --tok-string: #333333;
    --tok-number: #262626;
    --tok-fn: #000000;
    --tok-type: #222222;
    --tok-attr: #404040;
    --tok-op: #525252;
  }
  .code-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    flex-wrap: wrap;
    padding: 0.42rem 0.72rem;
    background: var(--code-head-bg);
    border-bottom: 1px solid var(--code-border);
  }
  .code-controls {
    display: flex;
    align-items: center;
    gap: 0.38rem;
    flex-wrap: wrap;
  }
  .code-select, .code-copy-btn {
    background: var(--code-bg);
    color: var(--code-fg);
    border: 1px solid var(--code-border);
    border-radius: var(--radius-sm);
    padding: 0.2rem 0.48rem;
    font-size: 0.74rem;
    font-family: var(--font-sans);
    line-height: 1.3;
    cursor: pointer;
  }
  .code-select:hover, .code-copy-btn:hover {
    border-color: var(--accent);
  }
  pre.code-block {
    background: var(--code-bg);
    border: none;
    border-radius: 0;
    padding: 0.95rem 1.1rem;
    overflow-x: auto;
    font-size: 0.86rem;
    line-height: 1.6;
    font-family: var(--font-mono);
    color: var(--code-fg);
    margin: 0;
  }
  .tok-comment { color: var(--tok-comment); font-style: italic; }
  .tok-keyword { color: var(--tok-keyword); font-weight: 600; }
  .tok-string { color: var(--tok-string); }
  .tok-number { color: var(--tok-number); }
  .tok-fn { color: var(--tok-fn); }
  .tok-type { color: var(--tok-type); }
  .tok-attr { color: var(--tok-attr); }
  .tok-op { color: var(--tok-op); }
  .prose { white-space: pre-wrap; font-size: 0.95rem; line-height: 1.66; color: var(--text-primary); }
  .qa-prompt {
    white-space: pre-wrap;
    font-size: 1.06rem;
    line-height: 1.72;
    font-weight: 500;
    color: var(--text-primary);
  }
  .card h3.qa-question,
  .qa-question {
    margin: 0.75rem 0 1.1rem;
    font-size: 1.22rem;
    font-weight: 650;
    line-height: 1.52;
    letter-spacing: -0.015em;
    text-transform: none;
    color: var(--text-primary);
    white-space: pre-wrap;
  }

  /* Right Pane: Embedded Antigravity Tutor Chat */
  .chat-pane {
    width: var(--chat-w); flex-shrink: 0;
    background: var(--bg-surface);
    display: flex; flex-direction: column; min-height: 0;
  }
  .classroom.hide-chat .chat-pane,
  .classroom.hide-chat .resize-handle[data-resize="chat"] {
    display: none;
  }
  .drawer-backdrop {
    display: none;
    position: fixed; inset: 0; background: var(--bg-backdrop);
    backdrop-filter: blur(2px); z-index: 35;
  }
  @media (max-width: 1024px) {
    .resize-handle { display: none !important; }
    .sidebar {
      position: fixed; top: var(--header-h); bottom: 0; left: 0;
      width: min(var(--sidebar-w), 86vw);
      z-index: 45; border-right: 1px solid var(--border-default);
      box-shadow: 16px 0 42px rgba(0, 0, 0, 0.55);
    }
    .chat-pane {
      position: fixed; top: var(--header-h); bottom: 0; right: 0;
      width: min(var(--chat-w), 92vw);
      z-index: 45; border-left: 1px solid var(--border-default);
      box-shadow: -16px 0 42px rgba(0, 0, 0, 0.55);
    }
    .classroom:not(.hide-sidebar) .drawer-backdrop,
    .classroom:not(.hide-chat) .drawer-backdrop {
      display: block;
    }
    .lesson-pane { padding: 1.1rem 1rem 2.5rem; }
  }
  .chat-head {
    padding: 0.82rem 1rem;
    border-bottom: 1px solid var(--border-subtle);
    display: flex; justify-content: space-between; align-items: center; gap: 0.5rem;
    background: var(--bg-chat-head);
  }
  .chat-messages {
    flex: 1; overflow-y: auto; scrollbar-gutter: stable;
    padding: 1rem 0.85rem 1rem 1rem;
    display: flex; flex-direction: column; gap: 0.85rem;
  }
  .msg {
    max-width: 95%;
    min-width: 0;
    overflow-wrap: break-word;
    padding: 0.8rem 0.98rem;
    border-radius: var(--radius-lg);
    font-size: 0.95rem; line-height: 1.66;
    border: 1px solid var(--border-subtle);
  }
  .msg .prose { font-size: 0.95rem; line-height: 1.66; }
  .msg-body { min-width: 0; width: 100%; }
  .msg .code-wrap { margin: 0.45rem 0; max-width: 100%; }
  .msg .code-head { padding: 0.32rem 0.55rem; gap: 0.35rem; }
  .msg .code-select, .msg .code-copy-btn { font-size: 0.7rem; padding: 0.16rem 0.4rem; }
  .msg pre.code-block {
    padding: 0.72rem 0.85rem;
    font-size: 0.81rem;
    line-height: 1.56;
    max-width: 100%;
    overflow-x: auto;
  }

  /* Rich XSS-Safe Markdown Formatting (Chat & Formatted Prose) */
  .md-body {
    display: flex;
    flex-direction: column;
    gap: 0.52rem;
    min-width: 0;
    font-size: 0.94rem;
    line-height: 1.65;
    color: var(--text-primary);
  }
  .md-body p { margin: 0; }
  .md-body h1, .md-body h2, .md-body h3, .md-body h4, .md-body h5, .md-body h6 {
    margin: 0.45rem 0 0.08rem;
    font-weight: 700;
    line-height: 1.32;
    letter-spacing: -0.01em;
    color: var(--text-primary);
  }
  .md-body > :first-child { margin-top: 0; }
  .md-body h1 { font-size: 1.14rem; border-bottom: 1px solid var(--border-subtle); padding-bottom: 0.24rem; }
  .md-body h2 { font-size: 1.05rem; border-bottom: 1px solid var(--border-subtle); padding-bottom: 0.18rem; }
  .md-body h3 { font-size: 0.98rem; color: var(--accent); }
  .md-body h4, .md-body h5, .md-body h6 { font-size: 0.92rem; color: var(--text-secondary); }
  .md-body strong { font-weight: 700; color: var(--text-primary); }
  .md-body em { font-style: italic; }
  .md-body del { opacity: 0.72; text-decoration: line-through; }
  .md-code {
    font-family: var(--font-mono);
    font-size: 0.85em;
    padding: 0.13em 0.44em;
    border-radius: 5px;
    background: var(--code-bg);
    border: 1px solid var(--code-border);
    color: var(--code-fg);
    word-break: break-word;
  }
  .md-body ul, .md-body ol {
    margin: 0.12rem 0;
    padding-left: 1.35rem;
    display: flex;
    flex-direction: column;
    gap: 0.28rem;
  }
  .md-body li { margin: 0; }
  .md-body li > ul, .md-body li > ol { margin-top: 0.24rem; }
  .md-task-item {
    list-style: none;
    margin-left: -1.2rem;
    display: flex;
    align-items: baseline;
    gap: 0.42rem;
  }
  .md-task-box {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 0.96rem;
    height: 0.96rem;
    border-radius: 3px;
    border: 1px solid var(--border-strong);
    font-size: 0.68rem;
    flex-shrink: 0;
  }
  .md-task-box.checked {
    background: var(--ok-soft);
    border-color: var(--ok-border);
    color: var(--ok);
    font-weight: 700;
  }
  .md-quote {
    margin: 0.18rem 0;
    padding: 0.45rem 0.78rem;
    border-left: 3px solid var(--accent);
    background: var(--accent-soft);
    border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
    color: var(--text-secondary);
  }
  .md-quote .md-body { gap: 0.35rem; font-size: 0.9rem; color: var(--text-secondary); }
  .md-hr {
    border: none;
    border-top: 1px solid var(--border-default);
    margin: 0.3rem 0;
    width: 100%;
  }
  .md-link {
    color: var(--accent);
    text-decoration: underline;
    text-underline-offset: 2px;
    word-break: break-word;
  }
  .md-link:hover { color: var(--accent-hover); }
  .md-table-wrap {
    width: 100%;
    max-width: 100%;
    overflow-x: auto;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
  }
  .md-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.84rem;
    line-height: 1.45;
  }
  .md-table th, .md-table td {
    padding: 0.4rem 0.6rem;
    border-bottom: 1px solid var(--border-subtle);
    text-align: left;
    vertical-align: top;
  }
  .md-table th {
    background: var(--bg-interactive);
    font-weight: 650;
    color: var(--text-primary);
  }
  .md-table tr:last-child td { border-bottom: none; }
  .msg.user {
    align-self: flex-end;
    background: var(--accent-soft);
    border-color: var(--accent-border);
    border-bottom-right-radius: 4px;
  }
  .msg.tutor {
    align-self: flex-start;
    max-width: 96%;
    background: var(--bg-elevated);
    border-bottom-left-radius: 4px;
  }
  .msg.tutor.streaming {
    border-color: var(--accent-border);
  }
  .stream-placeholder {
    color: var(--text-tertiary);
    font-style: italic;
    font-size: 0.88rem;
  }
  .msg.tutor.streaming .msg-body::after {
    content: '';
    display: inline-block;
    width: 0.45em;
    height: 1em;
    margin-left: 0.2rem;
    vertical-align: -0.14em;
    border-radius: 2px;
    background: var(--accent);
    animation: streamBlink 1s steps(2, start) infinite;
  }
  @keyframes streamBlink {
    0%, 49% { opacity: 0.9; }
    50%, 100% { opacity: 0.15; }
  }
  .msg.system {
    align-self: center;
    background: transparent;
    border-style: dashed;
    border-color: var(--border-default);
    color: var(--text-secondary);
    font-size: 0.8rem; text-align: center;
    padding: 0.65rem 0.9rem;
  }
  .msg-head {
    font-size: 0.71rem; color: var(--text-tertiary);
    margin-bottom: 0.3rem; display: flex; gap: 0.4rem; align-items: center;
  }
  .msg-head strong { color: var(--text-secondary); font-weight: 600; }
  .chat-compose {
    border-top: 1px solid var(--border-subtle);
    padding: 0.8rem 0.95rem 0.9rem;
    background: var(--bg-compose);
    display: flex; flex-direction: column; gap: 0.55rem;
  }
  .chat-tools { display: flex; gap: 0.35rem; flex-wrap: wrap; align-items: center; justify-content: space-between; }
  .chat-input-row { display: flex; gap: 0.5rem; align-items: flex-end; }
  .chat-input-row textarea { flex: 1; min-height: 58px; max-height: 160px; resize: vertical; font-size: 0.94rem; line-height: 1.55; }

  /* Standalone Views (FSRS & Global Quiz) */
  .standalone {
    max-width: var(--content-max-w); width: 100%; margin: 1.5rem auto;
    padding: 0 1.25rem 3rem;
    overflow-y: auto; scrollbar-gutter: stable;
    transition: max-width 0.18s ease;
  }
  .option-btn {
    display: block; width: 100%; text-align: left;
    padding: 0.95rem 1.15rem; margin-bottom: 0.65rem;
    background: var(--bg-elevated); border: 1px solid var(--border-default);
    border-radius: var(--radius-md);
    font-size: 0.97rem; font-weight: 500; line-height: 1.58;
  }
  .option-btn:hover { border-color: var(--accent-border); background: var(--bg-interactive); }
  .option-btn.selected {
    border-color: var(--accent); background: var(--accent-soft);
    box-shadow: inset 0 0 0 1px var(--accent-border);
  }
  .conf-row, .rating-row { display: flex; gap: 0.45rem; flex-wrap: wrap; margin-top: 0.7rem; }
  .conf-btn.selected { background: var(--accent); color: var(--text-on-accent); font-weight: 600; border-color: var(--accent); }
  .feedback {
    margin-top: 1rem; padding: 1.05rem 1.15rem;
    border-radius: var(--radius-md);
    border: 1px solid var(--border-default); background: var(--bg-elevated);
    font-size: 0.96rem; line-height: 1.65;
  }
  .feedback p { margin: 0.45rem 0; }
  .feedback.ok { border-color: var(--ok-border); background: var(--ok-soft); }
  .feedback.bad { border-color: var(--bad-border); background: var(--bad-soft); }
  .feedback.warn { border-color: var(--warn-border); background: var(--warn-soft); }
  #fsrs-front { font-size: 1.32rem; font-weight: 700; line-height: 1.48; letter-spacing: -0.015em; }
  #fsrs-back { font-size: 1.02rem; line-height: 1.68; }
  .toolbar { display: flex; gap: 0.75rem; align-items: center; flex-wrap: wrap; margin-bottom: 1rem; }
</style>
</head>
<body>
<header>
  <div class="brand">
    <h1>my-ai-teacher</h1>
    <span id="brand-pill" class="pill">Sala de Aula + Antigravity MCP</span>
  </div>
  <nav>
    <select id="global-topic" onchange="onTopicChange()"></select>
    <button id="nav-classroom" class="active" onclick="showMainView('classroom')">Sala de Aula</button>
    <button id="nav-quiz" onclick="showMainView('quiz')">Trilha B: Quiz</button>
    <button id="nav-fsrs" onclick="showMainView('fsrs')"><span id="nav-fsrs-label">Trilha A: FSRS</span> (<span id="nav-due-count">0</span>)</button>
    <span class="nav-sep"></span>
    <div class="panel-toggles">
      <button id="btn-toggle-sidebar" class="sm toggle-on" onclick="togglePanel('sidebar')" title="Mostrar/ocultar Mapa de Conceitos (Alt+1)">Mapa</button>
      <button id="btn-toggle-chat" class="sm toggle-on" onclick="togglePanel('chat')" title="Mostrar/ocultar Chat do Tutor (Alt+2)">Tutor</button>
      <button id="btn-toggle-focus" class="sm ghost" onclick="toggleFocusMode()" title="Esconder laterais e centralizar só a Aula/Quiz (Alt+F)">Foco</button>
      <button id="btn-lang-toggle" class="sm ghost" onclick="toggleAppLang()" title="Idioma do app (PT-BR / EN)">PT-BR</button>
      <button id="btn-theme-toggle" class="sm ghost" onclick="toggleTheme()" title="Alternar entre tema claro e escuro (detecta o tema do sistema automaticamente)">☾ Escuro</button>
      <button id="btn-layout-menu" class="sm ghost" onclick="toggleLayoutPopover()" title="Ajustar largura máxima da tela, sidebar e chat">Layout ⚙</button>
    </div>
  </nav>
</header>

<!-- FLOATING SELECTION HOVER DIALOG -->
<div id="selection-popover" class="selection-popover hidden" role="dialog" aria-label="Explicar trecho selecionado">
  <button id="btn-selection-ask" class="primary" type="button" onmousedown="event.preventDefault()" onclick="fillSelectionIntoTutor()">✦ Explicar no Tutor</button>
</div>

<!-- FLOATING LAYOUT CONTROLS POPOVER -->
<div id="layout-popover" class="layout-popover hidden">
  <div class="lp-head">
    <strong id="lp-title" style="font-size:0.88rem;">Layout &amp; Larguras</strong>
    <button class="icon-close" onclick="toggleLayoutPopover(false)" title="Fechar (Esc)">✕</button>
  </div>
  <div class="lp-group">
    <div class="lp-label"><span id="lp-content-label">Largura do conteúdo (max-width)</span><span id="lp-width-val">920px</span></div>
    <div class="lp-presets" id="lp-width-presets">
      <button data-w="760px" onclick="setContentWidth('760px')">760</button>
      <button data-w="920px" onclick="setContentWidth('920px')">920</button>
      <button data-w="1180px" onclick="setContentWidth('1180px')">1180</button>
      <button data-w="1440px" onclick="setContentWidth('1440px')">1440</button>
      <button data-w="100%" onclick="setContentWidth('100%')">100%</button>
    </div>
  </div>
  <div class="lp-group">
    <div class="lp-label"><span id="lp-sidebar-label">Sidebar esquerda (Mapa)</span><span id="lp-sidebar-val">280px</span></div>
    <input id="lp-sidebar-range" type="range" min="200" max="460" step="10" value="280" oninput="setSidebarWidth(this.value)" />
  </div>
  <div class="lp-group">
    <div class="lp-label"><span id="lp-chat-label">Painel direito (Tutor)</span><span id="lp-chat-val">390px</span></div>
    <input id="lp-chat-range" type="range" min="280" max="680" step="10" value="390" oninput="setChatWidth(this.value)" />
  </div>
  <div class="lp-actions">
    <button id="lp-quiz-only" class="sm primary" onclick="enterQuizOnlyMode()">Só o Quiz no meio</button>
    <button id="lp-show-all" class="sm" onclick="showAllPanels()">Mostrar tudo</button>
    <button id="lp-reset" class="sm ghost" onclick="resetLayout()">Resetar</button>
  </div>
  <div id="lp-tip" class="muted" style="font-size:0.74rem;">Dica: no desktop você também pode arrastar as divisórias entre os painéis. Atalhos: Alt+1, Alt+2, Alt+F.</div>
</div>

<!-- MAIN VIEW 1: INTERACTIVE WEB CLASSROOM -->
<div id="view-classroom" class="classroom">
  <div class="drawer-backdrop" onclick="closeMobileDrawers()"></div>

  <aside class="sidebar">
    <div>
      <div style="display:flex; justify-content:space-between; align-items:center; gap:0.4rem;">
        <strong id="sidebar-heading" style="font-size:0.9rem;">Mapa de Conceitos</strong>
        <div style="display:flex; align-items:center; gap:0.35rem;">
          <span class="muted" id="sidebar-progress">0/0</span>
          <button class="icon-close" onclick="togglePanel('sidebar', false)" title="Esconder Mapa">✕</button>
        </div>
      </div>
      <div class="progress-bar"><div class="progress-fill" id="sidebar-progress-fill" style="width:0%"></div></div>
      <div id="sidebar-hint" class="muted" style="margin-top:0.35rem; font-size:0.78rem;">Clique em qualquer conceito para abrir a aula, quiz e tutor.</div>
    </div>
    <div id="sidebar-retests" class="hidden card" style="padding:0.7rem; margin:0; border-color: rgba(240,90,101,0.5);"></div>
    <div id="sidebar-concepts"></div>
  </aside>

  <div class="resize-handle" data-resize="sidebar" title="Arraste para redimensionar o Mapa"></div>

  <section class="lesson-pane">
    <div class="lesson-inner">
    <div id="classroom-empty" class="card hidden">
      <h3 id="empty-topic-heading">Nenhum tópico encontrado</h3>
      <p id="empty-topic-body" class="muted">Peça ao seu agente Antigravity para criar um tópico com <code>my-ai-teacher init-topic</code> (Fase 0) e recarregue esta página.</p>
    </div>

    <div id="classroom-content" class="hidden">
      <div class="concept-header">
        <div>
          <h2 id="concept-title"></h2>
          <div style="display:flex; gap:0.45rem; flex-wrap:wrap; align-items:center;" id="concept-badges"></div>
        </div>
        <div class="subtabs">
          <button id="subtab-lesson" class="active" onclick="showConceptSubtab('lesson')">1. Aula</button>
          <button id="subtab-quiz" onclick="showConceptSubtab('quiz')">2. Quiz (<span id="concept-quiz-count">0</span>)</button>
        </div>
      </div>

      <!-- SUBTAB: STRUCTURED LESSON -->
      <div id="concept-lesson-view">
        <div id="lesson-missing" class="card hidden">
          <h3 id="lesson-missing-heading">Aula ainda não gerada para este conceito</h3>
          <p id="lesson-missing-body" class="muted">Clique abaixo para o Tutor Antigravity gerar a aula estruturada (Mapa Mental + Exemplo Resolvido + Pergunta de Autoexplicação + questões de Quiz) e salvar direto no SQLite.</p>
          <button id="btn-generate-lesson" class="primary" onclick="generateLesson()">Gerar Aula com Tutor Antigravity</button>
          <div id="generate-status" class="muted" style="margin-top:0.6rem;"></div>
        </div>

        <div id="lesson-body" class="hidden">
          <div class="card mental-map-card">
            <h2 id="lesson-mental-map-heading" class="mental-map-heading">Mapa Mental</h2>
            <div id="lesson-mental-map" class="mental-map-body"></div>
          </div>

          <div class="card">
            <h3 id="lesson-example-title">Exemplo Resolvido</h3>
            <div id="lesson-example-code-slot" class="hidden"></div>
            <div id="lesson-example-walkthrough" class="prose" style="margin-top:0.75rem;"></div>
          </div>

          <div id="lesson-contrast-card" class="card contrast-card hidden">
            <h3 id="lesson-contrast-heading">Contraste (Par Confundível)</h3>
            <div id="lesson-contrast" class="prose"></div>
          </div>

          <div id="lesson-self-explain-faded" class="card hidden" style="border-color: var(--ok-border); background: var(--ok-soft);">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:0.6rem; flex-wrap:wrap;">
              <div>
                <strong id="lesson-self-explain-faded-title" style="font-size:0.9rem;">Autoexplicação concluída (fade-out aplicado)</strong>
                <div id="lesson-self-explain-faded-note" class="muted" style="font-size:0.8rem;">2+ acertos seguidos — prompt ocultado automaticamente para evitar Expertise Reversal. Avance para transferência ou quiz.</div>
              </div>
              <div style="display:flex; gap:0.4rem; flex-wrap:wrap;">
                <button id="btn-faded-show-prompt" class="sm ghost" onclick="revealFadedSelfExplain()">Mostrar mesmo assim</button>
                <button id="btn-faded-go-quiz" class="sm primary" onclick="showConceptSubtab('quiz')">Ir para o Quiz do Conceito</button>
              </div>
            </div>
          </div>

          <div id="lesson-self-explain-card" class="card prompt-card">
            <h3 id="lesson-self-explain-heading">Checagem de Autoexplicação</h3>
            <div id="lesson-self-explain" class="qa-prompt"></div>
            <div style="margin-top:0.85rem; display:flex; gap:0.5rem; flex-wrap:wrap;">
              <button id="btn-answer-in-tutor" class="primary sm" onclick="focusChatFor('self_explain')">Responder no Tutor ao lado →</button>
              <button id="btn-go-concept-quiz" class="sm" onclick="showConceptSubtab('quiz')">Ir para o Quiz do Conceito</button>
            </div>
          </div>

          <div id="lesson-practice-card" class="card hidden">
            <h3 id="lesson-practice-heading">Exercício Prático (Transferência)</h3>
            <div id="lesson-practice" class="qa-prompt"></div>
            <div style="margin-top:0.75rem;">
              <button id="btn-submit-practice" class="sm" onclick="focusChatFor('practice')">Enviar solução no Tutor →</button>
            </div>
          </div>
        </div>
      </div>

      <!-- SUBTAB: CONCEPT-SCOPED TRACK B QUIZ -->
      <div id="concept-quiz-view" class="hidden">
        <div class="card">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:0.5rem; flex-wrap:wrap;">
            <div class="muted" id="cquiz-meta">Carregando questões...</div>
            <button id="cquiz-focus-btn" class="sm ghost" onclick="toggleFocusMode()" title="Esconder laterais e focar só no Quiz">Modo Foco</button>
          </div>
          <h3 id="cquiz-question" class="qa-question"></h3>
          <div id="cquiz-options"></div>
          <div id="cquiz-conf-wrap" class="hidden">
            <div id="cquiz-conf-prompt" class="muted" style="margin-top:0.7rem;">Sua confiança ANTES do gabarito:</div>
            <div class="conf-row">
              <button class="conf-btn" data-scope="cquiz" data-conf="guess" onclick="pickQuizConf('cquiz','guess')">Chute</button>
              <button class="conf-btn" data-scope="cquiz" data-conf="unsure" onclick="pickQuizConf('cquiz','unsure')">Dúvida</button>
              <button class="conf-btn" data-scope="cquiz" data-conf="sure" onclick="pickQuizConf('cquiz','sure')">Certeza</button>
            </div>
            <div style="margin-top:0.8rem;">
              <button id="cquiz-submit" class="primary" onclick="submitQuiz('cquiz')" disabled>Confirmar Resposta</button>
            </div>
          </div>
          <div id="cquiz-feedback" class="feedback hidden"></div>
          <div id="cquiz-next-wrap" class="hidden" style="margin-top:0.8rem;">
            <button id="cquiz-next-btn" class="primary" onclick="nextQuiz('cquiz')">Próxima Questão</button>
          </div>
        </div>
      </div>
    </div>
    </div>
  </section>

  <div class="resize-handle" data-resize="chat" title="Arraste para redimensionar o Chat do Tutor"></div>

  <!-- RIGHT PANE: EMBEDDED ANTIGRAVITY TUTOR CHAT -->
  <aside class="chat-pane">
    <div class="chat-head">
      <div>
        <strong id="chat-head-title" style="font-size:0.92rem;">Tutor Antigravity</strong>
        <div class="muted" id="chat-session-meta" style="font-size:0.74rem;">Conectado via MCP local</div>
      </div>
      <div style="display:flex; align-items:center; gap:0.35rem;">
        <span class="badge mapped" id="chat-status-badge">Pronto</span>
        <button class="icon-close" onclick="togglePanel('chat', false)" title="Esconder Tutor">✕</button>
      </div>
    </div>
    <div id="chat-messages" class="chat-messages"></div>
    <div class="chat-compose">
      <div class="chat-tools">
        <div style="display:flex; gap:0.3rem; align-items:center; flex-wrap:wrap;">
          <span id="chat-conf-label" class="muted" style="font-size:0.75rem;">Confiança:</span>
          <button class="sm conf-btn" data-scope="chat" data-conf="guess" onclick="toggleChatConf('guess')">Chute</button>
          <button class="sm conf-btn" data-scope="chat" data-conf="unsure" onclick="toggleChatConf('unsure')">Dúvida</button>
          <button class="sm conf-btn" data-scope="chat" data-conf="sure" onclick="toggleChatConf('sure')">Certeza</button>
        </div>
        <button class="sm ghost" onclick="sendQuickExample()" title="Pedir um exemplo resolvido novo">/example</button>
      </div>
      <div class="chat-input-row">
        <textarea id="chat-input" placeholder="Responda a pergunta da aula ou tire uma dúvida com o tutor... (Enter envia, Shift+Enter quebra linha)"></textarea>
        <button id="chat-send" class="primary" onclick="sendChatMessage()">Enviar</button>
      </div>
    </div>
  </aside>
</div>

<!-- MAIN VIEW 2: GLOBAL / INTERLEAVED TRACK B QUIZ -->
<div id="view-quiz" class="standalone hidden">
  <div class="toolbar">
    <strong id="gquiz-heading" style="font-size:1.05rem;">Trilha B — Quiz Refutacional</strong>
    <label class="muted"><input type="checkbox" id="gquiz-interleaved" onchange="loadGlobalQuiz()" /> <span id="gquiz-interleaved-label">Modo Intercalado (só temas confundíveis já vistos)</span></label>
  </div>
  <div class="card">
    <div class="muted" id="gquiz-meta">Carregando questões...</div>
    <h3 id="gquiz-question" class="qa-question"></h3>
    <div id="gquiz-options"></div>
    <div id="gquiz-conf-wrap" class="hidden">
      <div id="gquiz-conf-prompt" class="muted" style="margin-top:0.7rem;">Qual sua confiança ANTES de ver o gabarito?</div>
      <div class="conf-row">
        <button class="conf-btn" data-scope="gquiz" data-conf="guess" onclick="pickQuizConf('gquiz','guess')">Chute</button>
        <button class="conf-btn" data-scope="gquiz" data-conf="unsure" onclick="pickQuizConf('gquiz','unsure')">Dúvida</button>
        <button class="conf-btn" data-scope="gquiz" data-conf="sure" onclick="pickQuizConf('gquiz','sure')">Certeza</button>
      </div>
      <div style="margin-top:0.8rem;">
        <button id="gquiz-submit" class="primary" onclick="submitQuiz('gquiz')" disabled>Confirmar Resposta</button>
      </div>
    </div>
    <div id="gquiz-feedback" class="feedback hidden"></div>
    <div id="gquiz-next-wrap" class="hidden" style="margin-top:0.8rem;">
      <button id="gquiz-next-btn" class="primary" onclick="nextQuiz('gquiz')">Próxima Questão</button>
    </div>
  </div>
</div>

<!-- MAIN VIEW 3: TRACK A FSRS -->
<div id="view-fsrs" class="standalone hidden">
  <div class="card">
    <div class="muted" id="fsrs-meta">Carregando fila FSRS (Trilha A)...</div>
    <h2 id="fsrs-front" style="margin-top:0.6rem;"></h2>
    <div id="fsrs-back-wrap" class="hidden feedback">
      <div id="fsrs-expected-label" class="muted">Resposta esperada:</div>
      <div id="fsrs-back" style="margin-top:0.35rem; white-space:pre-wrap;"></div>
    </div>
    <div style="margin-top:1rem;">
      <button id="fsrs-reveal" class="primary" onclick="revealCard()">Mostrar Resposta</button>
    </div>
    <div id="fsrs-ratings" class="rating-row hidden">
      <button id="fsrs-rate-1" onclick="rateCard(1)">1 · Errei (Again)</button>
      <button id="fsrs-rate-2" onclick="rateCard(2)">2 · Difícil (Hard)</button>
      <button id="fsrs-rate-3" class="primary" onclick="rateCard(3)">3 · Bom (Good)</button>
      <button id="fsrs-rate-4" onclick="rateCard(4)">4 · Fácil (Easy)</button>
    </div>
  </div>
</div>

<script>
const STAGE_LABELS = {
  unseen: 'Novo',
  mapped: 'Em estudo',
  guided: 'Guiado',
  transfer_1: 'Transferência',
  mastered: 'Dominado'
};

let statusData = null;
let currentTopic = null;
let currentConcept = null;
let currentDetail = null;
let chatConfidence = '';
let chatSending = false;
let dueQueue = [];

const quizState = {
  cquiz: { queue: [], idx: 0, opt: null, conf: null },
  gquiz: { queue: [], idx: 0, opt: null, conf: null }
};

function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text !== undefined && text !== null) node.textContent = String(text);
  if (cls) node.className = cls;
  return node;
}

// ---- Zero-Dependency XSS-Safe Syntax Highlighter (Dracula / Light / Mono) ----
const CODE_THEME_KEY = 'my_ai_teacher_code_theme_v1';
const VALID_CODE_THEMES = ['auto', 'dracula', 'light', 'sepia', 'readest-paper', 'intellij', 'eclipse', 'mono-dark', 'mono-light'];
let codeThemePref = 'auto';
try {
  const savedCt = localStorage.getItem(CODE_THEME_KEY);
  if (VALID_CODE_THEMES.includes(savedCt)) codeThemePref = savedCt;
} catch (_) {}

const LANG_OPTIONS = [
  ['auto', 'Auto'],
  ['tsx', 'TSX / JS'],
  ['python', 'Python'],
  ['sql', 'SQL'],
  ['html', 'HTML / CSS'],
  ['json', 'JSON'],
  ['bash', 'Bash'],
  ['plain', 'Texto puro']
];

const CODE_THEME_OPTIONS = [
  ['auto', 'Auto (Tema)'],
  ['dracula', 'Dracula'],
  ['light', 'Claro (GitHub)'],
  ['sepia', 'Readest Sépia'],
  ['readest-paper', 'Readest Papel'],
  ['intellij', 'IntelliJ Light'],
  ['eclipse', 'Eclipse Classic'],
  ['mono-dark', 'P&B Escuro'],
  ['mono-light', 'P&B Claro']
];

const LANG_KEYWORDS = {
  tsx: new Set([
    'import','export','default','from','as','async','await','function','return','const','let','var',
    'if','else','for','while','do','switch','case','break','continue','try','catch','finally','throw',
    'new','typeof','instanceof','in','of','type','interface','extends','implements','class','readonly',
    'public','private','protected','static','yield','delete','void'
  ]),
  python: new Set([
    'import','from','as','def','class','return','if','elif','else','for','while','in','not','and','or',
    'try','except','finally','raise','with','yield','async','await','pass','break','continue','lambda',
    'global','nonlocal','assert','del','is'
  ]),
  sql: new Set([
    'select','from','where','join','left','right','inner','outer','on','as','insert','into','values',
    'update','set','delete','create','table','index','drop','alter','order','by','group','having',
    'limit','offset','distinct','and','or','not','in','is','null','case','when','then','else','end',
    'with','union','all','primary','key','references','constraint','check','unique','default'
  ]),
  bash: new Set([
    'if','then','else','elif','fi','for','in','do','done','while','case','esac','function','local',
    'export','return','exit','echo','cd','set','unset','source'
  ]),
  html: new Set([
    'display','flex','grid','color','background','border','padding','margin','position','font','width',
    'height','var','media','import','root','important'
  ]),
  json: new Set([]),
  plain: new Set([])
};

const LANG_TYPES = new Set([
  'string','number','boolean','any','unknown','never','object','Promise','ReactNode','Record',
  'Partial','Pick','Omit','Array','Map','Set','NextConfig','NextResponse','Request','Response','FormData'
]);

const LANG_CONSTS = new Set(['true','false','null','undefined','NaN','Infinity','True','False','None']);

function normalizeLangHint(hint) {
  const h = String(hint || '').trim().toLowerCase();
  if (!h) return 'auto';
  if (['ts','tsx','js','jsx','mjs','cjs','typescript','javascript'].includes(h)) return 'tsx';
  if (['py','python','python3'].includes(h)) return 'python';
  if (['sql','sqlite','postgres','postgresql','mysql'].includes(h)) return 'sql';
  if (['html','xml','css','scss','sass','svg'].includes(h)) return 'html';
  if (['json','jsonc','json5'].includes(h)) return 'json';
  if (['sh','bash','zsh','shell','console','terminal'].includes(h)) return 'bash';
  if (['text','txt','plain','md','markdown','diff','yaml','yml'].includes(h)) return 'plain';
  return 'auto';
}

function detectCodeLang(code) {
  const s = String(code || '');
  if (/['"]use (client|server|cache)['"]|export\s+(default|async|function|const)|import\s+\{|useState\(|=>/.test(s)) return 'tsx';
  if (/^\s*(def |class |from \w+ import |import \w+$)/m.test(s) && /:\s*$/m.test(s)) return 'python';
  if (/^\s*(SELECT|INSERT|UPDATE|DELETE|CREATE TABLE|WITH)\b/im.test(s)) return 'sql';
  if (/^\s*[\{\[]/.test(s) && /"[^"]+"\s*:/.test(s)) return 'json';
  if (/^\s*(#!\/|export |curl |npm |pnpm |npx |my-ai-teacher |git )/m.test(s)) return 'bash';
  if (/<[a-z][\w-]*[\s>]/i.test(s)) return 'html';
  return 'tsx';
}

function tokenizeCode(code, lang) {
  if (lang === 'plain') return [{ type: '', text: code }];
  const kw = LANG_KEYWORDS[lang] || LANG_KEYWORDS.tsx;
  const tokens = [];
  let plainBuf = '';
  const flushPlain = () => {
    if (plainBuf) { tokens.push({ type: '', text: plainBuf }); plainBuf = ''; }
  };
  const pushTok = (type, text) => {
    flushPlain();
    tokens.push({ type, text });
  };

  let i = 0;
  const n = code.length;
  while (i < n) {
    const ch = code[i];
    const next = code[i + 1] || '';

    // Comments
    if ((lang === 'tsx' || lang === 'html' || lang === 'json') && ch === '/' && next === '/') {
      let j = i + 2;
      while (j < n && code[j] !== '\n') j++;
      pushTok('tok-comment', code.slice(i, j));
      i = j; continue;
    }
    if ((lang === 'tsx' || lang === 'sql' || lang === 'html') && ch === '/' && next === '*') {
      let j = code.indexOf('*/', i + 2);
      j = j === -1 ? n : j + 2;
      pushTok('tok-comment', code.slice(i, j));
      i = j; continue;
    }
    if ((lang === 'python' || lang === 'bash') && ch === '#') {
      let j = i + 1;
      while (j < n && code[j] !== '\n') j++;
      pushTok('tok-comment', code.slice(i, j));
      i = j; continue;
    }
    if (lang === 'sql' && ch === '-' && next === '-') {
      let j = i + 2;
      while (j < n && code[j] !== '\n') j++;
      pushTok('tok-comment', code.slice(i, j));
      i = j; continue;
    }
    if (lang === 'html' && code.startsWith('<!--', i)) {
      let j = code.indexOf('-->', i + 4);
      j = j === -1 ? n : j + 3;
      pushTok('tok-comment', code.slice(i, j));
      i = j; continue;
    }

    // Strings
    if (ch === '"' || ch === "'" || ch === '`') {
      let j = i + 1;
      while (j < n) {
        if (code[j] === '\\' && j + 1 < n) { j += 2; continue; }
        if (code[j] === ch) { j++; break; }
        if (ch !== '`' && code[j] === '\n') break;
        j++;
      }
      const strText = code.slice(i, j);
      if (lang === 'json' && code.slice(j).match(/^\s*:/)) {
        pushTok('tok-attr', strText);
      } else {
        pushTok('tok-string', strText);
      }
      i = j; continue;
    }

    // JSX / HTML tag names (<Tag or </Tag)
    if ((lang === 'tsx' || lang === 'html') && ch === '<') {
      const m = code.slice(i).match(/^<\/?([A-Za-z][A-Za-z0-9_.-]*)/);
      if (m) {
        const prefix = m[0].startsWith('</') ? '</' : '<';
        plainBuf += prefix;
        pushTok('tok-type', m[1]);
        i += m[0].length;
        continue;
      }
    }

    // Numbers
    if (/[0-9]/.test(ch) && (i === 0 || !/[A-Za-z0-9_$]/.test(code[i - 1]))) {
      let j = i + 1;
      while (j < n && /[0-9._xXa-fA-F]/.test(code[j])) j++;
      pushTok('tok-number', code.slice(i, j));
      i = j; continue;
    }

    // Identifiers, keywords, types, functions, attributes
    if (/[A-Za-z_$]/.test(ch)) {
      let j = i + 1;
      while (j < n && /[A-Za-z0-9_$]/.test(code[j])) j++;
      const word = code.slice(i, j);
      const cmp = lang === 'sql' ? word.toLowerCase() : word;
      const after = code.slice(j);
      if (kw.has(cmp)) {
        pushTok('tok-keyword', word);
      } else if (LANG_CONSTS.has(word)) {
        pushTok('tok-number', word);
      } else if (/^\s*\(/.test(after)) {
        pushTok('tok-fn', word);
      } else if (LANG_TYPES.has(word) || (/^[A-Z][A-Za-z0-9_]*$/.test(word) && word.length > 1)) {
        pushTok('tok-type', word);
      } else if (/^=[^=]/.test(after)) {
        pushTok('tok-attr', word);
      } else {
        plainBuf += word;
      }
      i = j; continue;
    }

    // Multi-char operators
    const opMatch = code.slice(i).match(/^(===|!==|=>|&&|\|\||<=|>=|==|!=|->|::)/);
    if (opMatch) {
      pushTok('tok-op', opMatch[0]);
      i += opMatch[0].length; continue;
    }

    plainBuf += ch;
    i++;
  }
  flushPlain();
  return tokens;
}

function renderHighlightedCode(codeNode, rawCode, selectedLang) {
  const effectiveLang = selectedLang === 'auto' ? detectCodeLang(rawCode) : selectedLang;
  const tokens = tokenizeCode(rawCode, effectiveLang);
  codeNode.textContent = '';
  const frag = document.createDocumentFragment();
  for (const tok of tokens) {
    if (tok.type) {
      frag.appendChild(el('span', tok.text, tok.type));
    } else {
      frag.appendChild(document.createTextNode(tok.text));
    }
  }
  codeNode.appendChild(frag);
  return effectiveLang;
}

function syncAllCodeThemes() {
  if (document.documentElement) {
    document.documentElement.dataset.codeTheme = codeThemePref;
  }
  document.querySelectorAll('.code-wrap').forEach(w => {
    w.dataset.codeTheme = codeThemePref;
    const sel = w.querySelector('.code-theme-select');
    if (sel) sel.value = codeThemePref;
  });
}

function buildCodeWidget(rawCode, hintLang = 'auto') {
  const normHint = normalizeLangHint(hintLang);
  let activeLang = normHint;
  const wrap = el('div', null, 'code-wrap');
  wrap.dataset.codeTheme = codeThemePref;

  const head = el('div', null, 'code-head');
  const left = el('div', null, 'code-controls');
  const right = el('div', null, 'code-controls');

  const langSel = el('select', null, 'code-select');
  langSel.title = 'Escolher linguagem para syntax highlight';
  const detected = detectCodeLang(rawCode);
  for (const [val, label] of LANG_OPTIONS) {
    const opt = el('option', val === 'auto' ? ('Auto (' + detected.toUpperCase() + ')') : label);
    opt.value = val;
    langSel.appendChild(opt);
  }
  langSel.value = activeLang;

  const themeSel = el('select', null, 'code-select code-theme-select');
  themeSel.title = 'Tema do bloco de código (Auto acompanha o tema Claro/Escuro da tela)';
  const autoThemeLabel = (typeof t === 'function' && t('codeAutoTheme')) ? t('codeAutoTheme') : 'Auto (Tema)';
  for (const [val, label] of CODE_THEME_OPTIONS) {
    const opt = el('option', val === 'auto' ? autoThemeLabel : label);
    opt.value = val;
    themeSel.appendChild(opt);
  }
  themeSel.value = codeThemePref;

  const copyLabel = (typeof t === 'function' && t('copy')) ? t('copy') : 'Copiar';
  const copiedLabel = (typeof t === 'function' && t('copied')) ? t('copied') : 'Copiado ✓';
  const copyBtn = el('button', copyLabel, 'code-copy-btn');
  copyBtn.type = 'button';

  const pre = el('pre', null, 'code-block');
  const codeNode = document.createElement('code');
  pre.appendChild(codeNode);
  renderHighlightedCode(codeNode, rawCode, activeLang);

  langSel.onchange = () => {
    activeLang = langSel.value;
    renderHighlightedCode(codeNode, rawCode, activeLang);
  };
  themeSel.onchange = () => {
    codeThemePref = themeSel.value;
    try { localStorage.setItem(CODE_THEME_KEY, codeThemePref); } catch (_) {}
    syncAllCodeThemes();
  };
  copyBtn.onclick = async () => {
    try {
      await navigator.clipboard.writeText(rawCode);
      copyBtn.textContent = copiedLabel;
      setTimeout(() => { copyBtn.textContent = copyLabel; }, 1400);
    } catch (_) {
      copyBtn.textContent = 'Error';
    }
  };

  left.appendChild(langSel);
  right.appendChild(themeSel);
  right.appendChild(copyBtn);
  head.appendChild(left);
  head.appendChild(right);
  wrap.appendChild(head);
  wrap.appendChild(pre);
  return wrap;
}

// ---- Zero-Dependency XSS-Safe Markdown + Code Block Renderer ----
function isSafeHref(rawUrl) {
  const u = String(rawUrl || '').trim();
  return /^https?:\/\/[^\s]+$/i.test(u) || /^#[A-Za-z0-9._~:/?#[\]@!$&'()*+,;=%-]+$/.test(u);
}

function appendInlineMarkdown(parent, text, depth = 0) {
  const s = String(text || '');
  if (depth > 6) {
    parent.appendChild(document.createTextNode(s));
    return;
  }

  const n = s.length;
  let i = 0;
  let plain = '';
  const flushPlain = () => {
    if (plain) {
      parent.appendChild(document.createTextNode(plain));
      plain = '';
    }
  };

  while (i < n) {
    const ch = s[i];

    // Backslash escape for punctuation
    if (ch === '\\' && i + 1 < n && /[`*_{}[\]()#+\-.!~|\\]/.test(s[i + 1])) {
      plain += s[i + 1];
      i += 2;
      continue;
    }

    // Inline code span (`code` or ``code with ` inside``)
    if (ch === '`') {
      let tickLen = 1;
      while (i + tickLen < n && s[i + tickLen] === '`') tickLen++;
      const delim = '`'.repeat(tickLen);
      let searchPos = i + tickLen;
      let closeIdx = -1;
      while (searchPos < n) {
        const idx = s.indexOf(delim, searchPos);
        if (idx === -1) break;
        const beforeOk = idx === 0 || s[idx - 1] !== '`';
        const afterOk = idx + tickLen >= n || s[idx + tickLen] !== '`';
        if (beforeOk && afterOk) {
          closeIdx = idx;
          break;
        }
        searchPos = idx + 1;
      }
      if (closeIdx !== -1) {
        let codeVal = s.slice(i + tickLen, closeIdx);
        if (codeVal.length >= 2 && codeVal.startsWith(' ') && codeVal.endsWith(' ') && codeVal.trim().length > 0) {
          codeVal = codeVal.slice(1, -1);
        }
        flushPlain();
        const codeEl = el('code', null, 'md-code');
        renderHighlightedCode(codeEl, codeVal, 'auto');
        parent.appendChild(codeEl);
        i = closeIdx + tickLen;
        continue;
      }
      plain += delim;
      i += tickLen;
      continue;
    }

    // Safe Markdown links: [label](url)
    if (ch === '[') {
      const rest = s.slice(i);
      const m = rest.match(/^\[((?:[^\]\\`]|\\.|`[^`]*`)+)\]\(([^)\s]+)\)/);
      if (m) {
        const label = m[1];
        const href = m[2];
        if (isSafeHref(href)) {
          flushPlain();
          const a = document.createElement('a');
          a.className = 'md-link';
          a.href = href;
          if (/^https?:\/\//i.test(href)) {
            a.target = '_blank';
            a.rel = 'noopener noreferrer';
          }
          appendInlineMarkdown(a, label, depth + 1);
          parent.appendChild(a);
          i += m[0].length;
          continue;
        }
      }
    }

    // Bold + Italic (***text*** or ___text___)
    if ((s.startsWith('***', i) || s.startsWith('___', i)) && i + 3 < n && !/\s/.test(s[i + 3])) {
      const delim = s.slice(i, i + 3);
      const boundaryOk = delim === '***' || i === 0 || !/[A-Za-z0-9]/.test(s[i - 1]);
      if (boundaryOk) {
        const closeIdx = s.indexOf(delim, i + 3);
        const endOk = closeIdx !== -1
          && !/\s/.test(s[closeIdx - 1])
          && (delim === '***' || closeIdx + 3 >= n || !/[A-Za-z0-9]/.test(s[closeIdx + 3]));
        if (endOk) {
          flushPlain();
          const strong = document.createElement('strong');
          const em = document.createElement('em');
          appendInlineMarkdown(em, s.slice(i + 3, closeIdx), depth + 1);
          strong.appendChild(em);
          parent.appendChild(strong);
          i = closeIdx + 3;
          continue;
        }
      }
    }

    // Bold (**text** or __text__)
    if ((s.startsWith('**', i) || s.startsWith('__', i)) && i + 2 < n && !/\s/.test(s[i + 2])) {
      const delim = s.slice(i, i + 2);
      const boundaryOk = delim === '**' || i === 0 || !/[A-Za-z0-9]/.test(s[i - 1]);
      if (boundaryOk) {
        const closeIdx = s.indexOf(delim, i + 2);
        const endOk = closeIdx !== -1
          && !/\s/.test(s[closeIdx - 1])
          && (delim === '**' || closeIdx + 2 >= n || !/[A-Za-z0-9]/.test(s[closeIdx + 2]));
        if (endOk) {
          flushPlain();
          const strong = document.createElement('strong');
          appendInlineMarkdown(strong, s.slice(i + 2, closeIdx), depth + 1);
          parent.appendChild(strong);
          i = closeIdx + 2;
          continue;
        }
      }
    }

    // Strikethrough (~~text~~)
    if (s.startsWith('~~', i) && i + 2 < n && !/\s/.test(s[i + 2])) {
      const closeIdx = s.indexOf('~~', i + 2);
      if (closeIdx !== -1 && !/\s/.test(s[closeIdx - 1])) {
        flushPlain();
        const del = document.createElement('del');
        appendInlineMarkdown(del, s.slice(i + 2, closeIdx), depth + 1);
        parent.appendChild(del);
        i = closeIdx + 2;
        continue;
      }
    }

    // Italic (*text* or _text_) — word-boundary protected for _ so snake_case stays intact
    if ((ch === '*' || ch === '_') && i + 1 < n && s[i + 1] !== ch && !/\s/.test(s[i + 1])) {
      const boundaryOk = ch === '*' || i === 0 || !/[A-Za-z0-9]/.test(s[i - 1]);
      if (boundaryOk) {
        let searchPos = i + 1;
        let closeIdx = -1;
        while (searchPos < n) {
          const idx = s.indexOf(ch, searchPos);
          if (idx === -1) break;
          if (s[idx - 1] === '\\') { searchPos = idx + 1; continue; }
          if (idx + 1 < n && s[idx + 1] === ch) { searchPos = idx + 2; continue; }
          if (/\s/.test(s[idx - 1])) { searchPos = idx + 1; continue; }
          if (ch === '_' && idx + 1 < n && /[A-Za-z0-9]/.test(s[idx + 1])) { searchPos = idx + 1; continue; }
          closeIdx = idx;
          break;
        }
        if (closeIdx !== -1) {
          flushPlain();
          const em = document.createElement('em');
          appendInlineMarkdown(em, s.slice(i + 1, closeIdx), depth + 1);
          parent.appendChild(em);
          i = closeIdx + 1;
          continue;
        }
      }
    }

    plain += ch;
    i++;
  }
  flushPlain();
}

function splitTableCells(line) {
  let trimmed = line.trim();
  if (trimmed.startsWith('|')) trimmed = trimmed.slice(1);
  if (trimmed.endsWith('|')) trimmed = trimmed.slice(0, -1);
  const cells = [];
  let cur = '';
  let inCode = false;
  for (let i = 0; i < trimmed.length; i++) {
    const ch = trimmed[i];
    if (ch === '\\' && i + 1 < trimmed.length && trimmed[i + 1] === '|') {
      cur += '|';
      i++;
      continue;
    }
    if (ch === '`') inCode = !inCode;
    if (ch === '|' && !inCode) {
      cells.push(cur.trim());
      cur = '';
    } else {
      cur += ch;
    }
  }
  cells.push(cur.trim());
  return cells;
}

function isTableSeparatorLine(line) {
  if (!line || !line.includes('-')) return false;
  const cells = splitTableCells(line);
  return cells.length >= 1 && cells.every(c => /^:?-{3,}:?$/.test(c));
}

function parseTableAlignments(sepLine) {
  return splitTableCells(sepLine).map(c => {
    if (c.startsWith(':') && c.endsWith(':')) return 'center';
    if (c.endsWith(':')) return 'right';
    return 'left';
  });
}

function isBlockStarter(lines, idx) {
  const line = lines[idx];
  if (!line || /^\s*$/.test(line)) return true;
  if (/^\s*(`{3,}|~{3,})/.test(line)) return true;
  if (/^\s{0,3}#{1,6}\s+/.test(line)) return true;
  if (/^\s{0,3}([-*_])(?:\s*\1){2,}\s*$/.test(line)) return true;
  if (/^\s{0,3}>/.test(line)) return true;
  if (/^\s*([-*+]|\d+[.)])\s+/.test(line)) return true;
  if (idx + 1 < lines.length && line.includes('|') && isTableSeparatorLine(lines[idx + 1])) return true;
  return false;
}

function renderMarkdownBlocks(container, rawText, depth = 0) {
  const normalized = String(rawText || '').replace(/\r\n?/g, '\n');
  const lines = normalized.split('\n');
  const n = lines.length;
  let i = 0;

  while (i < n) {
    const line = lines[i];

    // Skip blank lines
    if (/^\s*$/.test(line)) {
      i++;
      continue;
    }

    // 1. Fenced code block (```lang or ~~~lang, including indented fences)
    const fenceMatch = line.match(/^(\s*)(`{3,}|~{3,})(.*)$/);
    if (fenceMatch) {
      const baseIndent = fenceMatch[1].length;
      const fenceChar = fenceMatch[2][0];
      const fenceLen = fenceMatch[2].length;
      const info = fenceMatch[3].trim();
      const langHint = info ? info.split(/\s+/)[0] : 'auto';
      const closeRe = new RegExp('^\\s*' + fenceChar + '{' + fenceLen + ',}\\s*$');
      const codeLines = [];
      i++;
      while (i < n && !closeRe.test(lines[i])) {
        const rawLine = lines[i];
        codeLines.push(baseIndent > 0 && rawLine.startsWith(' '.repeat(baseIndent)) ? rawLine.slice(baseIndent) : rawLine);
        i++;
      }
      if (i < n && closeRe.test(lines[i])) i++;
      container.appendChild(buildCodeWidget(codeLines.join('\n'), langHint));
      continue;
    }

    // 2. Headings (# to ######)
    const headMatch = line.match(/^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$/);
    if (headMatch) {
      const level = headMatch[1].length;
      const h = document.createElement('h' + level);
      appendInlineMarkdown(h, headMatch[2]);
      container.appendChild(h);
      i++;
      continue;
    }

    // 3. Horizontal rule (---, ***, ___)
    if (/^\s{0,3}([-*_])(?:\s*\1){2,}\s*$/.test(line)) {
      container.appendChild(el('hr', null, 'md-hr'));
      i++;
      continue;
    }

    // 4. Blockquote (> ...)
    if (/^\s{0,3}>/.test(line)) {
      const quoteLines = [];
      while (i < n && /^\s{0,3}>/.test(lines[i])) {
        quoteLines.push(lines[i].replace(/^\s{0,3}>\s?/, ''));
        i++;
      }
      const bq = el('blockquote', null, 'md-quote');
      const inner = el('div', null, 'md-body');
      if (depth < 4) {
        renderMarkdownBlocks(inner, quoteLines.join('\n'), depth + 1);
      } else {
        inner.textContent = quoteLines.join('\n');
      }
      bq.appendChild(inner);
      container.appendChild(bq);
      continue;
    }

    // 5. GFM Pipe Table
    if (i + 1 < n && line.includes('|') && isTableSeparatorLine(lines[i + 1])) {
      const headers = splitTableCells(line);
      const aligns = parseTableAlignments(lines[i + 1]);
      i += 2;
      const rows = [];
      while (i < n && lines[i].includes('|') && !/^\s*$/.test(lines[i])) {
        rows.push(splitTableCells(lines[i]));
        i++;
      }
      const wrap = el('div', null, 'md-table-wrap');
      const table = el('table', null, 'md-table');
      const thead = document.createElement('thead');
      const hr = document.createElement('tr');
      headers.forEach((hText, colIdx) => {
        const th = document.createElement('th');
        if (aligns[colIdx] && aligns[colIdx] !== 'left') th.style.textAlign = aligns[colIdx];
        appendInlineMarkdown(th, hText);
        hr.appendChild(th);
      });
      thead.appendChild(hr);
      table.appendChild(thead);

      if (rows.length) {
        const tbody = document.createElement('tbody');
        for (const rCells of rows) {
          const tr = document.createElement('tr');
          const colCount = Math.max(headers.length, rCells.length);
          for (let c = 0; c < colCount; c++) {
            const td = document.createElement('td');
            if (aligns[c] && aligns[c] !== 'left') td.style.textAlign = aligns[c];
            appendInlineMarkdown(td, rCells[c] || '');
            tr.appendChild(td);
          }
          tbody.appendChild(tr);
        }
        table.appendChild(tbody);
      }
      wrap.appendChild(table);
      container.appendChild(wrap);
      continue;
    }

    // 6. Lists (Unordered / Ordered + nested by indent + Task lists)
    const listMatch = line.match(/^(\s*)([-*+]|\d+[.)])\s+(.*)$/);
    if (listMatch) {
      const stack = [];
      const rootFrag = document.createDocumentFragment();

      const openList = (indent, ordered, startNum) => {
        const listEl = document.createElement(ordered ? 'ol' : 'ul');
        if (ordered && startNum > 1) listEl.start = startNum;
        if (stack.length === 0) {
          rootFrag.appendChild(listEl);
        } else {
          const parentLi = stack[stack.length - 1].lastLi;
          if (parentLi) parentLi.appendChild(listEl);
          else rootFrag.appendChild(listEl);
        }
        const frame = { indent, ordered, el: listEl, lastLi: null };
        stack.push(frame);
        return frame;
      };

      while (i < n) {
        const lm = lines[i].match(/^(\s*)([-*+]|\d+[.)])\s+(.*)$/);
        if (!lm) break;
        const indent = lm[1].replace(/\t/g, '  ').length;
        const ordered = /^\d/.test(lm[2]);
        const startNum = ordered ? parseInt(lm[2], 10) : 1;
        const itemText = lm[3];

        while (stack.length > 1 && indent < stack[stack.length - 1].indent) {
          stack.pop();
        }
        let top = stack[stack.length - 1];
        if (!top) {
          top = openList(indent, ordered, startNum);
        } else if (indent > top.indent) {
          top = openList(indent, ordered, startNum);
        } else if (top.ordered !== ordered) {
          stack.pop();
          top = openList(indent, ordered, startNum);
        }

        const li = document.createElement('li');
        const taskMatch = !ordered ? itemText.match(/^\[([ xX])\]\s+(.*)$/) : null;
        if (taskMatch) {
          li.className = 'md-task-item';
          const checked = taskMatch[1].toLowerCase() === 'x';
          li.appendChild(el('span', checked ? '✓' : '', 'md-task-box' + (checked ? ' checked' : '')));
          const contentSpan = document.createElement('span');
          appendInlineMarkdown(contentSpan, taskMatch[2]);
          li.appendChild(contentSpan);
        } else {
          appendInlineMarkdown(li, itemText);
        }
        top.el.appendChild(li);
        top.lastLi = li;
        i++;
      }

      container.appendChild(rootFrag);
      continue;
    }

    // 7. Paragraph (collect until blank line or next block construct)
    const paraLines = [line];
    i++;
    while (i < n && !isBlockStarter(lines, i)) {
      paraLines.push(lines[i]);
      i++;
    }
    const p = document.createElement('p');
    paraLines.forEach((pLine, idx) => {
      if (idx > 0) p.appendChild(document.createElement('br'));
      appendInlineMarkdown(p, pLine);
    });
    container.appendChild(p);
  }
}

// Render full Markdown + syntax-highlighted fenced code blocks safely via DOM APIs (XSS-safe)
function renderFormattedText(container, text) {
  container.innerHTML = '';
  container.classList.add('md-body');
  renderMarkdownBlocks(container, text, 0);
}

function showMainView(name) {
  for (const v of ['classroom', 'quiz', 'fsrs']) {
    document.getElementById('view-' + v).classList.toggle('hidden', v !== name);
    document.getElementById('nav-' + v).classList.toggle('active', v === name);
  }
  if (name === 'quiz') loadGlobalQuiz();
  if (name === 'fsrs') loadDue();
}

function showConceptSubtab(name) {
  document.getElementById('concept-lesson-view').classList.toggle('hidden', name !== 'lesson');
  document.getElementById('concept-quiz-view').classList.toggle('hidden', name !== 'quiz');
  document.getElementById('subtab-lesson').classList.toggle('active', name === 'lesson');
  document.getElementById('subtab-quiz').classList.toggle('active', name === 'quiz');
  if (name === 'quiz' && currentTopic && currentConcept) {
    loadConceptQuiz();
  }
}

async function refreshStatus(preserveSelection = true) {
  const res = await fetch('/api/status');
  statusData = await res.json();
  document.getElementById('nav-due-count').textContent = String(statusData.due_cards_count || 0);

  const topicSel = document.getElementById('global-topic');
  topicSel.innerHTML = '';
  if (!statusData.topics.length) {
    topicSel.appendChild(el('option', 'Sem tópicos'));
    document.getElementById('classroom-empty').classList.remove('hidden');
    document.getElementById('classroom-content').classList.add('hidden');
    return;
  }

  for (const t of statusData.topics) {
    const opt = el('option', t.title);
    opt.value = t.slug;
    topicSel.appendChild(opt);
  }

  // Respect URL hash (#topic=...&concept=...) on first load
  if (!currentTopic && window.location.hash) {
    const hp = new URLSearchParams(window.location.hash.slice(1));
    if (hp.get('topic')) currentTopic = hp.get('topic');
    if (hp.get('concept')) currentConcept = hp.get('concept');
  }

  if (!preserveSelection || !statusData.topics.some(t => t.slug === currentTopic)) {
    currentTopic = statusData.topics[0].slug;
  }
  topicSel.value = currentTopic;
  renderSidebar();

  const topicObj = statusData.topics.find(t => t.slug === currentTopic);
  if (topicObj && topicObj.concepts.length) {
    if (!currentConcept || !topicObj.concepts.some(c => c.slug === currentConcept)) {
      const firstActive = topicObj.concepts.find(c => c.stage !== 'mastered') || topicObj.concepts[0];
      currentConcept = firstActive.slug;
    }
    await selectConcept(currentConcept);
  }
}

function onTopicChange() {
  currentTopic = document.getElementById('global-topic').value;
  currentConcept = null;
  renderSidebar();
  const topicObj = statusData.topics.find(t => t.slug === currentTopic);
  if (topicObj && topicObj.concepts.length) {
    selectConcept(topicObj.concepts[0].slug);
  }
}

function renderSidebar() {
  const topicObj = statusData.topics.find(t => t.slug === currentTopic);
  const box = document.getElementById('sidebar-concepts');
  box.innerHTML = '';
  if (!topicObj) return;

  const total = topicObj.concepts.length;
  const mastered = topicObj.concepts.filter(c => c.stage === 'mastered').length;
  const stages = t('stages');
  document.getElementById('sidebar-progress').textContent = mastered + '/' + total + ' ' + t('masteredCountLabel');
  document.getElementById('sidebar-progress-fill').style.width = (total ? Math.round((mastered / total) * 100) : 0) + '%';

  const retBox = document.getElementById('sidebar-retests');
  const topicRetests = (statusData.pending_retests || []).filter(r => r.topic_slug === currentTopic);
  retBox.innerHTML = '';
  if (topicRetests.length) {
    retBox.classList.remove('hidden');
    retBox.appendChild(el('strong', t('retestAlerts'), 'muted'));
    for (const r of topicRetests) {
      let label = '↻ ' + r.title;
      if (r.retest_due_at) {
        if (r.retest_ready) {
          label = '⚠ ' + r.title + ' · ' + t('retestDueNow');
        } else {
          const shortDue = String(r.retest_due_at).slice(0, 16).replace('T', ' ');
          label = '⏳ ' + r.title + ' (' + shortDue + ' UTC)';
        }
      }
      const btn = el('button', label, 'sm');
      btn.style.display = 'block';
      btn.style.width = '100%';
      btn.style.marginTop = '0.4rem';
      btn.style.textAlign = 'left';
      btn.onclick = async () => {
        await selectConcept(r.concept_slug);
        if (currentDetail && currentDetail.quiz_count > 0) showConceptSubtab('quiz');
      };
      retBox.appendChild(btn);
    }
  } else {
    retBox.classList.add('hidden');
  }

  topicObj.concepts.forEach((c, idx) => {
    const btn = el('button', null, 'concept-item' + (c.slug === currentConcept ? ' selected' : ''));
    btn.onclick = () => selectConcept(c.slug);
    btn.appendChild(el('div', (idx + 1) + '. ' + c.title, 'c-title'));
    const meta = el('div', null, 'c-meta');
    const stCls = 'badge ' + (c.needs_review ? 'bad' : c.stage);
    meta.appendChild(el('span', stages[c.stage] || c.stage, stCls));
    if (c.has_lesson) meta.appendChild(el('span', t('lessonCheckBadge'), 'badge mapped'));
    if (c.quiz_count > 0) meta.appendChild(el('span', c.quiz_count + ' quiz', 'badge'));
    btn.appendChild(meta);
    box.appendChild(btn);
  });
}

async function selectConcept(conceptSlug) {
  currentConcept = conceptSlug;
  window.location.hash = 'topic=' + encodeURIComponent(currentTopic) + '&concept=' + encodeURIComponent(conceptSlug);
  closeMobileDrawers();
  renderSidebar();

  document.getElementById('classroom-empty').classList.add('hidden');
  document.getElementById('classroom-content').classList.remove('hidden');

  const res = await fetch('/api/concept?topic=' + encodeURIComponent(currentTopic) + '&concept=' + encodeURIComponent(conceptSlug));
  currentDetail = await res.json();
  renderConceptDetail();
}

function renderConceptDetail() {
  const c = currentDetail.concept;
  const lesson = currentDetail.lesson;
  document.getElementById('concept-title').textContent = c.title;
  document.getElementById('concept-quiz-count').textContent = String(currentDetail.quiz_count || 0);

  const stages = t('stages');
  const badges = document.getElementById('concept-badges');
  badges.innerHTML = '';
  badges.appendChild(el('span', stages[c.stage] || c.stage, 'badge ' + c.stage));
  if (c.retest_due_at) {
    badges.appendChild(el('span', t('retestPending'), 'badge bad'));
  } else if (c.needs_review) {
    badges.appendChild(el('span', t('needsReviewBadge'), 'badge bad'));
  }
  if (c.auto_explain_faded) {
    badges.appendChild(el('span', t('autoExplainFadedBadge'), 'badge mastered'));
  }
  if (c.ps_i_eligible) {
    badges.appendChild(el('span', t('psiBadge')(c.ps_i_turns || 0), 'badge transfer_1'));
  }
  if (c.confusable_group) badges.appendChild(el('span', t('confusablePrefix') + c.confusable_group, 'badge transfer_1'));
  if (c.prereqs && c.prereqs.length) {
    badges.appendChild(el('span', t('prereqsPrefix') + c.prereqs.join(', '), 'muted'));
  }

  document.getElementById('generate-status').textContent = '';
  if (!lesson) {
    document.getElementById('lesson-missing').classList.remove('hidden');
    document.getElementById('lesson-body').classList.add('hidden');
  } else {
    document.getElementById('lesson-missing').classList.add('hidden');
    document.getElementById('lesson-body').classList.remove('hidden');
    document.getElementById('lesson-mental-map').textContent = lesson.mental_map;
    document.getElementById('lesson-example-title').textContent = t('workedExamplePrefix') + lesson.worked_example_title;
    const codeSlot = document.getElementById('lesson-example-code-slot');
    codeSlot.innerHTML = '';
    if (lesson.worked_example_code) {
      codeSlot.appendChild(buildCodeWidget(lesson.worked_example_code, 'auto'));
      codeSlot.classList.remove('hidden');
    } else {
      codeSlot.classList.add('hidden');
    }
    document.getElementById('lesson-example-walkthrough').textContent = lesson.worked_example_walkthrough || '';
    document.getElementById('lesson-self-explain').textContent = lesson.self_explain_prompt;

    const seCard = document.getElementById('lesson-self-explain-card');
    const seFaded = document.getElementById('lesson-self-explain-faded');
    if (c.auto_explain_faded) {
      seCard.classList.add('hidden');
      seFaded.classList.remove('hidden');
    } else {
      seCard.classList.remove('hidden');
      seFaded.classList.add('hidden');
    }

    const cCard = document.getElementById('lesson-contrast-card');
    if (lesson.contrastive_note) {
      document.getElementById('lesson-contrast').textContent = lesson.contrastive_note;
      cCard.classList.remove('hidden');
    } else {
      cCard.classList.add('hidden');
    }

    const pCard = document.getElementById('lesson-practice-card');
    if (lesson.practice_prompt) {
      document.getElementById('lesson-practice').textContent = lesson.practice_prompt;
      pCard.classList.remove('hidden');
    } else {
      pCard.classList.add('hidden');
    }
  }

  const convId = c.tutor_conversation_id || '';
  document.getElementById('chat-session-meta').textContent = convId
    ? t('sessionPrefix') + convId.slice(0, 8)
    : t('newSessionMeta');

  renderChatMessages(currentDetail.chat_messages || []);
  showConceptSubtab('lesson');
}

function renderChatMessages(msgs) {
  const box = document.getElementById('chat-messages');
  box.innerHTML = '';
  if (!msgs.length) {
    const welcome = el('div', null, 'msg system');
    welcome.textContent = t('chatWelcome');
    box.appendChild(welcome);
    return;
  }
  for (const m of msgs) {
    const bubble = el('div', null, 'msg ' + m.role);
    const head = el('div', null, 'msg-head');
    head.appendChild(el('strong', m.role === 'user' ? t('roleUser') : (m.role === 'tutor' ? t('roleTutor') : t('roleSystem'))));
    if (m.confidence) head.appendChild(el('span', m.confidence, 'badge'));
    bubble.appendChild(head);
    const body = el('div', null, 'msg-body');
    renderFormattedText(body, m.content);
    bubble.appendChild(body);
    box.appendChild(bubble);
  }
  box.scrollTop = box.scrollHeight;
}

function revealFadedSelfExplain() {
  document.getElementById('lesson-self-explain-card').classList.remove('hidden');
  document.getElementById('lesson-self-explain-faded').classList.add('hidden');
}

function focusChatFor(kind) {
  if (!layoutState.showChat) togglePanel('chat', true);
  const ta = document.getElementById('chat-input');
  if (kind === 'self_explain' && !ta.value.trim()) {
    ta.placeholder = t('chatPlaceholderSelfExplain');
  } else if (kind === 'practice' && !ta.value.trim()) {
    ta.placeholder = t('chatPlaceholderPractice');
  }
  ta.focus();
}

function toggleChatConf(conf) {
  chatConfidence = (chatConfidence === conf) ? '' : conf;
  document.querySelectorAll('.conf-btn[data-scope="chat"]').forEach(b => {
    b.classList.toggle('selected', b.dataset.conf === chatConfidence);
  });
}

async function sendQuickExample() {
  document.getElementById('chat-input').value = '/example';
  await sendChatMessage();
}

function parseSseFrames(buffer) {
  const normalized = buffer.replace(/\r\n/g, '\n');
  const parts = normalized.split('\n\n');
  const rest = parts.pop() || '';
  const frames = [];
  for (const rawFrame of parts) {
    if (!rawFrame.trim()) continue;
    let eventName = 'message';
    const dataLines = [];
    for (const line of rawFrame.split('\n')) {
      if (line.startsWith(':')) continue;
      if (line.startsWith('event:')) {
        eventName = line.slice(6).trim() || 'message';
      } else if (line.startsWith('data:')) {
        dataLines.push(line.slice(5).trimStart());
      }
    }
    if (dataLines.length) {
      frames.push({ event: eventName, data: dataLines.join('\n') });
    }
  }
  return { frames, rest };
}

async function sendChatMessage() {
  if (chatSending || !currentTopic || !currentConcept) return;
  const input = document.getElementById('chat-input');
  const text = input.value.trim();
  if (!text) return;

  chatSending = true;
  const targetTopic = currentTopic;
  const targetConcept = currentConcept;
  const sentConfidence = chatConfidence;
  const sendBtn = document.getElementById('chat-send');
  const badge = document.getElementById('chat-status-badge');
  sendBtn.disabled = true;
  badge.textContent = t('chatThinking');
  badge.className = 'badge transfer_1';

  const optimistic = [...(currentDetail.chat_messages || []), { role: 'user', content: text, confidence: sentConfidence }];
  renderChatMessages(optimistic);
  input.value = '';

  const box = document.getElementById('chat-messages');
  const liveBubble = el('div', null, 'msg tutor streaming');
  const liveHead = el('div', null, 'msg-head');
  liveHead.appendChild(el('strong', t('roleTutor')));
  liveBubble.appendChild(liveHead);
  const liveBody = el('div', null, 'msg-body');
  liveBody.appendChild(el('span', t('chatThinking'), 'stream-placeholder'));
  liveBubble.appendChild(liveBody);
  box.appendChild(liveBubble);
  box.scrollTop = box.scrollHeight;

  let streamedText = '';
  let rafId = null;
  let donePayload = null;

  const isNearBottom = () => (box.scrollHeight - box.scrollTop - box.clientHeight) < 96;
  const flushRender = () => {
    rafId = null;
    if (currentTopic !== targetTopic || currentConcept !== targetConcept) return;
    const stick = isNearBottom();
    renderFormattedText(liveBody, streamedText);
    if (stick) box.scrollTop = box.scrollHeight;
  };
  const scheduleRender = () => {
    if (rafId !== null) return;
    if (typeof requestAnimationFrame === 'function') {
      rafId = requestAnimationFrame(flushRender);
    } else {
      flushRender();
    }
  };

  const handleFrame = (frame) => {
    let payload = {};
    try {
      payload = JSON.parse(frame.data);
    } catch (_) {
      return;
    }
    if (frame.event === 'delta') {
      if (typeof payload.text === 'string' && payload.text) {
        if (!streamedText) {
          badge.textContent = t('chatStreaming');
          badge.className = 'badge mapped';
        }
        streamedText += payload.text;
        scheduleRender();
      }
    } else if (frame.event === 'done') {
      donePayload = payload;
      if (rafId !== null && typeof cancelAnimationFrame === 'function') {
        cancelAnimationFrame(rafId);
        rafId = null;
      }
      if (currentTopic === targetTopic && currentConcept === targetConcept) {
        const finalText = (payload.tutor_message && payload.tutor_message.content) || streamedText;
        renderFormattedText(liveBody, finalText);
        liveBubble.classList.remove('streaming');
        box.scrollTop = box.scrollHeight;
      }
    } else if (frame.event === 'error') {
      throw new Error(payload.error || 'Erro ao chamar Tutor Antigravity');
    }
  };

  try {
    const res = await fetch('/api/chat/stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'text/event-stream'
      },
      body: JSON.stringify({
        topic_slug: targetTopic,
        concept_slug: targetConcept,
        message: text,
        confidence: sentConfidence,
        lang: appLang
      })
    });
    if (!res.ok) {
      let errMsg = 'Erro ao chamar Tutor Antigravity';
      try {
        const data = await res.json();
        if (data && data.error) errMsg = data.error;
      } catch (_) {}
      throw new Error(errMsg);
    }

    if (res.body && typeof res.body.getReader === 'function') {
      const reader = res.body.getReader();
      const decoder = new TextDecoder('utf-8');
      let sseBuffer = '';
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        sseBuffer += decoder.decode(value, { stream: true });
        const parsed = parseSseFrames(sseBuffer);
        sseBuffer = parsed.rest;
        for (const frame of parsed.frames) handleFrame(frame);
      }
      sseBuffer += decoder.decode();
      if (sseBuffer.trim()) {
        const parsed = parseSseFrames(sseBuffer + '\n\n');
        for (const frame of parsed.frames) handleFrame(frame);
      }
    } else {
      const rawText = await res.text();
      const parsed = parseSseFrames(rawText + '\n\n');
      for (const frame of parsed.frames) handleFrame(frame);
    }

    if (!donePayload) {
      throw new Error('Stream encerrado antes da conclusão da resposta do tutor.');
    }

    chatConfidence = '';
    document.querySelectorAll('.conf-btn[data-scope="chat"]').forEach(b => b.classList.remove('selected'));
    if (currentTopic === targetTopic && currentConcept === targetConcept) {
      await selectConcept(currentConcept);
    }
    const stRes = await fetch('/api/status');
    statusData = await stRes.json();
    renderSidebar();
  } catch (err) {
    if (rafId !== null && typeof cancelAnimationFrame === 'function') {
      cancelAnimationFrame(rafId);
      rafId = null;
    }
    if (currentTopic === targetTopic && currentConcept === targetConcept) {
      if (streamedText) {
        renderFormattedText(liveBody, streamedText);
        liveBubble.classList.remove('streaming');
        const errBubble = el('div', t('errorPrefix') + err.message, 'msg system');
        box.appendChild(errBubble);
        box.scrollTop = box.scrollHeight;
      } else {
        optimistic.push({ role: 'system', content: t('errorPrefix') + err.message });
        renderChatMessages(optimistic);
      }
    }
  } finally {
    chatSending = false;
    sendBtn.disabled = false;
    badge.textContent = t('chatReady');
    badge.className = 'badge mapped';
  }
}

async function generateLesson() {
  const btn = document.getElementById('btn-generate-lesson');
  const statusEl = document.getElementById('generate-status');
  btn.disabled = true;
  statusEl.textContent = t('generatingLesson');
  try {
    const res = await fetch('/api/lesson/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ topic_slug: currentTopic, concept_slug: currentConcept, lang: appLang })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || t('generateLessonFailed'));
    currentDetail = data.detail;
    const stRes = await fetch('/api/status');
    statusData = await stRes.json();
    renderSidebar();
    renderConceptDetail();
    if (Array.isArray(data.quiz_warnings) && data.quiz_warnings.length) {
      document.getElementById('generate-status').textContent = data.quiz_warnings.join(' | ');
    }
  } catch (err) {
    statusEl.textContent = t('errorPrefix') + err.message;
  } finally {
    btn.disabled = false;
  }
}

// ---- Quizzes (Concept-scoped & Global) ----
async function loadConceptQuiz() {
  const qs = new URLSearchParams({ topic: currentTopic, concept: currentConcept });
  const res = await fetch('/api/quiz?' + qs.toString());
  const data = await res.json();
  quizState.cquiz = { queue: data.items || [], idx: 0, opt: null, conf: null };
  renderQuiz('cquiz');
}

async function loadGlobalQuiz() {
  const qs = new URLSearchParams();
  if (currentTopic) qs.set('topic', currentTopic);
  if (document.getElementById('gquiz-interleaved').checked) qs.set('interleaved', '1');
  const res = await fetch('/api/quiz?' + qs.toString());
  const data = await res.json();
  quizState.gquiz = { queue: data.items || [], idx: 0, opt: null, conf: null };
  renderQuiz('gquiz');
}

function renderQuiz(scope) {
  const st = quizState[scope];
  st.opt = null;
  st.conf = null;
  const meta = document.getElementById(scope + '-meta');
  const qEl = document.getElementById(scope + '-question');
  const optsEl = document.getElementById(scope + '-options');
  const confWrap = document.getElementById(scope + '-conf-wrap');
  const fbEl = document.getElementById(scope + '-feedback');
  const nextWrap = document.getElementById(scope + '-next-wrap');
  const submitBtn = document.getElementById(scope + '-submit');

  optsEl.innerHTML = '';
  fbEl.classList.add('hidden');
  nextWrap.classList.add('hidden');
  submitBtn.disabled = true;
  document.querySelectorAll('.conf-btn[data-scope="' + scope + '"]').forEach(b => b.classList.remove('selected'));

  if (!st.queue.length || st.idx >= st.queue.length) {
    meta.textContent = t('quizTitle');
    qEl.textContent = st.queue.length ? t('quizDone') : t('quizEmpty');
    confWrap.classList.add('hidden');
    return;
  }

  const item = st.queue[st.idx];
  meta.textContent = t('quizQuestionLabel') + ' ' + (st.idx + 1) + '/' + st.queue.length + ' · ' + (item.concept_title || item.concept_slug);
  qEl.textContent = item.question;
  confWrap.classList.remove('hidden');

  const letters = ['A', 'B', 'C', 'D', 'E'];
  item.options.forEach((optText, i) => {
    const btn = el('button', letters[i] + ') ' + optText, 'option-btn');
    btn.onclick = () => {
      st.opt = i;
      optsEl.querySelectorAll('.option-btn').forEach(b => b.classList.remove('selected'));
      btn.classList.add('selected');
      submitBtn.disabled = (st.opt === null || st.conf === null);
    };
    optsEl.appendChild(btn);
  });
}

function pickQuizConf(scope, conf) {
  const st = quizState[scope];
  st.conf = conf;
  document.querySelectorAll('.conf-btn[data-scope="' + scope + '"]').forEach(b => {
    b.classList.toggle('selected', b.dataset.conf === conf);
  });
  document.getElementById(scope + '-submit').disabled = (st.opt === null || st.conf === null);
}

async function submitQuiz(scope) {
  const st = quizState[scope];
  const item = st.queue[st.idx];
  const submitBtn = document.getElementById(scope + '-submit');
  const fb = document.getElementById(scope + '-feedback');
  submitBtn.disabled = true;
  try {
    const res = await fetch('/api/quiz-answer', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ quiz_item_id: item.id, selected_index: st.opt, confidence: st.conf })
    });
    const data = await res.json();
    if (!res.ok) {
      fb.innerHTML = '';
      fb.className = 'feedback bad';
      fb.appendChild(el('strong', t('errorPrefix') + (data.error || res.statusText)));
      fb.classList.remove('hidden');
      submitBtn.disabled = false;
      return;
    }
    document.getElementById(scope + '-conf-wrap').classList.add('hidden');

    fb.innerHTML = '';
    fb.className = 'feedback ' + (data.passed ? (data.false_positive_risk ? 'warn' : 'ok') : 'bad');

    if (data.passed && data.false_positive_risk) {
      fb.appendChild(el('strong', t('fbGuessRight')));
    } else if (data.passed) {
      fb.appendChild(el('strong', t('fbCorrect')));
    } else if (data.hypercorrection_retest_scheduled) {
      fb.appendChild(el('strong', t('fbHypercorrection')));
    } else {
      fb.appendChild(el('strong', t('fbIncorrect')));
    }

    if (data.retest_cleared) {
      fb.appendChild(el('p', t('fbRetestCleared')));
    } else if (data.passed && !data.false_positive_risk && data.retest_still_pending_until) {
      const dueStr = String(data.retest_still_pending_until).slice(0, 16).replace('T', ' ');
      fb.appendChild(el('p', t('fbRetestPending')(dueStr), 'muted'));
    }

    if (!data.passed && data.refutation) {
      fb.appendChild(el('p', t('fbRefutationPrefix') + data.refutation));
    }
    fb.appendChild(el('p', t('fbAnswerKeyPrefix') + data.correct_option));
    fb.appendChild(el('p', t('fbExplanationPrefix') + data.explanation, 'muted'));
    fb.classList.remove('hidden');
    document.getElementById(scope + '-next-wrap').classList.remove('hidden');

    // Immediately refresh status & sidebar so 24h retest alerts queue/clear live
    try {
      const stRes = await fetch('/api/status');
      if (stRes.ok) {
        statusData = await stRes.json();
        document.getElementById('nav-due-count').textContent = String(statusData.due_cards_count || 0);
        renderSidebar();
      }
      if (currentTopic && currentConcept && item.concept_slug === currentConcept) {
        const cRes = await fetch('/api/concept?topic=' + encodeURIComponent(currentTopic) + '&concept=' + encodeURIComponent(currentConcept));
        if (cRes.ok) {
          currentDetail = await cRes.json();
          const c = currentDetail.concept;
          const stages = t('stages');
          const badges = document.getElementById('concept-badges');
          if (badges) {
            badges.innerHTML = '';
            badges.appendChild(el('span', stages[c.stage] || c.stage, 'badge ' + c.stage));
            if (c.retest_due_at) badges.appendChild(el('span', t('retestPending'), 'badge bad'));
            else if (c.needs_review) badges.appendChild(el('span', t('needsReviewBadge'), 'badge bad'));
            if (c.auto_explain_faded) badges.appendChild(el('span', t('autoExplainFadedBadge'), 'badge mastered'));
            if (c.ps_i_eligible) badges.appendChild(el('span', t('psiBadge')(c.ps_i_turns || 0), 'badge transfer_1'));
            if (c.confusable_group) badges.appendChild(el('span', t('confusablePrefix') + c.confusable_group, 'badge transfer_1'));
            if (c.prereqs && c.prereqs.length) badges.appendChild(el('span', t('prereqsPrefix') + c.prereqs.join(', '), 'muted'));
          }
        }
      }
    } catch (_) {}
  } catch (err) {
    fb.innerHTML = '';
    fb.className = 'feedback bad';
    fb.appendChild(el('strong', t('errorPrefix') + err.message));
    fb.classList.remove('hidden');
    submitBtn.disabled = false;
  }
}

function nextQuiz(scope) {
  quizState[scope].idx += 1;
  renderQuiz(scope);
}

// ---- Track A FSRS ----
async function loadDue() {
  const qs = currentTopic ? ('?topic=' + encodeURIComponent(currentTopic)) : '';
  const res = await fetch('/api/due' + qs);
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
    meta.textContent = t('fsrsEmptyMeta');
    front.textContent = t('fsrsEmptyPrompt');
    revealBtn.classList.add('hidden');
    return;
  }
  const card = dueQueue[0];
  meta.textContent = card.topic_slug + ' / ' + card.concept_title + ' · ' + t('fsrsLeft')(dueQueue.length) + ' · S=' + Number(card.stability).toFixed(2) + ' D=' + Number(card.difficulty).toFixed(2);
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
  if (!dueQueue.length) return;
  const card = dueQueue[0];
  try {
    const res = await fetch('/api/review', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ card_id: card.id, rating })
    });
    const data = await res.json();
    if (!res.ok) {
      document.getElementById('fsrs-meta').textContent = t('errorPrefix') + (data.error || res.statusText);
      return;
    }
    dueQueue.shift();
    try {
      const stRes = await fetch('/api/status');
      if (stRes.ok) {
        statusData = await stRes.json();
        document.getElementById('nav-due-count').textContent = String(statusData.due_cards_count || 0);
      }
    } catch (_) {}
    renderCurrentCard();
  } catch (err) {
    document.getElementById('fsrs-meta').textContent = t('errorPrefix') + err.message;
  }
}

// ---- Responsive Layout, Panel Toggles, Max-Width & Drag Resizing ----
const LAYOUT_KEY = 'my_ai_teacher_layout_v1';
const DEFAULT_LAYOUT = {
  showSidebar: true,
  showChat: true,
  sidebarW: 280,
  chatW: 390,
  contentMaxW: '920px'
};
let layoutState = loadLayoutState();
let preFocusState = null;

function loadLayoutState() {
  const isCompact = window.innerWidth <= 1024;
  try {
    const saved = JSON.parse(localStorage.getItem(LAYOUT_KEY) || 'null');
    if (saved && typeof saved === 'object') {
      return {
        ...DEFAULT_LAYOUT,
        ...saved,
        showSidebar: isCompact ? false : Boolean(saved.showSidebar),
        showChat: isCompact ? false : Boolean(saved.showChat)
      };
    }
  } catch (_) {}
  return { ...DEFAULT_LAYOUT, showSidebar: !isCompact, showChat: !isCompact };
}

function saveLayoutState() {
  try { localStorage.setItem(LAYOUT_KEY, JSON.stringify(layoutState)); } catch (_) {}
}

function applyLayout() {
  const root = document.documentElement;
  root.style.setProperty('--sidebar-w', layoutState.sidebarW + 'px');
  root.style.setProperty('--chat-w', layoutState.chatW + 'px');
  root.style.setProperty('--content-max-w', layoutState.contentMaxW);

  const classroom = document.getElementById('view-classroom');
  classroom.classList.toggle('hide-sidebar', !layoutState.showSidebar);
  classroom.classList.toggle('hide-chat', !layoutState.showChat);

  const bSide = document.getElementById('btn-toggle-sidebar');
  const bChat = document.getElementById('btn-toggle-chat');
  const bFocus = document.getElementById('btn-toggle-focus');
  bSide.classList.toggle('toggle-on', layoutState.showSidebar);
  bChat.classList.toggle('toggle-on', layoutState.showChat);
  const inFocus = !layoutState.showSidebar && !layoutState.showChat;
  bFocus.classList.toggle('toggle-on', inFocus);
  bFocus.classList.toggle('ghost', !inFocus);

  document.getElementById('lp-width-val').textContent = layoutState.contentMaxW;
  document.getElementById('lp-sidebar-val').textContent = layoutState.sidebarW + 'px';
  document.getElementById('lp-chat-val').textContent = layoutState.chatW + 'px';
  document.getElementById('lp-sidebar-range').value = String(layoutState.sidebarW);
  document.getElementById('lp-chat-range').value = String(layoutState.chatW);
  document.querySelectorAll('#lp-width-presets button').forEach(b => {
    b.classList.toggle('active', b.dataset.w === layoutState.contentMaxW);
  });
}

function togglePanel(which, forceVal) {
  const isCompact = window.innerWidth <= 1024;
  if (which === 'sidebar') {
    layoutState.showSidebar = (typeof forceVal === 'boolean') ? forceVal : !layoutState.showSidebar;
    if (isCompact && layoutState.showSidebar) layoutState.showChat = false;
  } else if (which === 'chat') {
    layoutState.showChat = (typeof forceVal === 'boolean') ? forceVal : !layoutState.showChat;
    if (isCompact && layoutState.showChat) layoutState.showSidebar = false;
  }
  preFocusState = null;
  saveLayoutState();
  applyLayout();
}

function closeMobileDrawers() {
  if (window.innerWidth <= 1024) {
    layoutState.showSidebar = false;
    layoutState.showChat = false;
    applyLayout();
  }
}

function toggleFocusMode() {
  const inFocus = !layoutState.showSidebar && !layoutState.showChat;
  if (inFocus) {
    const restore = preFocusState || { showSidebar: true, showChat: true };
    layoutState.showSidebar = restore.showSidebar;
    layoutState.showChat = restore.showChat;
    preFocusState = null;
  } else {
    preFocusState = { showSidebar: layoutState.showSidebar, showChat: layoutState.showChat };
    layoutState.showSidebar = false;
    layoutState.showChat = false;
  }
  saveLayoutState();
  applyLayout();
}

function enterQuizOnlyMode() {
  preFocusState = { showSidebar: layoutState.showSidebar, showChat: layoutState.showChat };
  layoutState.showSidebar = false;
  layoutState.showChat = false;
  showMainView('classroom');
  showConceptSubtab('quiz');
  toggleLayoutPopover(false);
  saveLayoutState();
  applyLayout();
}

function showAllPanels() {
  layoutState.showSidebar = true;
  layoutState.showChat = true;
  preFocusState = null;
  saveLayoutState();
  applyLayout();
}

function setContentWidth(val) {
  layoutState.contentMaxW = val;
  saveLayoutState();
  applyLayout();
}

function setSidebarWidth(px) {
  layoutState.sidebarW = Math.max(200, Math.min(460, Number(px)));
  if (!layoutState.showSidebar) layoutState.showSidebar = true;
  saveLayoutState();
  applyLayout();
}

function setChatWidth(px) {
  layoutState.chatW = Math.max(280, Math.min(680, Number(px)));
  if (!layoutState.showChat) layoutState.showChat = true;
  saveLayoutState();
  applyLayout();
}

function resetLayout() {
  layoutState = { ...DEFAULT_LAYOUT };
  preFocusState = null;
  saveLayoutState();
  applyLayout();
}

function toggleLayoutPopover(forceVal) {
  const pop = document.getElementById('layout-popover');
  const open = (typeof forceVal === 'boolean') ? forceVal : pop.classList.contains('hidden');
  pop.classList.toggle('hidden', !open);
  document.getElementById('btn-layout-menu').classList.toggle('toggle-on', open);
}

// Drag-to-resize dividers between Sidebar | Center | Chat
(function initDragResize() {
  const classroom = document.getElementById('view-classroom');
  document.querySelectorAll('.resize-handle').forEach(handle => {
    handle.addEventListener('mousedown', (e) => {
      e.preventDefault();
      const target = handle.dataset.resize;
      const startX = e.clientX;
      const startW = target === 'sidebar' ? layoutState.sidebarW : layoutState.chatW;
      classroom.classList.add('resizing');
      handle.classList.add('active');

      function onMove(ev) {
        const dx = ev.clientX - startX;
        if (target === 'sidebar') {
          layoutState.sidebarW = Math.max(200, Math.min(460, startW + dx));
        } else {
          layoutState.chatW = Math.max(280, Math.min(680, startW - dx));
        }
        applyLayout();
      }
      function onUp() {
        classroom.classList.remove('resizing');
        handle.classList.remove('active');
        saveLayoutState();
        window.removeEventListener('mousemove', onMove);
        window.removeEventListener('mouseup', onUp);
      }
      window.addEventListener('mousemove', onMove);
      window.addEventListener('mouseup', onUp);
    });
  });
})();

// Keyboard shortcuts & click-outside to close Layout popover
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    toggleLayoutPopover(false);
    closeMobileDrawers();
    return;
  }
  if (e.altKey && e.key === '1') { e.preventDefault(); togglePanel('sidebar'); }
  if (e.altKey && e.key === '2') { e.preventDefault(); togglePanel('chat'); }
  if (e.altKey && (e.key === 'f' || e.key === 'F')) { e.preventDefault(); toggleFocusMode(); }
});
document.addEventListener('click', (e) => {
  const pop = document.getElementById('layout-popover');
  const btn = document.getElementById('btn-layout-menu');
  if (!pop.classList.contains('hidden') && !pop.contains(e.target) && !btn.contains(e.target)) {
    toggleLayoutPopover(false);
  }
});

document.getElementById('chat-input').addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendChatMessage();
  }
});

// ---- Theme Auto-Detection (prefers-color-scheme) & Manual Toggle ----
const THEME_KEY = 'my_ai_teacher_theme_v1';
const themeMql = window.matchMedia ? window.matchMedia('(prefers-color-scheme: light)') : null;

function getEffectiveTheme() {
  const manual = document.documentElement.dataset.theme;
  if (manual === 'light' || manual === 'dark') return manual;
  return (themeMql && themeMql.matches) ? 'light' : 'dark';
}

function updateThemeButton() {
  const btn = document.getElementById('btn-theme-toggle');
  if (!btn) return;
  const active = getEffectiveTheme();
  const dict = (typeof I18N !== 'undefined' && typeof appLang !== 'undefined' && I18N[appLang])
    ? I18N[appLang]
    : { themeLight: '☀ Claro', themeDark: '☾ Escuro' };
  btn.textContent = active === 'light' ? dict.themeLight : dict.themeDark;
}

function initTheme() {
  try {
    const saved = localStorage.getItem(THEME_KEY);
    if (saved === 'light' || saved === 'dark') {
      document.documentElement.dataset.theme = saved;
    }
  } catch (_) {}
  updateThemeButton();
  if (themeMql && themeMql.addEventListener) {
    themeMql.addEventListener('change', () => {
      if (!document.documentElement.dataset.theme) updateThemeButton();
    });
  }
}

function toggleTheme() {
  const next = getEffectiveTheme() === 'light' ? 'dark' : 'light';
  document.documentElement.dataset.theme = next;
  try { localStorage.setItem(THEME_KEY, next); } catch (_) {}
  // Ensure switching App Theme automatically syncs code blocks (Dracula <-> Light)
  if (codeThemePref === 'dracula' || codeThemePref === 'light') {
    codeThemePref = 'auto';
    try { localStorage.setItem(CODE_THEME_KEY, 'auto'); } catch (_) {}
    syncAllCodeThemes();
  }
  updateThemeButton();
}

// ---- App Language (PT-BR & EN only) + Text Selection Hover Dialog ----
const LANG_KEY = 'my_ai_teacher_lang_v1';
const I18N = {
  'pt-BR': {
    code: 'PT-BR',
    brandPill: 'Sala de Aula + Antigravity MCP',
    askSelectionBtn: '✦ Explicar no Tutor',
    selectionTemplate: (q) => 'Me dê uma explicação curta sobre "' + q + '"',
    chatPlaceholder: 'Responda a pergunta da aula ou tire uma dúvida com o tutor... (Enter envia, Shift+Enter quebra linha)',
    send: 'Enviar',
    navClassroom: 'Sala de Aula',
    navQuiz: 'Trilha B: Quiz',
    navFsrsLabel: 'Trilha A: FSRS',
    mapBtn: 'Mapa',
    tutorBtn: 'Tutor',
    focusBtn: 'Foco',
    themeLight: '☀ Claro',
    themeDark: '☾ Escuro',
    sidebarHeading: 'Mapa de Conceitos',
    sidebarHint: 'Clique em qualquer conceito para abrir a aula, quiz e tutor.',
    masteredCountLabel: 'dominados',
    retestAlerts: 'Alertas de Re-teste (24h)',
    stages: { unseen: 'Novo', mapped: 'Em estudo', guided: 'Guiado', transfer_1: 'Transferência', mastered: 'Dominado' },
    lessonCheckBadge: 'Aula ✓',
    retestPending: 'Re-teste pendente',
    confusablePrefix: 'Par confundível: ',
    prereqsPrefix: 'Pré-reqs: ',
    subtabLesson: '1. Aula',
    mentalMapHeading: 'Mapa Mental',
    workedExamplePrefix: 'Exemplo Resolvido — ',
    contrastHeading: 'Contraste (Par Confundível)',
    selfExplainHeading: 'Checagem de Autoexplicação',
    btnAnswerInTutor: 'Responder no Tutor ao lado →',
    btnGoConceptQuiz: 'Ir para o Quiz do Conceito',
    practiceHeading: 'Exercício Prático (Transferência)',
    btnSubmitPractice: 'Enviar solução no Tutor →',
    codeAutoTheme: 'Auto (Tema)',
    copy: 'Copiar',
    copied: 'Copiado ✓',
    chatHeadTitle: 'Tutor Antigravity',
    chatReady: 'Pronto',
    chatThinking: 'Pensando...',
    chatStreaming: 'Respondendo...',
    sessionPrefix: 'Antigravity MCP · sessão ',
    newSessionMeta: 'Nova sessão Antigravity MCP neste conceito',
    chatWelcome: 'Responda a pergunta de autoexplicação da aula ou mande qualquer dúvida. O chat fala direto com seu Tutor Antigravity via MCP.',
    roleUser: 'Você',
    roleTutor: 'Tutor Antigravity',
    roleSystem: 'Sistema',
    confLabel: 'Confiança:',
    confGuess: 'Chute',
    confUnsure: 'Dúvida',
    confSure: 'Certeza',
    quizTitle: 'Trilha B — Quiz Refutacional',
    quizInterleaved: 'Modo Intercalado (só temas confundíveis já vistos)',
    quizQuestionLabel: 'Questão',
    quizDone: 'Você concluiu todas as questões deste filtro!',
    quizEmpty: 'Nenhuma questão cadastrada ainda para este conceito. Gere a aula ou peça novas questões ao tutor.',
    quizConfPrompt: 'Sua confiança ANTES do gabarito:',
    quizSubmit: 'Confirmar Resposta',
    quizNext: 'Próxima Questão',
    fbGuessRight: 'Acertou — mas marcado como CHUTE (risco de falso positivo). ',
    fbCorrect: 'Correto! ',
    fbHypercorrection: 'Erro de ALTA CONFIANÇA — re-teste curto (24h) agendado automaticamente. ',
    fbIncorrect: 'Incorreto. ',
    fbRefutationPrefix: 'Por que sua alternativa está errada: ',
    fbAnswerKeyPrefix: 'Gabarito: ',
    fbExplanationPrefix: 'Explicação: ',
    fsrsEmptyMeta: 'Trilha A (FSRS-5) — Revisão Espaçada',
    fsrsEmptyPrompt: 'Nenhum card FSRS vencido agora. Os flashcards atômicos são criados conforme você avança nos conceitos.',
    fsrsLeft: (n) => 'restam ' + n,
    fsrsExpected: 'Resposta esperada:',
    fsrsReveal: 'Mostrar Resposta',
    fsrsRates: ['1 · Errei (Again)', '2 · Difícil (Hard)', '3 · Bom (Good)', '4 · Fácil (Easy)'],
    lpTitle: 'Layout & Larguras',
    lpContentLabel: 'Largura do conteúdo (max-width)',
    lpSidebarLabel: 'Sidebar esquerda (Mapa)',
    lpChatLabel: 'Painel direito (Tutor)',
    lpQuizOnly: 'Só o Quiz no meio',
    lpShowAll: 'Mostrar tudo',
    lpReset: 'Resetar',
    lpTip: 'Dica: no desktop você também pode arrastar as divisórias entre os painéis. Atalhos: Alt+1, Alt+2, Alt+F.',
    emptyTopicHeading: 'Nenhum tópico encontrado',
    emptyTopicBody: 'Peça ao seu agente Antigravity para criar um tópico com my-ai-teacher init-topic (Fase 0) e recarregue esta página.',
    lessonMissingHeading: 'Aula ainda não gerada para este conceito',
    lessonMissingBody: 'Clique abaixo para o Tutor Antigravity gerar a aula estruturada (Mapa Mental + Exemplo Resolvido + Pergunta de Autoexplicação + questões de Quiz) e salvar direto no SQLite.',
    btnGenerateLesson: 'Gerar Aula com Tutor Antigravity',
    generatingLesson: 'Gerando aula estruturada + questões refutacionais com Antigravity... (pode levar ~15-30s)',
    generateLessonFailed: 'Falha ao gerar aula',
    errorPrefix: 'Erro: ',
    focusModeBtn: 'Modo Foco',
    chatPlaceholderSelfExplain: 'Explique com suas palavras o porquê (selecione Chute/Dúvida/Certeza acima)...',
    chatPlaceholderPractice: 'Cole sua solução ou explique como resolveria o exercício prático...',
    retestDueNow: 'Pronto p/ re-teste',
    needsReviewBadge: 'Revisão sugerida',
    autoExplainFadedBadge: 'Autoexplicação concluída',
    autoExplainFadedTitle: 'Autoexplicação concluída (fade-out aplicado)',
    autoExplainFadedNote: '2+ acertos seguidos — prompt ocultado automaticamente para evitar Expertise Reversal. Avance para transferência ou quiz.',
    btnFadedShowPrompt: 'Mostrar mesmo assim',
    psiBadge: (n) => 'PS-I (' + n + '/2)',
    fbRetestCleared: '✓ Re-teste de 24h concluído — bloqueio de hipercorreção liberado!',
    fbRetestPending: (due) => 'Nota: o re-teste de 24h permanece ativo até ' + due + ' UTC para garantir retenção após o intervalo (Butler et al., 2011).'
  },
  'en': {
    code: 'EN',
    brandPill: 'Web Classroom + Antigravity MCP',
    askSelectionBtn: '✦ Ask Tutor to explain',
    selectionTemplate: (q) => 'Give me a short explanation for "' + q + '"',
    chatPlaceholder: 'Answer the lesson prompt or ask the tutor anything... (Enter sends, Shift+Enter newline)',
    send: 'Send',
    navClassroom: 'Classroom',
    navQuiz: 'Track B: Quiz',
    navFsrsLabel: 'Track A: FSRS',
    mapBtn: 'Map',
    tutorBtn: 'Tutor',
    focusBtn: 'Focus',
    themeLight: '☀ Light',
    themeDark: '☾ Dark',
    sidebarHeading: 'Concept Map',
    sidebarHint: 'Click any concept to open its lesson, quiz, and tutor.',
    masteredCountLabel: 'mastered',
    retestAlerts: 'Retest Alerts (24h)',
    stages: { unseen: 'Unseen', mapped: 'Studying', guided: 'Guided', transfer_1: 'Transfer', mastered: 'Mastered' },
    lessonCheckBadge: 'Lesson ✓',
    retestPending: 'Retest due',
    confusablePrefix: 'Confusable pair: ',
    prereqsPrefix: 'Prereqs: ',
    subtabLesson: '1. Lesson',
    mentalMapHeading: 'Mental Model',
    workedExamplePrefix: 'Worked Example — ',
    contrastHeading: 'Contrast (Confusable Pair)',
    selfExplainHeading: 'Self-Explanation Check',
    btnAnswerInTutor: 'Answer in Tutor pane →',
    btnGoConceptQuiz: 'Go to Concept Quiz',
    practiceHeading: 'Practice Exercise (Transfer)',
    btnSubmitPractice: 'Submit solution to Tutor →',
    codeAutoTheme: 'Auto (Theme)',
    copy: 'Copy',
    copied: 'Copied ✓',
    chatHeadTitle: 'Antigravity Tutor',
    chatReady: 'Ready',
    chatThinking: 'Thinking...',
    chatStreaming: 'Streaming...',
    sessionPrefix: 'Antigravity MCP · session ',
    newSessionMeta: 'New Antigravity MCP session for this concept',
    chatWelcome: 'Answer the lesson self-explanation prompt or ask any question. This chat connects straight to your local Antigravity Tutor over MCP.',
    roleUser: 'You',
    roleTutor: 'Antigravity Tutor',
    roleSystem: 'System',
    confLabel: 'Confidence:',
    confGuess: 'Guess',
    confUnsure: 'Unsure',
    confSure: 'Certain',
    quizTitle: 'Track B — Refutational Quiz',
    quizInterleaved: 'Interleaved Mode (previously seen confusable concepts only)',
    quizQuestionLabel: 'Question',
    quizDone: 'You have completed every question in this filter!',
    quizEmpty: 'No quiz items yet for this concept. Generate the lesson or ask the tutor for diagnostic items.',
    quizConfPrompt: 'Your confidence BEFORE seeing the answer:',
    quizSubmit: 'Submit Answer',
    quizNext: 'Next Question',
    fbGuessRight: 'Correct — but flagged as a GUESS (false-positive risk). ',
    fbCorrect: 'Correct! ',
    fbHypercorrection: 'HIGH-CONFIDENCE miss — 24h hypercorrection retest automatically scheduled. ',
    fbIncorrect: 'Incorrect. ',
    fbRefutationPrefix: 'Why your choice is wrong: ',
    fbAnswerKeyPrefix: 'Correct answer: ',
    fbExplanationPrefix: 'Explanation: ',
    fsrsEmptyMeta: 'Track A (FSRS-5) — Spaced Repetition',
    fsrsEmptyPrompt: 'No FSRS cards due right now. Atomic recall cards are added as you progress through concepts.',
    fsrsLeft: (n) => n + ' left',
    fsrsExpected: 'Expected answer:',
    fsrsReveal: 'Show Answer',
    fsrsRates: ['1 · Again', '2 · Hard', '3 · Good', '4 · Easy'],
    lpTitle: 'Layout & Widths',
    lpContentLabel: 'Content width (max-width)',
    lpSidebarLabel: 'Left sidebar (Map)',
    lpChatLabel: 'Right panel (Tutor)',
    lpQuizOnly: 'Quiz-only centered',
    lpShowAll: 'Show all',
    lpReset: 'Reset',
    lpTip: 'Tip: on desktop you can also drag the dividers between panels. Shortcuts: Alt+1, Alt+2, Alt+F.',
    emptyTopicHeading: 'No topics found',
    emptyTopicBody: 'Ask your Antigravity agent to create a topic with my-ai-teacher init-topic (Phase 0) and reload this page.',
    lessonMissingHeading: 'Lesson not generated yet for this concept',
    lessonMissingBody: 'Click below for the Antigravity Tutor to generate a structured lesson (Mental Model + Worked Example + Self-Explanation + Quiz items) and save it to SQLite.',
    btnGenerateLesson: 'Generate Lesson with Antigravity Tutor',
    generatingLesson: 'Generating structured lesson + refutational quiz items with Antigravity... (~15-30s)',
    generateLessonFailed: 'Failed to generate lesson',
    errorPrefix: 'Error: ',
    focusModeBtn: 'Focus Mode',
    chatPlaceholderSelfExplain: 'Explain why in your own words (pick Guess/Unsure/Certain above)...',
    chatPlaceholderPractice: 'Paste your solution or explain how you would solve the transfer exercise...',
    retestDueNow: 'Retest due now',
    needsReviewBadge: 'Needs review',
    autoExplainFadedBadge: 'Self-explain faded',
    autoExplainFadedTitle: 'Self-explanation completed (fade-out active)',
    autoExplainFadedNote: '2+ consecutive passes — prompt automatically faded to avoid Expertise Reversal. Continue to transfer practice or quiz.',
    btnFadedShowPrompt: 'Show prompt anyway',
    psiBadge: (n) => 'PS-I (' + n + '/2)',
    fbRetestCleared: '✓ 24h hypercorrection retest passed — mastery gate unlocked!',
    fbRetestPending: (due) => 'Note: the 24h hypercorrection retest remains scheduled until ' + due + ' UTC to guard against relapse (Butler et al., 2011).'
  }
};

function detectDefaultLang() {
  try {
    const saved = localStorage.getItem(LANG_KEY);
    if (saved === 'pt-BR' || saved === 'en') return saved;
  } catch (_) {}
  const nav = (navigator.language || '').toLowerCase();
  return nav.startsWith('en') ? 'en' : 'pt-BR';
}

let appLang = detectDefaultLang();
let pendingSelectedText = '';

function t(key) {
  return (I18N[appLang] || I18N['pt-BR'])[key];
}

function setText(id, val) {
  const node = document.getElementById(id);
  if (node) node.textContent = val;
}

function applyAppLang() {
  document.documentElement.lang = appLang;
  setText('brand-pill', t('brandPill'));
  setText('btn-lang-toggle', t('code'));
  setText('btn-selection-ask', t('askSelectionBtn'));
  const chatInput = document.getElementById('chat-input');
  if (chatInput) chatInput.placeholder = t('chatPlaceholder');
  setText('chat-send', t('send'));
  setText('nav-classroom', t('navClassroom'));
  setText('nav-quiz', t('navQuiz'));
  setText('nav-fsrs-label', t('navFsrsLabel'));
  setText('btn-toggle-sidebar', t('mapBtn'));
  setText('btn-toggle-chat', t('tutorBtn'));
  setText('btn-toggle-focus', t('focusBtn'));
  setText('sidebar-heading', t('sidebarHeading'));
  setText('sidebar-hint', t('sidebarHint'));
  setText('subtab-lesson', t('subtabLesson'));
  setText('lesson-mental-map-heading', t('mentalMapHeading'));
  setText('lesson-contrast-heading', t('contrastHeading'));
  setText('lesson-self-explain-heading', t('selfExplainHeading'));
  setText('btn-answer-in-tutor', t('btnAnswerInTutor'));
  setText('btn-go-concept-quiz', t('btnGoConceptQuiz'));
  setText('lesson-practice-heading', t('practiceHeading'));
  setText('btn-submit-practice', t('btnSubmitPractice'));
  setText('chat-head-title', t('chatHeadTitle'));
  setText('chat-status-badge', chatSending ? t('chatThinking') : t('chatReady'));
  setText('chat-conf-label', t('confLabel'));
  setText('gquiz-heading', t('quizTitle'));
  setText('gquiz-interleaved-label', t('quizInterleaved'));
  setText('cquiz-conf-prompt', t('quizConfPrompt'));
  setText('gquiz-conf-prompt', t('quizConfPrompt'));
  setText('cquiz-submit', t('quizSubmit'));
  setText('gquiz-submit', t('quizSubmit'));
  setText('cquiz-next-btn', t('quizNext'));
  setText('gquiz-next-btn', t('quizNext'));
  setText('fsrs-expected-label', t('fsrsExpected'));
  setText('fsrs-reveal', t('fsrsReveal'));
  setText('lp-title', t('lpTitle'));
  setText('lp-content-label', t('lpContentLabel'));
  setText('lp-sidebar-label', t('lpSidebarLabel'));
  setText('lp-chat-label', t('lpChatLabel'));
  setText('lp-quiz-only', t('lpQuizOnly'));
  setText('lp-show-all', t('lpShowAll'));
  setText('lp-reset', t('lpReset'));
  setText('lp-tip', t('lpTip'));
  setText('empty-topic-heading', t('emptyTopicHeading'));
  setText('empty-topic-body', t('emptyTopicBody'));
  setText('lesson-missing-heading', t('lessonMissingHeading'));
  setText('lesson-missing-body', t('lessonMissingBody'));
  setText('btn-generate-lesson', t('btnGenerateLesson'));
  setText('cquiz-focus-btn', t('focusModeBtn'));
  setText('lesson-self-explain-faded-title', t('autoExplainFadedTitle'));
  setText('lesson-self-explain-faded-note', t('autoExplainFadedNote'));
  setText('btn-faded-show-prompt', t('btnFadedShowPrompt'));
  setText('btn-faded-go-quiz', t('btnGoConceptQuiz'));
  const rates = t('fsrsRates');
  for (let i = 0; i < 4; i++) setText('fsrs-rate-' + (i + 1), rates[i]);
  document.querySelectorAll('.conf-btn[data-conf="guess"]').forEach(b => { b.textContent = t('confGuess'); });
  document.querySelectorAll('.conf-btn[data-conf="unsure"]').forEach(b => { b.textContent = t('confUnsure'); });
  document.querySelectorAll('.conf-btn[data-conf="sure"]').forEach(b => { b.textContent = t('confSure'); });
  updateThemeButton();
  if (statusData) renderSidebar();
  if (currentDetail) renderConceptDetail();
  if (!document.getElementById('view-quiz').classList.contains('hidden')) renderQuiz('gquiz');
  if (!document.getElementById('view-fsrs').classList.contains('hidden')) renderCurrentCard();
}

function toggleAppLang() {
  appLang = (appLang === 'pt-BR') ? 'en' : 'pt-BR';
  try { localStorage.setItem(LANG_KEY, appLang); } catch (_) {}
  applyAppLang();
}

function hideSelectionPopover() {
  const pop = document.getElementById('selection-popover');
  if (pop) pop.classList.add('hidden');
}

function isSelectableStudyNode(node) {
  const elNode = (node && node.nodeType === 1) ? node : (node ? node.parentElement : null);
  if (!elNode) return false;
  if (elNode.closest('textarea, input, select, button, .selection-popover, .layout-popover')) return false;
  return Boolean(elNode.closest('.lesson-pane, #view-quiz, #view-fsrs, .msg.tutor'));
}

function updateSelectionPopover() {
  const sel = window.getSelection ? window.getSelection() : null;
  if (!sel || sel.isCollapsed || sel.rangeCount === 0) {
    hideSelectionPopover();
    return;
  }
  const raw = sel.toString().replace(/\s+/g, ' ').trim();
  if (raw.length < 2) {
    hideSelectionPopover();
    return;
  }
  const range = sel.getRangeAt(0);
  if (!isSelectableStudyNode(range.commonAncestorContainer)) {
    hideSelectionPopover();
    return;
  }
  const rect = range.getBoundingClientRect();
  if (!rect || (rect.width === 0 && rect.height === 0)) {
    hideSelectionPopover();
    return;
  }

  pendingSelectedText = raw.length > 600 ? (raw.slice(0, 597) + '...') : raw;
  const pop = document.getElementById('selection-popover');
  pop.classList.remove('hidden');

  const centerX = Math.max(95, Math.min(window.innerWidth - 95, rect.left + rect.width / 2));
  const preferredTop = rect.top - 46;
  const topY = preferredTop < 12 ? Math.min(window.innerHeight - 48, rect.bottom + 10) : preferredTop;
  pop.style.left = centerX + 'px';
  pop.style.top = topY + 'px';
}

function fillSelectionIntoTutor() {
  const snippet = pendingSelectedText;
  hideSelectionPopover();
  if (!snippet) return;

  // Ensure classroom + Tutor chat panel are visible so user can review and press Send
  if (document.getElementById('view-classroom').classList.contains('hidden')) {
    showMainView('classroom');
  }
  if (!layoutState.showChat) {
    togglePanel('chat', true);
  }

  const ta = document.getElementById('chat-input');
  const cleanSnippet = snippet.replace(/"/g, "'");
  ta.value = t('selectionTemplate')(cleanSnippet);
  ta.focus();
  ta.setSelectionRange(ta.value.length, ta.value.length);
  ta.classList.add('chat-input-flash');
  setTimeout(() => ta.classList.remove('chat-input-flash'), 750);

  if (window.getSelection) {
    try { window.getSelection().removeAllRanges(); } catch (_) {}
  }
}

document.addEventListener('mouseup', () => setTimeout(updateSelectionPopover, 10));
document.addEventListener('keyup', (e) => {
  if (e.key === 'Escape') { hideSelectionPopover(); return; }
  if (e.shiftKey) setTimeout(updateSelectionPopover, 10);
});
document.addEventListener('scroll', hideSelectionPopover, true);
document.addEventListener('mousedown', (e) => {
  const pop = document.getElementById('selection-popover');
  if (pop && !pop.classList.contains('hidden') && !pop.contains(e.target)) {
    hideSelectionPopover();
  }
});

initTheme();
syncAllCodeThemes();
applyAppLang();
applyLayout();
refreshStatus(false);
</script>
</body>
</html>
"""
