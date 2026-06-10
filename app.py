import streamlit as st
import json
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
import io

# ─────────────────────────────────────────────
# CONFIG & CONSTANTES
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="TREINE Coach",
    page_icon="⚡",
    layout="centered",
    initial_sidebar_state="collapsed",
)

ALFABETO = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
STORAGE_KEY = "treine_coach_premium_data"

EXERCICIOS_SUGERIDOS = [
    "Supino Reto","Supino Inclinado","Supino Declinado","Crossover","Peck Deck",
    "Puxada Alta","Puxada Fechada","Remada Curvada","Remada Unilateral","Remada Cavalinho",
    "Agachamento Livre","Leg Press 45","Cadeira Extensora","Mesa Flexora","Stiff",
    "Levantamento Terra","Hip Thrust","Afundo","Agachamento Búlgaro","Cadeira Abdutora",
    "Desenvolvimento","Elevação Lateral","Elevação Frontal","Encolhimento","Face Pull",
    "Rosca Direta","Rosca Alternada","Rosca Martelo","Rosca Scott","Rosca Concentrada",
    "Tríceps Pulley","Tríceps Testa","Mergulho","Extensão Overhead","Kickback",
    "Panturrilha em Pé","Panturrilha Sentado","Abdominal Crunch","Prancha","Oblíquo",
]

# ─────────────────────────────────────────────
# CSS MOBILE-FIRST (DESIGN SYSTEM TREINE)
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ── RESET & BASE ── */
*, *::before, *::after { box-sizing: border-box; }

html, body, [data-testid="stAppViewContainer"],
[data-testid="stMain"], .main { 
    background-color: #000000 !important; 
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
}

