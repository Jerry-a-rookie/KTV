pass

CSS = r"""
:root {
  --rk-bg: #f2f6f8;
  --rk-panel: #ffffff;
  --rk-side: #e8f0f3;
  --rk-border: #dbe6eb;
  --rk-border-strong: #c4d5dd;
  --rk-ink: #102c44;
  --rk-text: #243f57;
  --rk-muted: #5f7487;
  --rk-teal: #0e7a72;
  --rk-teal-dark: #0a5f59;
  --rk-teal-soft: #e6f3f1;
  --rk-teal-border: #bfdfda;
  --rk-blue: #235a86;
  --rk-gold: #a9761c;
  --rk-gold-soft: #fbf3e1;
  --rk-gold-border: #ecd9ae;
  --rk-danger: #a8483d;
  --rk-danger-soft: #faebe8;
  --rk-success: #0d7458;
  --rk-success-soft: #e3f3ec;
  --rk-mono: "Cascadia Code", "Cascadia Mono", Consolas, "SFMono-Regular", Menlo, monospace;
  --rk-sans: "Segoe UI Variable Text", "Segoe UI", Inter, system-ui, -apple-system, "Helvetica Neue", Arial, sans-serif;
}

html, body { background: var(--rk-bg); }
.stApp {
  background: var(--rk-bg);
  color: var(--rk-text);
  font-family: var(--rk-sans);
  font-size: 15px;
}
#MainMenu, footer { visibility: hidden; }
[data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"] { display: none !important; }
header[data-testid="stHeader"] { background: transparent; height: 2.1rem; }
.block-container, [data-testid="stMainBlockContainer"] {
  padding-top: 0.7rem !important;
  padding-bottom: 0.9rem !important;
  max-width: 1560px !important;
  padding-left: 1.7rem !important;
  padding-right: 1.7rem !important;
}
[data-testid="stVerticalBlock"] { gap: 0.55rem; }
[data-testid="stHorizontalBlock"] { gap: 0.85rem; }
[data-testid="stElementContainer"]:has(> .stHtml) { width: 100%; }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #ebf2f5 0%, #e4eef2 100%);
  border-right: 1px solid #d1e0e6;
  width: 318px !important;
  min-width: 318px !important;
}
section[data-testid="stSidebar"] > div { width: 318px !important; }
[data-testid="stSidebarUserContent"] { padding: 0.1rem 1.05rem 0.8rem !important; }
[data-testid="stSidebarHeader"] { height: 2.0rem; padding: 0.15rem 0.35rem 0 0; }
[data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"] { gap: 0.34rem; }
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
  font-size: 0.76rem; font-weight: 600; color: #2d4a61; margin-bottom: 1px;
}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
  font-size: 0.69rem; color: #667b8d; line-height: 1.4;
}
[data-testid="stSidebar"] div[data-baseweb="input"] {
  background: #ffffff; border: 1px solid #c9dae1; border-radius: 9px;
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}
[data-testid="stSidebar"] div[data-baseweb="input"]:focus-within {
  border-color: var(--rk-teal); box-shadow: 0 0 0 2px rgba(14, 122, 114, 0.13);
}
[data-testid="stSidebar"] div[data-baseweb="input"] input {
  background: transparent; color: #17324a; font-size: 0.84rem; padding: 8px 10px;
}
[data-testid="stSidebar"] div[data-baseweb="input"] input::placeholder { color: #95a7b5; }
[data-testid="stSidebar"] div[data-baseweb="select"] > div {
  background: #ffffff; border: 1px solid #c9dae1; border-radius: 9px;
  min-height: 39px; font-size: 0.84rem; color: #17324a;
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}
[data-testid="stSidebar"] div[data-baseweb="select"] > div:focus-within {
  border-color: var(--rk-teal); box-shadow: 0 0 0 2px rgba(14, 122, 114, 0.13);
}
[data-testid="stSidebar"] [data-testid="stRadio"] > div { gap: 4px; }
[data-testid="stSidebar"] [data-testid="stRadio"] label {
  background: rgba(255, 255, 255, 0.55); border: 1px solid #d2e1e7; border-radius: 9px;
  padding: 5px 9px; margin: 0; width: 100%;
  transition: border-color 0.15s ease, background 0.15s ease, box-shadow 0.15s ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { border-color: #a6c7cc; background: #ffffff; }
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
  background: #ffffff; border-color: var(--rk-teal);
  box-shadow: 0 0 0 1px var(--rk-teal) inset, 0 2px 5px rgba(14, 122, 114, 0.08);
}
[data-testid="stSidebar"] [data-testid="stRadio"] label p {
  font-size: 0.81rem; font-weight: 600; color: #23415a;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) > div:first-child {
  border-color: var(--rk-teal) !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) > div:first-child > div {
  background-color: var(--rk-teal) !important;
}

.rul-brand { display: flex; align-items: center; gap: 11px; padding: 0 2px 2px; }
.rul-brand-mark {
  width: 40px; height: 40px; border-radius: 12px; display: grid; place-items: center;
  color: var(--rk-teal); background: #ffffff; border: 1px solid #cfe0e5;
  box-shadow: 0 2px 6px rgba(15, 44, 68, 0.06);
  font-size: 22px; line-height: 1;
}
.rul-brand-name { font-size: 1.2rem; font-weight: 800; letter-spacing: 0.02em; color: var(--rk-ink); line-height: 1.15; }
.rul-brand-sub {
  font-size: 0.55rem; letter-spacing: 0.085em; text-transform: uppercase;
  color: #5d778a; font-weight: 700; margin-top: 2px; white-space: nowrap;
}
.rul-side-heading {
  display: flex; align-items: center; gap: 8px; margin: 5px 2px 0;
  font-size: 0.62rem; letter-spacing: 0.13em; text-transform: uppercase;
  color: #0d6d66; font-weight: 800;
}
.rul-side-heading::after { content: ""; flex: 1; height: 1px; background: #c8d9e0; }
.rul-status {
  background: rgba(255, 255, 255, 0.84); border: 1px solid #cbdde5; border-radius: 11px;
  padding: 7px 10px;
}
.rul-status-path {
  font-family: var(--rk-mono); font-size: 0.66rem; color: #2b4a61;
  word-break: break-all; padding-bottom: 5px; margin-bottom: 4px;
  border-bottom: 1px dashed #d5e2e8;
}
.rul-status-row {
  display: flex; justify-content: space-between; gap: 10px;
  font-size: 0.74rem; color: #4d6578; padding: 1px 0;
}
.rul-status-row b { color: #1c3850; font-weight: 700; text-align: right; }
.rul-status-row b.ok { color: #0b6a4c; }
.rul-status-row b.bad { color: #a04a3f; }
.rul-status-row b.off { color: #738797; font-weight: 600; }
.rul-status-empty { font-size: 0.78rem; color: #3f5a70; font-weight: 700; }
.rul-status-note { font-size: 0.7rem; color: #667b8d; line-height: 1.42; margin-top: 3px; }
.rul-status-files {
  font-size: 0.66rem; color: #6c8091; margin-top: 6px; padding-top: 5px;
  border-top: 1px dashed #d5e2e8; line-height: 1.4; word-break: break-word;
}
.rul-status code, .rul-note code, .rul-sec-caption code, .rul-empty code,
.rul-review-head code, .rul-vector code, .rul-stored code {
  font-family: var(--rk-mono); font-size: 0.9em; background: #eef3f5;
  border: 1px solid #e0e8ec; border-radius: 4px; padding: 0 4px; color: #2b4a61;
}
.rul-side-note {
  display: flex; flex-direction: column; gap: 2px; margin-top: 2px;
  background: rgba(251, 243, 225, 0.85); border: 1px solid #e8d5aa; border-radius: 10px;
  padding: 6px 9px 7px; font-size: 0.65rem; line-height: 1.4; color: #6c5119;
}
.rul-side-note-k {
  font-size: 0.58rem; font-weight: 800; letter-spacing: 0.09em;
  text-transform: uppercase; color: #8b6111;
}

/* ---------- Main header ---------- */
.rul-topbar { display: flex; justify-content: space-between; align-items: flex-start; gap: 18px; padding: 2px 2px 6px; }
.rul-eyebrow {
  font-size: 0.66rem; letter-spacing: 0.16em; text-transform: uppercase;
  color: #0d766e; font-weight: 800; margin-bottom: 4px;
}
.rul-title {
  font-size: 1.58rem; line-height: 1.2; font-weight: 700; letter-spacing: -0.012em;
  color: var(--rk-ink); margin: 0 0 4px; padding: 0; border: 0;
}
.rul-subtitle { font-size: 0.83rem; color: #5b7286; margin: 0; max-width: 770px; line-height: 1.45; }
.rul-top-chips { display: flex; gap: 6px; flex-wrap: wrap; justify-content: flex-end; padding-top: 5px; }

/* ---------- Chips ---------- */
.rul-chip {
  display: inline-flex; align-items: center; gap: 5px; border-radius: 999px;
  padding: 3px 10px; font-size: 0.74rem; font-weight: 600; line-height: 1.35;
  border: 1px solid transparent; white-space: nowrap;
}
.rul-chip.sm { font-size: 0.655rem; padding: 2px 8px; }
.rul-chip.outline { background: #ffffff; border-color: #d2e1e7; color: #36546b; font-size: 0.71rem; padding: 4px 10px; }
.rul-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--rk-teal); display: inline-block; box-shadow: 0 0 0 3px rgba(14, 122, 114, 0.14); }
.rul-chip.chip-topic { background: #e9f2f7; color: #235a80; border-color: #cfe0eb; }
.rul-chip.chip-src { background: #e4f2f0; color: #0b665f; border-color: #bfdfda; }
.rul-chip.chip-off { background: #eef2f4; color: #64798b; border-color: #dbe4e9; }
.rul-chip.chip-warn { background: #fbf3e1; color: #8a6114; border-color: #ecd9ae; }
.rul-chip.chip-accept { background: #e3f3ec; color: #0b6a4c; border-color: #bfe2d1; }
.rul-chip.chip-revise { background: #fbf3e1; color: #8a6114; border-color: #ecd9ae; }
.rul-chip.chip-reject { background: #faebe8; color: #9a3f34; border-color: #f0cbc4; }
.rul-chip.chip-vec { background: #eaeff8; color: #2b568c; border-color: #cbd9ef; }
.rul-chip.chip-origin { background: #ffffff; color: #23405a; border-color: #cddde5; }
.rul-chip.chip-plain { background: #f1f5f7; color: #4d6578; border-color: #d9e4ea; }

/* ---------- Metrics ---------- */
[data-testid="stMetric"] {
  background: #ffffff; border: 1px solid var(--rk-border); border-radius: 13px;
  padding: 12px 17px 11px; box-shadow: 0 1px 2px rgba(16, 44, 68, 0.04); height: 100%;
}
[data-testid="stMetricLabel"] p {
  font-size: 0.65rem !important; letter-spacing: 0.11em; text-transform: uppercase;
  font-weight: 800; color: #5c7386;
}
[data-testid="stMetricValue"] {
  font-family: var(--rk-sans); font-size: 1.5rem !important; font-weight: 700;
  color: var(--rk-ink); line-height: 1.22; padding: 0; overflow: hidden;
}
[data-testid="stMetricValue"] > div { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
[data-testid="stMetricDelta"] { font-size: 0.71rem !important; padding-top: 1px; }
[data-testid="stMetricDelta"] svg { display: none; }
[data-testid="stMetricDelta"] > div { color: #6b8092 !important; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

/* ---------- Topic distribution ---------- */
.rul-topic-card {
  background: #ffffff; border: 1px solid var(--rk-border); border-radius: 13px;
  padding: 11px 16px 9px; box-shadow: 0 1px 2px rgba(16, 44, 68, 0.04); margin-bottom: 4px;
}
.rul-topic-head { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 7px; }
.rul-topic-title-wrap { display: flex; align-items: center; gap: 8px; }
.rul-panel-title { font-size: 0.83rem; font-weight: 700; color: var(--rk-ink); }
.rul-soft-tag {
  font-size: 0.58rem; font-weight: 800; letter-spacing: 0.07em; text-transform: uppercase;
  color: #0d766e; background: #e6f3f1; border: 1px solid #c6e2de; border-radius: 999px; padding: 1px 7px;
}
.rul-topic-meta { font-size: 0.72rem; color: #65798b; }
.rul-bar { display: flex; height: 10px; border-radius: 999px; overflow: hidden; background: #e8eef2; margin-bottom: 8px; }
.rul-bar-seg { display: block; height: 100%; min-width: 3px; }
.rul-bar-seg + .rul-bar-seg { box-shadow: inset 1px 0 0 rgba(255, 255, 255, 0.6); }
.rul-legend { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 3px 16px; }
.rul-legend-item { display: flex; align-items: center; gap: 6px; min-width: 0; font-size: 0.75rem; color: #2c485f; }
.rul-legend-item .rul-dot { width: 8px; height: 8px; flex: none; box-shadow: none; }
.rul-legend-name { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.rul-legend-count { margin-left: auto; font-weight: 700; color: var(--rk-ink); font-variant-numeric: tabular-nums; }
.rul-legend-pct { width: 32px; text-align: right; color: #7a8d9d; font-size: 0.68rem; font-variant-numeric: tabular-nums; }
.rul-topic-note { margin-top: 6px; font-size: 0.67rem; color: #76899a; line-height: 1.35; }
.rul-topic-empty { font-size: 0.8rem; color: #5b7286; background: #f5f8fa; border: 1px dashed #cfdde4; border-radius: 9px; padding: 9px 12px; }

/* ---------- Buttons ---------- */
.stApp [data-testid="stButton"] button,
.stApp [data-testid="stDownloadButton"] button {
  border-radius: 9px; border: 1px solid #c5d8df; background: #ffffff; color: #0d6a63;
  font-weight: 600; font-size: 0.79rem; padding: 0.38rem 0.8rem; min-height: 37px;
  box-shadow: 0 1px 1px rgba(16, 44, 68, 0.03);
  transition: border-color 0.15s ease, background 0.15s ease, color 0.15s ease;
}
.stApp [data-testid="stButton"] button:hover,
.stApp [data-testid="stDownloadButton"] button:hover {
  border-color: var(--rk-teal); background: var(--rk-teal-soft); color: #0a5d57;
}
.stApp [data-testid="stButton"] button:focus:not(:active),
.stApp [data-testid="stDownloadButton"] button:focus:not(:active) {
  border-color: var(--rk-teal); box-shadow: 0 0 0 2px rgba(14, 122, 114, 0.15); color: #0a5d57;
}
.stApp [data-testid="stButton"] button:disabled,
.stApp [data-testid="stDownloadButton"] button:disabled {
  opacity: 0.48; background: #f4f7f9; color: #6e8293; border-color: #d6e1e6;
}
[class*="st-key-clear_filters"] button { width: 100%; background: rgba(255, 255, 255, 0.72); color: #31506a; border-color: #c6d8df; }
[class*="st-key-clear_filters"] button:hover { background: #ffffff; color: #0a5d57; }
.stApp [data-testid="stDownloadButton"] button p { font-size: 0.79rem; font-weight: 600; }

/* ---------- Alerts ---------- */
[data-testid="stAlert"] {
  background: #fdf8ec; border: 1px solid #ecd9ae; border-radius: 10px;
  color: #6d4e14; padding: 9px 13px;
}
[data-testid="stAlert"] p[data-testid="stMarkdownContainer"] p,
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] p { font-size: 0.79rem; color: #6d4e14; }
[data-testid="stAlert"] svg { fill: #a9761c; }

/* ---------- Columns / list ---------- */
.rul-col-head { margin: 1px 2px 0; min-height: 25px; display: flex; align-items: baseline; }
.rul-col-title { font-size: 0.98rem; font-weight: 700; color: var(--rk-ink); letter-spacing: -0.005em; }
.rul-col-count { margin-left: 8px; font-size: 0.72rem; font-weight: 500; color: #65798b; }
.rul-col-sub { font-size: 0.73rem; color: #65798b; margin-top: 1px; }
.rul-col-sub b { color: #25445d; }
[class*="st-key-entry_list_scroll"] {
  flex: 0 0 auto !important;
  height: calc(100vh - 542px) !important; max-height: calc(100vh - 542px) !important;
  min-height: 250px; overflow-y: auto !important;
  padding-right: 6px; margin-right: -6px;
  scrollbar-width: thin; scrollbar-color: #c3d6dd transparent;
}
[class*="st-key-entry_list_scroll"]::-webkit-scrollbar { width: 8px; }
[class*="st-key-entry_list_scroll"]::-webkit-scrollbar-track { background: transparent; }
[class*="st-key-entry_list_scroll"]::-webkit-scrollbar-thumb { background: #c6d8df; border-radius: 99px; }
[class*="st-key-entry_list_scroll"]::-webkit-scrollbar-thumb:hover { background: #a9c3cc; }

[class*="st-key-entry_card_"] { position: relative; margin-bottom: 0; }
[class*="st-key-entry_card_"] > div[data-testid="stVerticalBlock"] { gap: 0 !important; }
[class*="st-key-entry_card_"] [class*="st-key-select_idx_"] {
  position: absolute !important; inset: 0 !important; z-index: 6;
  width: 100% !important; height: 100% !important; margin: 0 !important; padding: 0 !important;
  overflow: visible !important;
}
[class*="st-key-entry_card_"] [data-testid="stButton"] { width: 100%; height: 100%; }
[class*="st-key-entry_card_"] [data-testid="stButton"] button {
  width: 100%; height: 100%; padding: 0; margin: 0; opacity: 0;
  border: none; background: transparent; box-shadow: none; min-height: 0; cursor: pointer;
}
.rul-card {
  position: relative; background: #ffffff; border: 1px solid var(--rk-border);
  border-radius: 12px; padding: 10px 13px 9px 14px;
  transition: border-color 0.15s ease, box-shadow 0.15s ease, background 0.15s ease;
}
[class*="st-key-entry_card_"]:hover .rul-card {
  border-color: #9fc6c6; box-shadow: 0 3px 10px rgba(16, 44, 68, 0.07);
}
.rul-card.selected {
  background: linear-gradient(180deg, #f2faf9 0%, #ffffff 72%);
  border-color: var(--rk-teal);
  box-shadow: 0 0 0 1px var(--rk-teal) inset, 0 4px 12px rgba(14, 122, 114, 0.10);
}
.rul-card.selected::before {
  content: ""; position: absolute; left: 0; top: 10px; bottom: 10px; width: 3px;
  border-radius: 0 3px 3px 0; background: var(--rk-teal);
}
[class*="st-key-entry_card_"]:has(button:focus-visible) .rul-card {
  outline: 2px solid rgba(14, 122, 114, 0.45); outline-offset: 1px;
}
.rul-card-top { display: flex; align-items: center; gap: 8px; margin-bottom: 4px; }
.rul-id {
  font-family: var(--rk-mono); font-size: 0.69rem; font-weight: 700; letter-spacing: 0.02em;
  color: #0d655f; background: #e6f3f1; border: 1px solid #c6e2de; border-radius: 6px;
  padding: 2px 6px; white-space: nowrap;
}
.rul-id.lg { font-size: 0.84rem; padding: 4px 9px; border-radius: 7px; }
.rul-card-title {
  font-size: 0.85rem; font-weight: 700; color: var(--rk-ink);
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap; flex: 1; min-width: 0;
}
.rul-card-title.muted { color: #7b8d9c; font-weight: 500; font-style: italic; }
.rul-card-arrow { color: #a9bcc8; font-size: 1.05rem; line-height: 1; transition: transform 0.15s ease, color 0.15s ease; }
[class*="st-key-entry_card_"]:hover .rul-card-arrow { color: var(--rk-teal); transform: translateX(2px); }
.rul-card.selected .rul-card-arrow { color: var(--rk-teal); }
.rul-card-text {
  font-size: 0.775rem; color: #40596e; line-height: 1.45; margin-bottom: 7px;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
}
.rul-card-meta { display: flex; align-items: center; gap: 5px; flex-wrap: wrap; }
.rul-card-selected {
  margin-left: auto; font-size: 0.6rem; font-weight: 800; letter-spacing: 0.08em;
  text-transform: uppercase; color: #0d766e;
}

/* ---------- Detail panel ---------- */
[class*="st-key-detail_panel"] {
  flex: 0 0 auto !important;
  background: #ffffff; border: 1px solid var(--rk-border); border-radius: 14px;
  padding: 16px 21px 15px; box-shadow: 0 1px 2px rgba(16, 44, 68, 0.04);
  gap: 0.55rem !important;
  height: calc(100vh - 430px) !important; max-height: calc(100vh - 430px) !important;
  min-height: 340px; overflow-y: auto !important;
  scrollbar-width: thin; scrollbar-color: #c3d6dd transparent;
}
[class*="st-key-detail_panel"]::-webkit-scrollbar { width: 8px; }
[class*="st-key-detail_panel"]::-webkit-scrollbar-track { background: transparent; }
[class*="st-key-detail_panel"]::-webkit-scrollbar-thumb { background: #c6d8df; border-radius: 99px; }
[class*="st-key-detail_panel"]::-webkit-scrollbar-thumb:hover { background: #a9c3cc; }
[class*="st-key-detail_panel"] > div[data-testid="stVerticalBlock"] { gap: 0.55rem !important; }
.rul-detail-head { padding-bottom: 11px; border-bottom: 1px solid #e5edf1; }
.rul-detail-idline { display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }
.rul-detail-title { font-size: 1.14rem; font-weight: 700; color: var(--rk-ink); margin-top: 7px; line-height: 1.3; letter-spacing: -0.005em; }
.rul-detail-chips { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 8px; }
.rul-sec { padding: 10px 0 3px; border-bottom: 1px solid #edf2f5; }
.rul-sec:last-child { border-bottom: 0; padding-bottom: 0; }
.rul-sec-head { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }
.rul-sec-num {
  font-family: var(--rk-mono); font-size: 0.62rem; font-weight: 700; color: #0d766e;
  background: #e6f3f1; border: 1px solid #c6e2de; border-radius: 5px; padding: 1px 5px; letter-spacing: 0.03em;
}
.rul-sec-title { font-size: 0.76rem; font-weight: 800; letter-spacing: 0.075em; text-transform: uppercase; color: #22425c; }
.rul-sec-hint { margin-left: auto; font-size: 0.67rem; color: #7b8d9c; }
.rul-sec-caption { font-size: 0.71rem; color: #6b7f91; margin: -1px 0 6px; line-height: 1.4; }
.rul-statement { font-size: 0.93rem; line-height: 1.6; color: #1c3850; margin: 0; }
.rul-note {
  font-size: 0.71rem; line-height: 1.45; color: #667b8d; margin-top: 6px;
  background: #f5f8fa; border: 1px solid #e3ebef; border-radius: 8px; padding: 6px 9px;
}
.rul-missing-box {
  display: flex; gap: 8px; align-items: flex-start; font-size: 0.79rem; color: #52697d;
  background: #f6f9fa; border: 1px dashed #ccdae2; border-radius: 9px; padding: 7px 10px; line-height: 1.45;
}
.rul-missing-tag {
  flex: none; font-size: 0.58rem; font-weight: 800; letter-spacing: 0.06em; text-transform: uppercase;
  color: #64798b; background: #e9eff3; border-radius: 999px; padding: 2px 7px; margin-top: 1px;
}
.rul-missing-inline { color: #6d8192; font-style: italic; font-size: 0.77rem; }
.rul-notes {
  font-size: 0.82rem; line-height: 1.6; color: #29455c; background: #f7fafb;
  border: 1px solid #e3ebef; border-left: 3px solid #8fb9c7; border-radius: 8px; padding: 8px 11px;
  word-break: break-word;
}
.rul-link { color: #0b6d66; font-weight: 600; text-decoration: none; border-bottom: 1px solid rgba(11, 109, 102, 0.35); }
.rul-link:hover { color: #084f4a; border-bottom-color: #084f4a; }
.rul-notes code {
  font-family: var(--rk-mono); font-size: 0.88em; background: #edf3f6;
  border: 1px solid #dbe6eb; border-radius: 4px; padding: 0 4px; color: #27485f;
}
.rul-source-list { display: flex; flex-direction: column; gap: 6px; }
.rul-source-item { background: #f7fafb; border: 1px solid #e3ebef; border-radius: 9px; padding: 7px 10px; }
.rul-source-top { display: flex; align-items: flex-start; gap: 8px; }
.rul-source-idx {
  flex: none; font-family: var(--rk-mono); font-size: 0.61rem; font-weight: 700; color: #2c5f86;
  background: #e8f1f8; border: 1px solid #c9dcec; border-radius: 5px; padding: 1px 5px; margin-top: 2px;
}
.rul-source-title { font-size: 0.82rem; font-weight: 600; line-height: 1.4; word-break: break-word; }
.rul-source-meta { display: flex; flex-wrap: wrap; gap: 2px 14px; margin-top: 4px; font-size: 0.7rem; color: #65798b; }
.rul-source-url { margin-top: 3px; font-size: 0.7rem; color: #7a8e9e; word-break: break-all; }
.rul-quote {
  background: #f7fafb; border: 1px solid #e3ebef; border-left: 3px solid var(--rk-teal);
  border-radius: 8px; padding: 8px 11px; margin-bottom: 6px;
}
.rul-quote:last-child { margin-bottom: 0; }
.rul-quote-text { font-size: 0.84rem; line-height: 1.55; color: #213d55; white-space: pre-wrap; word-break: break-word; }
.rul-quote-meta { margin-top: 4px; font-size: 0.68rem; color: #6c8091; }
.rul-review-head { font-size: 0.73rem; color: #5d7386; margin-bottom: 6px; }
.rul-review-list { display: flex; flex-direction: column; gap: 6px; margin-bottom: 8px; }
.rul-review-card { background: #f8fafb; border: 1px solid #e1eaef; border-radius: 9px; padding: 7px 10px; }
.rul-review-top { display: flex; align-items: center; gap: 8px; margin-bottom: 4px; }
.rul-decision {
  font-size: 0.61rem; font-weight: 800; letter-spacing: 0.07em; text-transform: uppercase;
  border-radius: 999px; padding: 2px 8px; border: 1px solid transparent;
}
.rul-decision.accept { color: #0b6a4c; background: #e3f3ec; border-color: #bfe2d1; }
.rul-decision.revise { color: #8a6114; background: #fbf3e1; border-color: #ecd9ae; }
.rul-decision.reject { color: #9a3f34; background: #faebe8; border-color: #f0cbc4; }
.rul-decision.neutral { color: #566c7e; background: #edf2f5; border-color: #d7e2e9; }
.rul-review-ref { font-family: var(--rk-mono); font-size: 0.64rem; color: #7a8e9e; }
.rul-review-reason { font-size: 0.81rem; line-height: 1.5; color: #2c485f; white-space: pre-wrap; word-break: break-word; }
.rul-stored { margin-top: 8px; background: #f7f9fa; border: 1px solid #e5ecef; border-radius: 9px; padding: 7px 10px; }
.rul-stored-title { font-size: 0.59rem; font-weight: 800; letter-spacing: 0.09em; text-transform: uppercase; color: #687d8f; margin-bottom: 3px; }
.rul-stored-row { display: flex; gap: 10px; font-size: 0.75rem; line-height: 1.5; padding: 1px 0; }
.rul-stored-row span { flex: none; width: 128px; color: #6b8092; font-family: var(--rk-mono); font-size: 0.66rem; padding-top: 1px; }
.rul-stored-row b { font-weight: 500; color: #2e4a61; word-break: break-word; }
.rul-stored-note { margin-top: 4px; font-size: 0.7rem; color: #6b8092; line-height: 1.45; }
.rul-callout {
  display: flex; gap: 8px; align-items: flex-start; margin-top: 9px; background: var(--rk-gold-soft);
  border: 1px solid var(--rk-gold-border); border-radius: 9px; padding: 7px 10px;
  font-size: 0.75rem; color: #6c4f17; line-height: 1.45;
}
.rul-callout-k { flex: none; font-size: 0.58rem; font-weight: 800; letter-spacing: 0.07em; text-transform: uppercase; color: #8b6111; padding-top: 2px; }
.rul-cond { margin-bottom: 7px; }
.rul-kv-label, .rul-meta-label { font-size: 0.6rem; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase; color: #687d8f; margin-bottom: 1px; }
.rul-kv-val { font-size: 0.83rem; color: #25425a; line-height: 1.5; }
.rul-kv-hint { font-size: 0.68rem; color: #7b8d9c; margin-top: 2px; }
.rul-meta-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px 12px; }
.rul-meta-item { background: #f8fafb; border: 1px solid #e9eff2; border-radius: 8px; padding: 5px 9px 6px; min-width: 0; }
.rul-meta-value { font-size: 0.77rem; color: #29465e; line-height: 1.4; word-break: break-word; }
.rul-vector { border-radius: 10px; padding: 10px 12px; }
.rul-vector.ok { background: #f2faf7; border: 1px solid #bfe2d1; }
.rul-vector.bad { background: #f8fafb; border: 1px dashed #cbd9e1; }
.rul-vector-head { display: flex; align-items: center; gap: 9px; flex-wrap: wrap; margin-bottom: 7px; }
.rul-vector-status { font-size: 0.61rem; font-weight: 800; letter-spacing: 0.07em; text-transform: uppercase; border-radius: 999px; padding: 2px 8px; }
.rul-vector-status.ok { color: #0b6a4c; background: #dff1e8; border: 1px solid #b4dcc9; }
.rul-vector-status.bad { color: #5f7487; background: #eaf0f4; border: 1px solid #d3dfe6; }
.rul-vector-row { font-size: 0.84rem; color: #1b3a52; }
.rul-vector-row b { font-family: var(--rk-mono); font-size: 0.94rem; color: #0b6a59; }
.rul-vector-row span { margin-left: 4px; font-size: 0.69rem; color: #65798b; }
.rul-vector-dim { margin-left: auto; font-size: 0.71rem; color: #5c7487; }
.rul-vector-msg { font-size: 0.79rem; color: #4f677b; line-height: 1.5; }
.rul-vector-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 5px 12px; margin-bottom: 7px; }
.rul-vmeta { display: flex; flex-direction: column; gap: 1px; min-width: 0; }
.rul-vmeta span { font-size: 0.59rem; letter-spacing: 0.06em; text-transform: uppercase; color: #6b8092; font-weight: 800; }
.rul-vmeta b { font-size: 0.75rem; font-weight: 600; color: #2a475e; word-break: break-word; }
.rul-vmeta b.mono { font-family: var(--rk-mono); font-size: 0.69rem; }
.rul-checks { list-style: none; margin: 0 0 5px; padding: 0; display: grid; gap: 2px; }
.rul-checks li { display: flex; gap: 6px; font-size: 0.73rem; color: #34556c; line-height: 1.4; }
.rul-check { color: #0b7a58; font-weight: 800; }
.rul-reasons { margin: 0 0 5px; padding-left: 18px; font-size: 0.76rem; color: #684d41; line-height: 1.5; }

/* ---------- Empty states ---------- */
.rul-empty { background: #ffffff; border: 1px dashed #c9d9e1; border-radius: 12px; padding: 17px 17px 13px; }
.rul-empty-k { font-size: 0.88rem; font-weight: 700; color: #22405a; margin-bottom: 5px; }
.rul-empty p { font-size: 0.79rem; color: #566e82; line-height: 1.55; margin: 0 0 6px; }
.rul-empty-note { color: #7a8d9d !important; font-size: 0.73rem !important; }
.rul-empty-detail { min-height: 230px; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; }

/* ---------- Responsive ---------- */
@media (min-height: 860px) and (max-height: 999px) {
  [class*="st-key-entry_list_scroll"] { height: calc(100vh - 562px) !important; max-height: calc(100vh - 562px) !important; }
  [class*="st-key-detail_panel"] { height: calc(100vh - 450px) !important; max-height: calc(100vh - 450px) !important; }
}
@media (min-height: 1000px) and (max-height: 1180px) {
  [class*="st-key-entry_list_scroll"] { height: calc(100vh - 525px) !important; max-height: calc(100vh - 525px) !important; }
  [class*="st-key-detail_panel"] { height: calc(100vh - 413px) !important; max-height: calc(100vh - 413px) !important; }
}
@media (max-width: 1400px) {
  .rul-legend { grid-template-columns: repeat(4, minmax(0, 1fr)); }
}
@media (max-width: 1220px) {
  .rul-legend { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .rul-vector-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 960px) {
  .rul-topbar { flex-direction: column; gap: 6px; }
  .rul-top-chips { justify-content: flex-start; padding-top: 0; }
  .rul-meta-grid { grid-template-columns: 1fr; }
  .rul-legend { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
"""