[data-testid="stHeader"] { background: #000 !important; border-bottom: 1px solid #1a1a1a; }
[data-testid="stSidebar"] { background: #0a0a0a !important; }
[data-testid="stToolbar"] { display: none; }
.block-container { padding: 0 !important; max-width: 100% !important; }
footer { display: none !important; }
#MainMenu { display: none !important; }

/* ── SCROLLBAR ── */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: #000; }
::-webkit-scrollbar-thumb { background: #333; border-radius: 2px; }

/* ── TYPOGRAPHY ── */
h1, h2, h3, h4 { color: #ffffff !important; font-family: 'Inter', sans-serif !important; }

/* ── STREAMLIT INPUT OVERRIDES ── */
.stTextInput > div > div > input,
.stNumberInput > div > div > input,
.stSelectbox > div > div,
.stTextArea > div > div > textarea {
    background-color: #111111 !important;
    border: 1px solid #2a2a2a !important;
    border-radius: 10px !important;
    color: #ffffff !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 15px !important;
    min-height: 48px !important;
    padding: 12px 14px !important;
    transition: border-color 0.2s ease !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #ccff00 !important;
    box-shadow: 0 0 0 2px rgba(204,255,0,0.1) !important;
    outline: none !important;
}
.stSelectbox > div > div:focus-within {
    border-color: #ccff00 !important;
}
.stTextInput label, .stNumberInput label,
.stSelectbox label, .stTextArea label,
.stCheckbox label {
    color: #888888 !important;
    font-size: 11px !important;
    font-weight: 700 !important;
    letter-spacing: 0.8px !important;
    text-transform: uppercase !important;
    font-family: 'Inter', sans-serif !important;
}

/* ── BUTTONS ── */
.stButton > button {
    background: #111111 !important;
    border: 1px solid #2a2a2a !important;
    border-radius: 10px !important;
    color: #ffffff !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 12px !important;
    font-weight: 700 !important;
    letter-spacing: 0.5px !important;
    min-height: 48px !important;
    transition: all 0.15s ease !important;
    text-transform: uppercase !important;
    width: 100% !important;
}
.stButton > button:hover {
    background: #1a1a1a !important;
    border-color: #444 !important;
}
.stButton > button:active { transform: scale(0.98) !important; }

/* ── TOGGLE / CHECKBOX ── */
.stCheckbox > label > span {
    color: #cccccc !important;
    font-size: 14px !important;
    text-transform: none !important;
    letter-spacing: 0 !important;
    font-weight: 500 !important;
}
[data-testid="stCheckbox"] input:checked + div {
    background-color: #ccff00 !important;
    border-color: #ccff00 !important;
}

/* ── DIVIDER ── */
hr { border: none !important; border-top: 1px solid #1a1a1a !important; margin: 4px 0 !important; }

/* ── METRIC ── */
[data-testid="stMetric"] { background: #111 !important; border-radius: 10px !important; padding: 12px !important; }
[data-testid="stMetricValue"] { color: #ccff00 !important; font-size: 22px !important; }
[data-testid="stMetricLabel"] { color: #666 !important; font-size: 11px !important; }

/* ── DOWNLOAD BUTTON ── */
[data-testid="stDownloadButton"] > button {
    background: #ccff00 !important;
    border: none !important;
    color: #000000 !important;
    font-size: 14px !important;
    font-weight: 800 !important;
    border-radius: 14px !important;
    min-height: 56px !important;
    letter-spacing: 1px !important;
}
[data-testid="stDownloadButton"] > button:hover { background: #d9ff33 !important; }

/* ── EXPANDER ── */
[data-testid="stExpander"] {
    background: #0d0d0d !important;
    border: 1px solid #1e1e1e !important;
    border-radius: 12px !important;
}
[data-testid="stExpander"] summary {
    color: #ffffff !important;
    font-weight: 700 !important;
    font-size: 13px !important;
    letter-spacing: 0.5px !important;
    padding: 14px 16px !important;
}
[data-testid="stExpander"] summary:hover { background: rgba(255,255,255,0.02) !important; }

/* ── SUCCESS/INFO ── */
.stSuccess { background: rgba(204,255,0,0.08) !important; border-left: 3px solid #ccff00 !important; border-radius: 8px !important; }
.stInfo { background: rgba(255,255,255,0.04) !important; border-left: 3px solid #333 !important; border-radius: 8px !important; }

/* ── NÚMERO DO STEP / BADGE ── */
.badge-letra {
    background: #ccff00;
    color: #000;
    font-size: 11px;
    font-weight: 900;
    letter-spacing: 1px;
    padding: 3px 9px;
    border-radius: 20px;
    display: inline-block;
}

/* ── CARDS ── */
.section-card {
    background: #0a0a0a;
    border: 1px solid #1c1c1c;
    border-radius: 16px;
    padding: 20px 18px;
    margin-bottom: 16px;
}
.section-title {
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: #666;
    margin-bottom: 16px;
    display: flex;
    align-items: center;
    gap: 8px;
}
.section-title::before {
    content: '';
    display: inline-block;
    width: 3px;
    height: 14px;
    background: #ccff00;
    border-radius: 2px;
}

.exercise-card {
    background: #111111;
    border: 1px solid #1e1e1e;
    border-radius: 12px;
    padding: 14px;
    margin-bottom: 10px;
}
.exercise-num {
    font-size: 10px;
    font-weight: 700;
    color: #444;
    letter-spacing: 0.5px;
    margin-bottom: 8px;
    text-transform: uppercase;
}
.preset-row {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 6px;
}
.stat-box {
    background: #111;
    border: 1px solid #222;
    border-radius: 10px;
    padding: 10px 8px;
    text-align: center;
}
.stat-val { font-size: 20px; font-weight: 800; color: #fff; }
.stat-lbl { font-size: 9px; color: #555; text-transform: uppercase; letter-spacing: 0.5px; margin-top: 2px; }

/* ── HEADER AREA ── */
.app-header {
    padding: 28px 20px 20px;
    background: #000;
    border-bottom: 1px solid #111;
    margin-bottom: 0;
}
.app-logo {
    font-size: 22px;
    font-weight: 900;
    letter-spacing: -0.5px;
    color: #fff;
}
.app-logo span { color: #ccff00; }
.app-sub {
    font-size: 12px;
    color: #555;
    letter-spacing: 0.5px;
    margin-top: 4px;
}
.save-pill {
    background: rgba(204,255,0,0.12);
    color: #ccff00;
    font-size: 10px;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 20px;
    letter-spacing: 0.5px;
    display: inline-block;
    margin-top: 8px;
}
.page-wrap { padding: 16px 16px 120px; max-width: 480px; margin: 0 auto; }
.fab-area {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    background: linear-gradient(to top, #000 70%, transparent);
    padding: 16px;
    z-index: 999;
    max-width: 480px;
    margin: 0 auto;
    left: 50%;
    transform: translateX(-50%);
}
@media (max-width: 500px) {
    .fab-area { max-width: 100%; left: 0; transform: none; }
}
.treino-header-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
}
.treino-title-badge {
    font-size: 13px;
    font-weight: 800;
    color: #fff;
    letter-spacing: 1px;
    text-transform: uppercase;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# SESSION STATE INIT
# ─────────────────────────────────────────────
def init_state():
    defaults = {
        "aluno_nome": "",
        "aluno_idade": "",
        "aluno_peso": "",
        "aluno_altura": "",
        "aluno_objetivo": "",
        "geral_frequencia": "",
        "geral_nivel": "Intermediário",
        "cardio_ativo": False,
        "cardio_frequencia": "",
        "cardio_tempo": "",
        "cardio_intensidade": "",
        "cardio_obs": "",
        "obs_gerais": "",
        "treinos": [
            {"letra": "A", "exercicios": [{"ex": "", "se": "", "re": "", "de": ""}] * 3},
            {"letra": "B", "exercicios": [{"ex": "", "se": "", "re": "", "de": ""}] * 3},
        ],
        "show_pdf_success": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()


# ─────────────────────────────────────────────
# FUNÇÕES DE DADOS
# ─────────────────────────────────────────────
def get_data_as_json():
    return json.dumps({
        "aluno": {
            "nome": st.session_state.aluno_nome,
            "idade": st.session_state.aluno_idade,
            "peso": st.session_state.aluno_peso,
            "altura": st.session_state.aluno_altura,
            "objetivo": st.session_state.aluno_objetivo,
        },
        "geral": {
            "frequencia": st.session_state.geral_frequencia,
            "nivel": st.session_state.geral_nivel,
        },
        "cardio": {
            "ativo": st.session_state.cardio_ativo,
            "frequencia": st.session_state.cardio_frequencia,
            "tempo": st.session_state.cardio_tempo,
            "intensidade": st.session_state.cardio_intensidade,
            "obs": st.session_state.cardio_obs,
        },
        "obsGerais": st.session_state.obs_gerais,
        "totalTreinos": len(st.session_state.treinos),
        "treinos": st.session_state.treinos,
    }, ensure_ascii=False, indent=2)

def apply_preset(n):
    treinos = []
    for i in range(n):
        treinos.append({
            "letra": ALFABETO[i],
            "exercicios": [{"ex": "", "se": "", "re": "", "de": ""}] * 3
        })
    st.session_state.treinos = treinos

def add_treino():
    n = len(st.session_state.treinos)
    if n < len(ALFABETO):
        st.session_state.treinos.append({
            "letra": ALFABETO[n],
            "exercicios": [{"ex": "", "se": "", "re": "", "de": ""}] * 3
        })

def clone_from_anterior(idx):
    if idx == 0:
        return
    st.session_state.treinos[idx]["exercicios"] = [
        dict(e) for e in st.session_state.treinos[idx - 1]["exercicios"]
    ]

def add_exercicio(treino_idx):
    st.session_state.treinos[treino_idx]["exercicios"].append(
        {"ex": "", "se": "", "re": "", "de": ""}
    )

def remove_exercicio(treino_idx, ex_idx):
    exs = st.session_state.treinos[treino_idx]["exercicios"]
    if len(exs) > 1:
        exs.pop(ex_idx)


# ─────────────────────────────────────────────
# GERADOR DE PDF
# ─────────────────────────────────────────────
def gerar_pdf():
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        leftMargin=18*mm, rightMargin=18*mm,
        topMargin=16*mm, bottomMargin=16*mm,
    )

    W = A4[0] - 36*mm  # usable width

    # ── Estilos ──
    styles = getSampleStyleSheet()

    s_title = ParagraphStyle("title",
        fontName="Helvetica-Bold", fontSize=18,
        textColor=colors.HexColor("#000000"),
        spaceAfter=2, leading=20)
    s_sub = ParagraphStyle("sub",
        fontName="Helvetica", fontSize=9,
        textColor=colors.HexColor("#666666"),
        spaceAfter=8)
    s_section = ParagraphStyle("section",
        fontName="Helvetica-Bold", fontSize=8,
        textColor=colors.HexColor("#000000"),
        spaceBefore=12, spaceAfter=6,
        leading=10, letterSpacing=1)
    s_body = ParagraphStyle("body",
        fontName="Helvetica", fontSize=9,
        textColor=colors.HexColor("#222222"),
        leading=14)
    s_label = ParagraphStyle("label",
        fontName="Helvetica-Bold", fontSize=7,
        textColor=colors.HexColor("#888888"),
        leading=10)
    s_value = ParagraphStyle("value",
        fontName="Helvetica", fontSize=9,
        textColor=colors.HexColor("#111111"),
        leading=12)
    s_obs = ParagraphStyle("obs",
        fontName="Helvetica", fontSize=9,
        textColor=colors.HexColor("#333333"),
        leading=14, spaceAfter=4)

    story = []

    # ── HEADER ──
    header_data = [
        [Paragraph("TREINE <font color='#555555'>COACH</font>", s_title),
         Paragraph(f"Ficha gerada em {datetime.now().strftime('%d/%m/%Y')}", s_label)]
    ]
    header_table = Table(header_data, colWidths=[W * 0.65, W * 0.35])
    header_table.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "BOTTOM"),
        ("ALIGN", (1,0), (1,0), "RIGHT"),
        ("LINEBELOW", (0,0), (-1,0), 1.5, colors.HexColor("#000000")),
        ("BOTTOMPADDING", (0,0), (-1,0), 8),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 10))

    # ── DADOS DO ALUNO ──
    nome = st.session_state.aluno_nome or "—"
    idade = st.session_state.aluno_idade or "—"
    peso = st.session_state.aluno_peso or "—"
    altura = st.session_state.aluno_altura or "—"
    objetivo = st.session_state.aluno_objetivo or "—"
    nivel = st.session_state.geral_nivel or "—"
    freq = st.session_state.geral_frequencia or "—"

    story.append(Paragraph("DADOS DO ALUNO", s_section))

    aluno_data = [
        [Paragraph("NOME", s_label), Paragraph("OBJETIVO", s_label),
         Paragraph("NÍVEL", s_label)],
        [Paragraph(nome.upper(), s_value), Paragraph(objetivo, s_value),
         Paragraph(nivel, s_value)],
        [Paragraph("IDADE", s_label), Paragraph("PESO", s_label),
         Paragraph("ALTURA", s_label)],
        [Paragraph(f"{idade} anos" if idade != "—" else "—", s_value),
         Paragraph(f"{peso} kg" if peso != "—" else "—", s_value),
         Paragraph(f"{altura} m" if altura != "—" else "—", s_value)],
        [Paragraph("FREQUÊNCIA SEMANAL", s_label), "", ""],
        [Paragraph(freq, s_value), "", ""],
    ]
    col_w = W / 3
    aluno_table = Table(aluno_data, colWidths=[col_w, col_w, col_w])
    aluno_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#F7F7F7")),
        ("ROWBACKGROUNDS", (0,0), (-1,-1),
         [colors.HexColor("#F2F2F2"), colors.HexColor("#FAFAFA"),
          colors.HexColor("#F2F2F2"), colors.HexColor("#FAFAFA"),
          colors.HexColor("#F2F2F2"), colors.HexColor("#FAFAFA")]),
        ("BOX", (0,0), (-1,-1), 0.5, colors.HexColor("#DDDDDD")),
        ("INNERGRID", (0,0), (-1,-1), 0.25, colors.HexColor("#E5E5E5")),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
        ("SPAN", (0,4), (2,4)),
        ("SPAN", (0,5), (2,5)),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(aluno_table)
    story.append(Spacer(1, 12))

    # ── TREINOS ──
    for treino in st.session_state.treinos:
        letra = treino["letra"]
        exercicios = treino["exercicios"]
        exercicios_validos = [e for e in exercicios if e.get("ex", "").strip()]

        if not exercicios_validos:
            continue

        story.append(Paragraph(f"DIVISÃO {letra}", s_section))

        header_ex = [
            Paragraph("EXERCÍCIO", s_label),
            Paragraph("SÉRIES", s_label),
            Paragraph("REPS", s_label),
            Paragraph("DESCANSO", s_label),
        ]
        rows = [header_ex]
        for e in exercicios_validos:
            rows.append([
                Paragraph(e.get("ex", "—"), s_body),
                Paragraph(e.get("se", "—") or "—", s_body),
                Paragraph(e.get("re", "—") or "—", s_body),
                Paragraph(e.get("de", "—") or "—", s_body),
            ])

        col_w_ex = [W * 0.46, W * 0.18, W * 0.18, W * 0.18]
        ex_table = Table(rows, colWidths=col_w_ex, repeatRows=1)
        ex_table.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#111111")),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTSIZE", (0,0), (-1,0), 7),
            ("ROWBACKGROUNDS", (0,1), (-1,-1),
             [colors.HexColor("#FFFFFF"), colors.HexColor("#F9F9F9")]),
            ("BOX", (0,0), (-1,-1), 0.5, colors.HexColor("#CCCCCC")),
            ("INNERGRID", (0,0), (-1,-1), 0.25, colors.HexColor("#E8E8E8")),
            ("TOPPADDING", (0,0), (-1,-1), 7),
            ("BOTTOMPADDING", (0,0), (-1,-1), 7),
            ("LEFTPADDING", (0,0), (-1,-1), 8),
            ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ]))
        story.append(ex_table)
        story.append(Spacer(1, 10))

    # ── CARDIO ──
    if st.session_state.cardio_ativo:
        story.append(Paragraph("PLANEJAMENTO DE CARDIO", s_section))
        cardio_data = [
            [Paragraph("FREQUÊNCIA", s_label), Paragraph("TEMPO", s_label),
             Paragraph("INTENSIDADE", s_label), Paragraph("OBSERVAÇÕES", s_label)],
            [Paragraph(st.session_state.cardio_frequencia or "—", s_body),
             Paragraph(st.session_state.cardio_tempo or "—", s_body),
             Paragraph(st.session_state.cardio_intensidade or "—", s_body),
             Paragraph(st.session_state.cardio_obs or "—", s_body)],
        ]
        col_w_c = [W * 0.22, W * 0.18, W * 0.22, W * 0.38]
        c_table = Table(cardio_data, colWidths=col_w_c)
        c_table.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#333333")),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("BACKGROUND", (0,1), (-1,1), colors.HexColor("#F7F7F7")),
            ("BOX", (0,0), (-1,-1), 0.5, colors.HexColor("#CCCCCC")),
            ("INNERGRID", (0,0), (-1,-1), 0.25, colors.HexColor("#E8E8E8")),
            ("TOPPADDING", (0,0), (-1,-1), 7),
            ("BOTTOMPADDING", (0,0), (-1,-1), 7),
            ("LEFTPADDING", (0,0), (-1,-1), 8),
        ]))
        story.append(c_table)
        story.append(Spacer(1, 10))

    # ── OBS GERAIS ──
    obs = st.session_state.obs_gerais
    if obs.strip():
        story.append(Paragraph("OBSERVAÇÕES DO COACH", s_section))
        obs_data = [[Paragraph(obs, s_obs)]]
        obs_table = Table(obs_data, colWidths=[W])
        obs_table.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#FAFAFA")),
            ("BOX", (0,0), (-1,-1), 0.5, colors.HexColor("#DDDDDD")),
            ("TOPPADDING", (0,0), (-1,-1), 10),
            ("BOTTOMPADDING", (0,0), (-1,-1), 10),
            ("LEFTPADDING", (0,0), (-1,-1), 10),
            ("RIGHTPADDING", (0,0), (-1,-1), 10),
        ]))
        story.append(obs_table)

    # ── RODAPÉ ──
    story.append(Spacer(1, 16))
    story.append(HRFlowable(width=W, thickness=0.5, color=colors.HexColor("#DDDDDD")))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "Gerado por TREINE Coach Premium · Personal Trainer",
        ParagraphStyle("footer", fontName="Helvetica", fontSize=7,
                       textColor=colors.HexColor("#AAAAAA"), alignment=TA_CENTER)
    ))

    doc.build(story)
    buf.seek(0)
    return buf.read()


# ─────────────────────────────────────────────
# RENDER PRINCIPAL
# ─────────────────────────────────────────────

# ── HEADER ──
st.markdown("""
<div class="app-header">
  <div class="app-logo">TREINE <span>COACH</span></div>
  <div class="app-sub">Ficha de Prescrição Avançada · v2.0 Mobile</div>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="page-wrap">', unsafe_allow_html=True)

# ──────────────────────────
# PRESETS ESTRUTURAIS
# ──────────────────────────
st.markdown("""
<div class="section-card">
  <div class="section-title">Presets Estruturais Rápidos</div>
</div>
""", unsafe_allow_html=True)

with st.container():
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        if st.button("AB", key="preset_2"):
            apply_preset(2)
            st.rerun()
    with c2:
        if st.button("ABC", key="preset_3"):
            apply_preset(3)
            st.rerun()
    with c3:
        if st.button("ABCD", key="preset_4"):
            apply_preset(4)
            st.rerun()
    with c4:
        if st.button("ABCDE", key="preset_5"):
            apply_preset(5)
            st.rerun()

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)


# ──────────────────────────
# DADOS DO ALUNO
# ──────────────────────────
with st.expander("👤  DADOS DO ALUNO", expanded=True):
    st.session_state.aluno_nome = st.text_input(
        "Nome do Aluno", value=st.session_state.aluno_nome,
        placeholder="Nome Completo", key="_nome"
    )
    c1, c2 = st.columns(2)
    with c1:
        st.session_state.aluno_idade = st.text_input(
            "Idade", value=st.session_state.aluno_idade,
            placeholder="Ex: 25", key="_idade"
        )
        st.session_state.aluno_peso = st.text_input(
            "Peso (kg)", value=st.session_state.aluno_peso,
            placeholder="Ex: 80", key="_peso"
        )
    with c2:
        st.session_state.aluno_altura = st.text_input(
            "Altura (m)", value=st.session_state.aluno_altura,
            placeholder="Ex: 1.75", key="_altura"
        )
        st.session_state.geral_nivel = st.selectbox(
            "Nível", ["Iniciante", "Intermediário", "Avançado"],
            index=["Iniciante", "Intermediário", "Avançado"].index(
                st.session_state.geral_nivel),
            key="_nivel"
        )
    st.session_state.aluno_objetivo = st.text_input(
        "Objetivo", value=st.session_state.aluno_objetivo,
        placeholder="Ex: Hipertrofia, Emagrecimento...", key="_objetivo"
    )
    st.session_state.geral_frequencia = st.text_input(
        "Frequência Semanal", value=st.session_state.geral_frequencia,
        placeholder="Ex: 5x na semana", key="_freq"
    )

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)


# ──────────────────────────
# DIVISÕES DE TREINO
# ──────────────────────────
st.markdown("""<div class="section-title" style="padding: 0 4px; margin-bottom: 12px;">
  ⚡&nbsp; DIVISÕES DE TREINO
</div>""", unsafe_allow_html=True)

for t_idx, treino in enumerate(st.session_state.treinos):
    letra = treino["letra"]

    with st.expander(f"TREINO {letra}  ·  {len(treino['exercicios'])} exercícios", expanded=True):

        # Botão Copiar do Anterior
        if t_idx > 0:
            if st.button(f"⬆ Copiar estrutura do Treino {ALFABETO[t_idx-1]}",
                         key=f"clone_{letra}"):
                clone_from_anterior(t_idx)
                st.rerun()

        # Cards de Exercícios
        for e_idx, ex in enumerate(treino["exercicios"]):
            st.markdown(f"""
            <div class="exercise-card">
              <div class="exercise-num">Exercício {e_idx + 1}</div>
            </div>
            """, unsafe_allow_html=True)

            # Nome do exercício (largura total)
            novo_ex = st.text_input(
                "Exercício",
                value=ex.get("ex", ""),
                placeholder="Nome do exercício...",
                key=f"ex_{letra}_{e_idx}_nome",
                label_visibility="collapsed"
            )

            # Séries | Reps | Descanso em 3 colunas
            c1, c2, c3 = st.columns(3)
            with c1:
                novo_se = st.text_input("Séries", value=ex.get("se", ""),
                    placeholder="4", key=f"ex_{letra}_{e_idx}_se")
            with c2:
                novo_re = st.text_input("Reps", value=ex.get("re", ""),
                    placeholder="12", key=f"ex_{letra}_{e_idx}_re")
            with c3:
                novo_de = st.text_input("Descanso", value=ex.get("de", ""),
                    placeholder="60s", key=f"ex_{letra}_{e_idx}_de")

            # Persistir alterações no state
            st.session_state.treinos[t_idx]["exercicios"][e_idx] = {
                "ex": novo_ex, "se": novo_se,
                "re": novo_re, "de": novo_de
            }

            # Botão remover (só se tiver mais de 1)
            if len(treino["exercicios"]) > 1:
                if st.button("✕ Remover", key=f"rem_{letra}_{e_idx}"):
                    remove_exercicio(t_idx, e_idx)
                    st.rerun()

            st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

        # Adicionar exercício
        if st.button(f"＋  Adicionar Exercício no Treino {letra}",
                     key=f"add_ex_{letra}"):
            add_exercicio(t_idx)
            st.rerun()

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

# Botão + Nova Divisão
if len(st.session_state.treinos) < len(ALFABETO):
    if st.button("＋  Nova Divisão de Treino", key="add_treino"):
        add_treino()
        st.rerun()

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)


# ──────────────────────────
# CARDIO
# ──────────────────────────
with st.expander("🏃  CARDIO / ATIVIDADE AERÓBICA", expanded=False):
    st.session_state.cardio_ativo = st.checkbox(
        "Incluir Cardio na prescrição",
        value=st.session_state.cardio_ativo,
        key="_cardio_ativo"
    )

    if st.session_state.cardio_ativo:
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            st.session_state.cardio_frequencia = st.text_input(
                "Frequência", value=st.session_state.cardio_frequencia,
                placeholder="Ex: 3x semana", key="_cf"
            )
            st.session_state.cardio_intensidade = st.text_input(
                "Intensidade", value=st.session_state.cardio_intensidade,
                placeholder="Ex: Moderada", key="_ci"
            )
        with c2:
            st.session_state.cardio_tempo = st.text_input(
                "Tempo", value=st.session_state.cardio_tempo,
                placeholder="Ex: 30 min", key="_ct"
            )
            st.session_state.cardio_obs = st.text_input(
                "Observação", value=st.session_state.cardio_obs,
                placeholder="Ex: Pós-treino", key="_co"
            )

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)


# ──────────────────────────
# OBS GERAIS
# ──────────────────────────
with st.expander("📝  OBSERVAÇÕES DO COACH", expanded=False):
    st.session_state.obs_gerais = st.text_area(
        "Instruções, observações e notas",
        value=st.session_state.obs_gerais,
        placeholder="Instruções adicionais de intensidade, rest-pause, macros, estratégias, etc...",
        height=120,
        key="_obs",
        label_visibility="collapsed"
    )

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)


# ──────────────────────────
# EXPORTAR JSON (BACKUP)
# ──────────────────────────
with st.expander("💾  BACKUP / RESTAURAR DADOS", expanded=False):
    st.markdown("""<p style='font-size:12px;color:#888;margin-bottom:12px'>
    Exporte um backup JSON para não perder a prescrição. Cole aqui para restaurar em outra sessão.
    </p>""", unsafe_allow_html=True)

    json_data = get_data_as_json()
    st.download_button(
        label="⬇ Exportar Backup JSON",
        data=json_data,
        file_name=f"backup_treine_{st.session_state.aluno_nome.replace(' ','_') or 'aluno'}.json",
        mime="application/json",
        key="dl_json"
    )

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    json_input = st.text_area(
        "Cole aqui um backup JSON para restaurar",
        placeholder='{"aluno": {...}, "treinos": [...]}',
        height=80,
        key="_json_restore",
        label_visibility="collapsed"
    )
    if st.button("↺ Restaurar do JSON", key="restore_btn"):
        try:
            d = json.loads(json_input)
            st.session_state.aluno_nome = d["aluno"].get("nome", "")
            st.session_state.aluno_idade = d["aluno"].get("idade", "")
            st.session_state.aluno_peso = d["aluno"].get("peso", "")
            st.session_state.aluno_altura = d["aluno"].get("altura", "")
            st.session_state.aluno_objetivo = d["aluno"].get("objetivo", "")
            st.session_state.geral_frequencia = d["geral"].get("frequencia", "")
            st.session_state.geral_nivel = d["geral"].get("nivel", "Intermediário")
            st.session_state.cardio_ativo = d["cardio"].get("ativo", False)
            st.session_state.cardio_frequencia = d["cardio"].get("frequencia", "")
            st.session_state.cardio_tempo = d["cardio"].get("tempo", "")
            st.session_state.cardio_intensidade = d["cardio"].get("intensidade", "")
            st.session_state.cardio_obs = d["cardio"].get("obs", "")
            st.session_state.obs_gerais = d.get("obsGerais", "")
            st.session_state.treinos = d.get("treinos", [])
            st.success("Dados restaurados com sucesso!")
            st.rerun()
        except Exception as e:
            st.error(f"JSON inválido: {e}")

st.markdown("<div style='height:80px'></div>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)  # fecha page-wrap


# ──────────────────────────
# FAB — GERAR PDF
# ──────────────────────────
st.markdown('<div class="fab-area">', unsafe_allow_html=True)

nome_arquivo = st.session_state.aluno_nome.replace(" ", "_") or "aluno"
pdf_bytes = gerar_pdf()

st.download_button(
    label="⚡  GERAR PDF OTIMIZADO",
    data=pdf_bytes,
    file_name=f"Ficha_{nome_arquivo}.pdf",
    mime="application/pdf",
    key="fab_pdf",
    use_container_width=True,
)

st.markdown("</div>", unsafe_allow_html=True)
