#!/usr/bin/env python3
"""
B612 Talent Passport — Dashboard Generator
==========================================
Lee los KPIs desde S3, genera insights con OpenAI GPT y produce
un archivo HTML standalone con Chart.js, filtros y exportación PDF.

Uso:
    python dashboard_generator.py
    python dashboard_generator.py --exec-date 2025-06-15
    python dashboard_generator.py --exec-date 2025-06-15 --output mi_dashboard.html

Requiere:
    - AWS credentials configuradas (aws configure o variables de entorno)
    - Variable de entorno OPENAI_API_KEY
    - pip install -r requirements.txt
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import boto3
import pandas as pd
import s3fs

try:
    from openai import OpenAI
except ImportError:
    print("ERROR: pip install openai")
    sys.exit(1)

# ── Configuración ──────────────────────────────────────────────────────────────
BUCKET         = "b612-data-lake"
REGION         = "us-east-1"
CURATED        = "curated"
RAW            = "raw"

DIMENSIONS = {
    "dim_technical":     {"label": "Excelencia Técnica",         "weight": 30, "color": "#6366f1"},
    "dim_delivery":      {"label": "Desempeño en Entrega",       "weight": 20, "color": "#22c55e"},
    "dim_collaboration": {"label": "Colaboración de Equipo",     "weight": 15, "color": "#f59e0b"},
    "dim_professional":  {"label": "Comportamiento Profesional", "weight": 10, "color": "#ec4899"},
    "dim_achievements":  {"label": "Logros y Reconocimientos",   "weight": 10, "color": "#14b8a6"},
    "dim_continuous":    {"label": "Mejora Continua",            "weight": 15, "color": "#f97316"},
}

OPENAI_MODEL   = "gpt-4o-mini"   # económico y suficiente para análisis de texto
OUTPUT_DEFAULT = "b612_dashboard.html"

# ── S3 / Parquet helpers ───────────────────────────────────────────────────────

def get_s3fs() -> s3fs.S3FileSystem:
    return s3fs.S3FileSystem(region_name=REGION)


def latest_exec_date(fs: s3fs.S3FileSystem, prefix: str) -> str | None:
    """Devuelve la partición exec_date más reciente bajo prefix."""
    try:
        entries = fs.ls(f"s3://{BUCKET}/{prefix}/", detail=False)
        dates = sorted(
            e.split("exec_date=")[-1].rstrip("/")
            for e in entries
            if "exec_date=" in e
        )
        return dates[-1] if dates else None
    except Exception as e:
        print(f"  [warn] No se pudo listar {prefix}: {e}")
        return None


def read_parquet(fs: s3fs.S3FileSystem, prefix: str, exec_date: str) -> pd.DataFrame:
    """Lee todos los archivos Parquet de una partición específica."""
    path = f"s3://{BUCKET}/{prefix}/exec_date={exec_date}/"
    try:
        df = pd.read_parquet(path, filesystem=fs)
        print(f"  ✓ {prefix.split('/')[-1]} → {len(df)} filas")
        return df
    except Exception as e:
        print(f"  [warn] Sin datos en {prefix} ({exec_date}): {e}")
        return pd.DataFrame()


def read_raw_csv(fs: s3fs.S3FileSystem, table: str, exec_date: str) -> pd.DataFrame:
    """Lee un CSV de la zona raw (extraído por Lambda)."""
    path = f"s3://{BUCKET}/{RAW}/{table}/exec_date={exec_date}/"
    try:
        files = fs.glob(f"{path}*.csv")
        if not files:
            return pd.DataFrame()
        dfs = [pd.read_csv(fs.open(f)) for f in files]
        df = pd.concat(dfs, ignore_index=True)
        print(f"  ✓ raw/{table} → {len(df)} filas")
        return df
    except Exception as e:
        print(f"  [warn] raw/{table}: {e}")
        return pd.DataFrame()


# ── Carga y merge de datos ─────────────────────────────────────────────────────

def load_dashboard_data(exec_date: str) -> pd.DataFrame:
    """
    Carga employment_score + info de coders/usuarios desde S3
    y devuelve un DataFrame listo para el dashboard.
    """
    fs = get_s3fs()

    print(f"\n📦 Cargando datos para exec_date={exec_date} ...")

    # Employment score (curated)
    scores = read_parquet(fs, f"{CURATED}/employment/employment_score", exec_date)
    if scores.empty:
        print("ERROR: No hay datos de employment_score para esa fecha.")
        sys.exit(1)

    # Coders + usuarios (raw) para obtener nombres y célula
    coders = read_raw_csv(fs, "coders", exec_date)
    users  = read_raw_csv(fs, "users",  exec_date)

    # Merge nombres
    if not users.empty and not coders.empty:
        users = users[["id", "first_name", "last_name", "email"]].rename(columns={"id": "user_id"})
        coders = coders[["id", "user_id", "clan_id"]].rename(columns={"id": "coder_id"})
        coder_info = coders.merge(users, on="user_id", how="left")
        coder_info["nombre"] = (
            coder_info["first_name"].fillna("") + " " + coder_info["last_name"].fillna("")
        ).str.strip()
        scores = scores.merge(
            coder_info[["coder_id", "nombre", "email", "clan_id"]],
            on="coder_id", how="left"
        )

    # Clan names (si existe tabla)
    clans = read_raw_csv(fs, "clans", exec_date)
    if not clans.empty and "clan_id" in scores.columns:
        clans = clans[["id", "name"]].rename(columns={"id": "clan_id", "name": "celula"})
        scores = scores.merge(clans, on="clan_id", how="left")

    # Fallbacks
    if "nombre" not in scores.columns:
        scores["nombre"] = "Coder #" + scores["coder_id"].astype(str)
    if "celula" not in scores.columns:
        scores["celula"] = "Sin célula"
    if "email" not in scores.columns:
        scores["email"] = ""

    # Normalizar nombres de columnas de dimensión
    dim_cols = list(DIMENSIONS.keys())
    for col in dim_cols:
        if col not in scores.columns:
            scores[col] = 0.0

    # Clasificación de empleabilidad
    def tier(score):
        if score >= 75: return "Alto"
        if score >= 50: return "Medio"
        return "Bajo"

    scores["employment_score"] = scores["employment_score"].fillna(0).round(1)
    scores["tier"] = scores["employment_score"].apply(tier)
    scores = scores.sort_values("employment_score", ascending=False).reset_index(drop=True)
    scores["rank"] = scores.index + 1

    return scores


# ── OpenAI insights ────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """
Eres un analista de talento experto en programas de formación de desarrolladores de software.
Tu tarea es analizar los KPIs de empleabilidad de un grupo de estudiantes (coders) de B612,
una plataforma Scrum + gamificación para desarrolladores en formación.

Los KPIs se organizan en 6 dimensiones:
- Excelencia Técnica (30%): calidad de evaluaciones técnicas y retrospectivas
- Desempeño en Entrega (20%): historias completadas, velocidad, predictibilidad
- Colaboración de Equipo (15%): peer reviews, participación en células
- Comportamiento Profesional (10%): asistencia, puntualidad, compromisos
- Logros y Reconocimientos (10%): roses recibidas, insignias, medallas
- Mejora Continua (15%): tendencia de crecimiento y auto-evaluación

El Employment Score es un composite ponderado de las 6 dimensiones en escala 0-100.
Tiers: Alto ≥75, Medio 50-74, Bajo <50.

Genera un análisis breve en HTML (sin <html>/<body>/<head>) con:
1. Resumen ejecutivo del grupo (2-3 oraciones)
2. Fortalezas del grupo
3. Áreas de mejora prioritarias
4. Reconocimiento a los top 3 performers (mencionarlos por nombre)
5. Una recomendación concreta para mejorar el Employment Score del grupo

Usa clases CSS: .insight-section, .insight-title, .highlight-good, .highlight-warn, .highlight-bad
Responde en español. Sé concreto, usa los datos provistos. Máximo 400 palabras.
"""

def generate_insights(data: pd.DataFrame) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("  [warn] OPENAI_API_KEY no configurada. Omitiendo insights de IA.")
        return "<p class='insight-warn'>Configure OPENAI_API_KEY para activar el análisis de IA.</p>"

    client = OpenAI(api_key=api_key)

    # Resumen compacto para no exceder tokens
    top3    = data.head(3)[["nombre", "employment_score", "celula"]].to_dict("records")
    bottom3 = data.tail(3)[["nombre", "employment_score", "celula"]].to_dict("records")
    dim_avg = {DIMENSIONS[c]["label"]: round(data[c].mean(), 1) for c in DIMENSIONS}
    celula_avg = (
        data.groupby("celula")["employment_score"]
        .mean().round(1).sort_values(ascending=False).to_dict()
    )
    stats = {
        "total_coders": len(data),
        "avg_employment_score": round(data["employment_score"].mean(), 1),
        "tiers": data["tier"].value_counts().to_dict(),
        "top_3": top3,
        "bottom_3": bottom3,
        "dimension_averages": dim_avg,
        "ranking_celulas": celula_avg,
    }

    user_msg = f"Datos del grupo:\n{json.dumps(stats, ensure_ascii=False, indent=2)}"

    print("  🤖 Generando insights con OpenAI...")
    try:
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",   "content": user_msg},
            ],
            temperature=0.7,
            max_tokens=600,
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"  [warn] OpenAI error: {e}")
        return f"<p class='insight-warn'>Error al generar insights: {e}</p>"


# ── HTML Generator ─────────────────────────────────────────────────────────────

def to_json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, default=str)


def generate_html(data: pd.DataFrame, insights: str, exec_date: str) -> str:
    # Preparar datos para JS
    students = []
    for _, row in data.iterrows():
        students.append({
            "rank":       int(row["rank"]),
            "coder_id":   str(row.get("coder_id", "")),
            "nombre":     str(row["nombre"]),
            "celula":     str(row["celula"]),
            "email":      str(row.get("email", "")),
            "score":      float(row["employment_score"]),
            "tier":       str(row["tier"]),
            "dims": {
                k: round(float(row.get(k, 0)), 1) for k in DIMENSIONS
            },
        })

    # Ranking por célula
    celula_ranks = (
        data.groupby("celula")["employment_score"]
        .agg(["mean", "count"])
        .round(1)
        .sort_values("mean", ascending=False)
        .reset_index()
        .rename(columns={"mean": "avg_score", "count": "n"})
        .to_dict("records")
    )

    # Histograma de distribución (bins de 10)
    hist_counts = [0] * 10
    for row in students:
        bucket = min(int(row["score"] // 10), 9)
        hist_counts[bucket] += 1

    dim_labels  = [v["label"]  for v in DIMENSIONS.values()]
    dim_weights = [v["weight"] for v in DIMENSIONS.values()]
    dim_colors  = [v["color"]  for v in DIMENSIONS.values()]
    dim_keys    = list(DIMENSIONS.keys())

    celulas     = sorted(data["celula"].unique().tolist())

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>B612 · Talent Passport Dashboard</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<style>
  :root {{
    --bg:       #0f172a;
    --surface:  #1e293b;
    --surface2: #273549;
    --border:   #334155;
    --accent:   #6366f1;
    --accent2:  #818cf8;
    --text:     #f1f5f9;
    --muted:    #94a3b8;
    --green:    #22c55e;
    --amber:    #f59e0b;
    --red:      #ef4444;
    --radius:   12px;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: var(--bg);
    color: var(--text);
    font-family: 'Segoe UI', system-ui, sans-serif;
    font-size: 14px;
    min-height: 100vh;
  }}

  /* ── Header ── */
  .header {{
    background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
    border-bottom: 1px solid var(--border);
    padding: 18px 28px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    position: sticky; top: 0; z-index: 100;
  }}
  .header-left h1 {{
    font-size: 20px;
    font-weight: 700;
    background: linear-gradient(90deg, #818cf8, #22c55e);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: -0.5px;
  }}
  .header-left span {{ color: var(--muted); font-size: 12px; margin-top: 2px; display: block; }}
  .btn {{
    background: var(--accent);
    color: #fff;
    border: none;
    padding: 8px 18px;
    border-radius: 8px;
    cursor: pointer;
    font-size: 13px;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    transition: background 0.2s;
  }}
  .btn:hover {{ background: var(--accent2); }}
  .btn-outline {{
    background: transparent;
    border: 1px solid var(--border);
    color: var(--muted);
  }}
  .btn-outline:hover {{ background: var(--surface2); color: var(--text); }}

  /* ── Layout ── */
  .layout {{
    display: grid;
    grid-template-columns: 220px 1fr;
    min-height: calc(100vh - 64px);
  }}

  /* ── Sidebar ── */
  .sidebar {{
    background: var(--surface);
    border-right: 1px solid var(--border);
    padding: 20px 16px;
    display: flex;
    flex-direction: column;
    gap: 20px;
  }}
  .sidebar h3 {{
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: var(--muted);
    margin-bottom: 4px;
  }}
  .filter-group {{ display: flex; flex-direction: column; gap: 8px; }}
  select, input[type=range] {{
    background: var(--surface2);
    border: 1px solid var(--border);
    color: var(--text);
    padding: 7px 10px;
    border-radius: 8px;
    font-size: 13px;
    width: 100%;
    outline: none;
  }}
  select:focus {{ border-color: var(--accent); }}
  .range-row {{ display: flex; justify-content: space-between; font-size: 12px; color: var(--muted); }}
  .sidebar-stats {{ background: var(--surface2); border-radius: var(--radius); padding: 14px; }}
  .sidebar-stats .stat {{ margin-bottom: 10px; }}
  .sidebar-stats .stat:last-child {{ margin-bottom: 0; }}
  .sidebar-stats .stat-val {{ font-size: 22px; font-weight: 700; color: var(--accent2); }}
  .sidebar-stats .stat-lbl {{ font-size: 11px; color: var(--muted); }}

  /* ── Main ── */
  .main {{ padding: 24px; overflow: auto; }}

  /* ── Cards ── */
  .cards {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 14px;
    margin-bottom: 24px;
  }}
  .card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 16px;
  }}
  .card-val {{ font-size: 28px; font-weight: 700; }}
  .card-lbl {{ font-size: 12px; color: var(--muted); margin-top: 4px; }}
  .card-sub {{ font-size: 11px; color: var(--accent2); margin-top: 6px; }}
  .green {{ color: var(--green); }}
  .amber {{ color: var(--amber); }}
  .red   {{ color: var(--red);   }}
  .indigo {{ color: var(--accent2); }}

  /* ── Charts grid ── */
  .charts-top {{
    display: grid;
    grid-template-columns: 1fr 320px;
    gap: 16px;
    margin-bottom: 20px;
  }}
  .charts-mid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
    margin-bottom: 20px;
  }}
  .chart-box {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 18px;
  }}
  .chart-box h4 {{
    font-size: 13px;
    font-weight: 600;
    color: var(--muted);
    margin-bottom: 14px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }}
  .chart-box canvas {{ max-height: 300px; }}
  .radar-selector {{
    margin-bottom: 10px;
    font-size: 12px;
    color: var(--muted);
  }}

  /* ── Tabla ── */
  .table-box {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 18px;
    margin-bottom: 20px;
  }}
  .table-header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 14px;
  }}
  .table-header h4 {{
    font-size: 13px;
    font-weight: 600;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }}
  .search-input {{
    background: var(--surface2);
    border: 1px solid var(--border);
    color: var(--text);
    padding: 6px 12px;
    border-radius: 8px;
    font-size: 13px;
    width: 200px;
    outline: none;
  }}
  .search-input:focus {{ border-color: var(--accent); }}
  .table-wrap {{ overflow-x: auto; }}
  table {{ width: 100%; border-collapse: collapse; }}
  thead th {{
    text-align: left;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    color: var(--muted);
    padding: 8px 10px;
    border-bottom: 1px solid var(--border);
    white-space: nowrap;
    cursor: pointer;
    user-select: none;
  }}
  thead th:hover {{ color: var(--text); }}
  tbody tr {{
    border-bottom: 1px solid var(--border);
    transition: background 0.15s;
    cursor: pointer;
  }}
  tbody tr:hover {{ background: var(--surface2); }}
  tbody tr.selected {{ background: rgba(99,102,241,0.15); }}
  tbody td {{ padding: 9px 10px; font-size: 13px; }}
  .badge {{
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 600;
  }}
  .badge-alto  {{ background: rgba(34,197,94,0.15);  color: var(--green); }}
  .badge-medio {{ background: rgba(245,158,11,0.15); color: var(--amber); }}
  .badge-bajo  {{ background: rgba(239,68,68,0.15);  color: var(--red);   }}
  .score-cell  {{ font-weight: 700; font-size: 15px; }}

  .dim-bar {{
    display: flex;
    align-items: center;
    gap: 6px;
  }}
  .dim-bar-fill {{
    height: 6px;
    border-radius: 3px;
    background: var(--accent);
    min-width: 2px;
  }}
  .dim-bar-val {{ font-size: 12px; color: var(--muted); min-width: 30px; }}

  /* ── Insights ── */
  .insights-box {{
    background: var(--surface);
    border: 1px solid var(--accent);
    border-radius: var(--radius);
    padding: 20px 24px;
    margin-bottom: 20px;
  }}
  .insights-box h4 {{
    font-size: 13px;
    font-weight: 600;
    color: var(--accent2);
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 14px;
    display: flex;
    align-items: center;
    gap: 8px;
  }}
  .insight-section {{ margin-bottom: 12px; }}
  .insight-title {{ font-weight: 600; color: var(--accent2); margin-bottom: 4px; }}
  .highlight-good {{ color: var(--green); }}
  .highlight-warn {{ color: var(--amber); }}
  .highlight-bad  {{ color: var(--red);   }}
  .insight-warn {{ color: var(--amber); font-style: italic; }}

  /* ── Print / PDF ── */
  @media print {{
    body {{ background: #fff; color: #000; }}
    .sidebar, .btn, .header .btn, .search-input {{ display: none !important; }}
    .layout {{ display: block; }}
    .main {{ padding: 10px; }}
    .header {{ position: static; background: #fff; border-bottom: 2px solid #000; }}
    .header-left h1 {{ -webkit-text-fill-color: #000; }}
    .card, .chart-box, .table-box, .insights-box {{
      background: #fff !important;
      border: 1px solid #ddd !important;
      break-inside: avoid;
    }}
    table {{ font-size: 10px; }}
    .charts-top, .charts-mid {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>

<!-- ── Header ── -->
<div class="header">
  <div class="header-left">
    <h1>⬡ B612 · Talent Passport Dashboard</h1>
    <span>Fecha de ejecución: {exec_date} &nbsp;·&nbsp; Generado: {datetime.now().strftime('%Y-%m-%d %H:%M')}</span>
  </div>
  <div style="display:flex;gap:10px;">
    <button class="btn btn-outline" onclick="resetFilters()">↺ Resetear filtros</button>
    <button class="btn" onclick="window.print()">⬇ Descargar PDF</button>
  </div>
</div>

<!-- ── Layout ── -->
<div class="layout">

  <!-- Sidebar filtros -->
  <aside class="sidebar">
    <div>
      <h3>Filtros</h3>
      <div class="filter-group">
        <label style="font-size:12px;color:var(--muted)">Célula</label>
        <select id="filterCelula" onchange="applyFilters()">
          <option value="">Todas las células</option>
          {chr(10).join(f'<option value="{c}">{c}</option>' for c in celulas)}
        </select>
      </div>
      <div class="filter-group" style="margin-top:14px">
        <label style="font-size:12px;color:var(--muted)">Score mínimo: <b id="minScoreVal">0</b></label>
        <input type="range" id="filterScore" min="0" max="100" value="0" step="5"
               oninput="document.getElementById('minScoreVal').textContent=this.value;applyFilters()">
        <div class="range-row"><span>0</span><span>100</span></div>
      </div>
      <div class="filter-group" style="margin-top:14px">
        <label style="font-size:12px;color:var(--muted)">Tier</label>
        <select id="filterTier" onchange="applyFilters()">
          <option value="">Todos</option>
          <option value="Alto">Alto (≥75)</option>
          <option value="Medio">Medio (50-74)</option>
          <option value="Bajo">Bajo (&lt;50)</option>
        </select>
      </div>
    </div>

    <div class="sidebar-stats">
      <div class="stat">
        <div class="stat-val indigo" id="sb-total">{len(students)}</div>
        <div class="stat-lbl">Estudiantes visibles</div>
      </div>
      <div class="stat">
        <div class="stat-val green" id="sb-avg">{round(data["employment_score"].mean(),1)}</div>
        <div class="stat-lbl">Score promedio</div>
      </div>
      <div class="stat">
        <div class="stat-val amber" id="sb-celulas">{len(celulas)}</div>
        <div class="stat-lbl">Células activas</div>
      </div>
    </div>
  </aside>

  <!-- Main content -->
  <main class="main">

    <!-- KPI Cards -->
    <div class="cards" id="cards-container">
      <div class="card">
        <div class="card-val indigo" id="c-total">{len(students)}</div>
        <div class="card-lbl">Total Estudiantes</div>
      </div>
      <div class="card">
        <div class="card-val green" id="c-avg">{round(data["employment_score"].mean(),1)}</div>
        <div class="card-lbl">Score Promedio</div>
        <div class="card-sub">Employment Score</div>
      </div>
      <div class="card">
        <div class="card-val green" id="c-top">{students[0]["score"] if students else 0}</div>
        <div class="card-lbl">Top Performer</div>
        <div class="card-sub" id="c-top-name">{students[0]["nombre"] if students else "—"}</div>
      </div>
      <div class="card">
        <div class="card-val amber" id="c-celula-top">{celula_ranks[0]["avg_score"] if celula_ranks else 0}</div>
        <div class="card-lbl">Célula Líder</div>
        <div class="card-sub" id="c-celula-top-name">{celula_ranks[0]["celula"] if celula_ranks else "—"}</div>
      </div>
      <div class="card">
        <div class="card-val green" id="c-alto">{data[data["tier"]=="Alto"].shape[0]}</div>
        <div class="card-lbl">Tier Alto (≥75)</div>
      </div>
      <div class="card">
        <div class="card-val red" id="c-bajo">{data[data["tier"]=="Bajo"].shape[0]}</div>
        <div class="card-lbl">Tier Bajo (&lt;50)</div>
      </div>
    </div>

    <!-- Charts: Ranking + Radar -->
    <div class="charts-top">
      <div class="chart-box">
        <h4>🏆 Ranking de Empleabilidad</h4>
        <canvas id="chartRanking"></canvas>
      </div>
      <div class="chart-box">
        <h4>🎯 Perfil por Dimensiones</h4>
        <div class="radar-selector" id="radar-label">Selecciona un estudiante en la tabla</div>
        <canvas id="chartRadar" style="max-height:260px"></canvas>
      </div>
    </div>

    <!-- Charts: Por célula + Distribución -->
    <div class="charts-mid">
      <div class="chart-box">
        <h4>🏢 Ranking por Célula (promedio)</h4>
        <canvas id="chartCelulas"></canvas>
      </div>
      <div class="chart-box">
        <h4>📊 Distribución de Scores</h4>
        <canvas id="chartDist"></canvas>
      </div>
    </div>

    <!-- Tabla detallada -->
    <div class="table-box">
      <div class="table-header">
        <h4>📋 Detalle por Estudiante</h4>
        <input class="search-input" type="text" id="tableSearch"
               placeholder="🔍 Buscar estudiante..."
               oninput="applyFilters()">
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th onclick="sortTable('rank')">#</th>
              <th onclick="sortTable('nombre')">Estudiante</th>
              <th onclick="sortTable('celula')">Célula</th>
              <th onclick="sortTable('score')">Score ▼</th>
              <th>Tier</th>
              {chr(10).join(f'<th onclick="sortTable(&quot;dim_{k}&quot;)">{v["label"][:10]}…</th>' for k, v in [(k, v) for k, v in DIMENSIONS.items()])}
            </tr>
          </thead>
          <tbody id="tableBody"></tbody>
        </table>
      </div>
      <div id="table-footer" style="margin-top:10px;font-size:12px;color:var(--muted);text-align:right;"></div>
    </div>

    <!-- Insights IA -->
    <div class="insights-box">
      <h4>💡 Análisis de Inteligencia Artificial</h4>
      <div id="ai-insights">{insights}</div>
    </div>

  </main>
</div>

<script>
// ── Data ──────────────────────────────────────────────────────────────────────
const ALL_STUDENTS = {to_json(students)};
const CELULA_RANKS = {to_json(celula_ranks)};
const HIST_COUNTS  = {to_json(hist_counts)};
const DIM_KEYS     = {to_json(dim_keys)};
const DIM_LABELS   = {to_json(dim_labels)};
const DIM_COLORS   = {to_json(dim_colors)};
const DIM_WEIGHTS  = {to_json(dim_weights)};

let filteredStudents = [...ALL_STUDENTS];
let sortKey = 'rank';
let sortAsc = true;
let selectedCoderId = null;

// ── Chart instances ───────────────────────────────────────────────────────────
const ctxRanking = document.getElementById('chartRanking').getContext('2d');
const ctxRadar   = document.getElementById('chartRadar').getContext('2d');
const ctxCelulas = document.getElementById('chartCelulas').getContext('2d');
const ctxDist    = document.getElementById('chartDist').getContext('2d');

Chart.defaults.color = '#94a3b8';
Chart.defaults.borderColor = '#334155';

const chartRanking = new Chart(ctxRanking, {{
  type: 'bar',
  data: {{ labels: [], datasets: [{{ data: [], backgroundColor: [], borderRadius: 4 }}] }},
  options: {{
    indexAxis: 'y',
    responsive: true,
    plugins: {{ legend: {{ display: false }}, tooltip: {{
      callbacks: {{
        label: ctx => ` Score: ${{ctx.parsed.x}}`,
        afterLabel: ctx => `Tier: ${{filteredStudents[ctx.dataIndex]?.tier}}`
      }}
    }} }},
    scales: {{
      x: {{ min: 0, max: 100, grid: {{ color: '#1e293b' }} }},
      y: {{ grid: {{ display: false }}, ticks: {{ font: {{ size: 11 }} }} }}
    }},
    onClick: (e, els) => {{
      if (els.length) selectStudent(filteredStudents[els[0].index]?.coder_id);
    }}
  }}
}});

const chartRadar = new Chart(ctxRadar, {{
  type: 'radar',
  data: {{
    labels: DIM_LABELS,
    datasets: [{{
      label: 'Dimensiones',
      data: new Array(6).fill(0),
      backgroundColor: 'rgba(99,102,241,0.15)',
      borderColor: '#6366f1',
      pointBackgroundColor: '#818cf8',
      pointRadius: 4,
    }}]
  }},
  options: {{
    responsive: true,
    scales: {{ r: {{
      min: 0, max: 100,
      ticks: {{ stepSize: 25, font: {{ size: 10 }} }},
      grid: {{ color: '#334155' }},
      pointLabels: {{ font: {{ size: 10 }} }}
    }} }},
    plugins: {{ legend: {{ display: false }} }}
  }}
}});

const chartCelulas = new Chart(ctxCelulas, {{
  type: 'bar',
  data: {{
    labels: CELULA_RANKS.map(c => c.celula),
    datasets: [{{
      label: 'Score promedio',
      data: CELULA_RANKS.map(c => c.avg_score),
      backgroundColor: CELULA_RANKS.map(c =>
        c.avg_score >= 75 ? 'rgba(34,197,94,0.7)' :
        c.avg_score >= 50 ? 'rgba(245,158,11,0.7)' :
                            'rgba(239,68,68,0.7)'
      ),
      borderRadius: 4,
    }}]
  }},
  options: {{
    responsive: true,
    plugins: {{ legend: {{ display: false }} }},
    scales: {{
      y: {{ min: 0, max: 100, grid: {{ color: '#1e293b' }} }},
      x: {{ grid: {{ display: false }} }}
    }}
  }}
}});

const chartDist = new Chart(ctxDist, {{
  type: 'bar',
  data: {{
    labels: ['0-9','10-19','20-29','30-39','40-49','50-59','60-69','70-79','80-89','90-100'],
    datasets: [{{
      label: 'Estudiantes',
      data: HIST_COUNTS,
      backgroundColor: [
        '#ef4444','#ef4444','#ef4444','#ef4444','#ef4444',
        '#f59e0b','#f59e0b','#f59e0b',
        '#22c55e','#22c55e'
      ],
      borderRadius: 4,
    }}]
  }},
  options: {{
    responsive: true,
    plugins: {{ legend: {{ display: false }} }},
    scales: {{
      y: {{ beginAtZero: true, ticks: {{ stepSize: 1 }}, grid: {{ color: '#1e293b' }} }},
      x: {{ grid: {{ display: false }} }}
    }}
  }}
}});

// ── Filtros y tabla ───────────────────────────────────────────────────────────
function applyFilters() {{
  const celula   = document.getElementById('filterCelula').value;
  const minScore = parseFloat(document.getElementById('filterScore').value);
  const tier     = document.getElementById('filterTier').value;
  const search   = document.getElementById('tableSearch').value.toLowerCase();

  filteredStudents = ALL_STUDENTS.filter(s =>
    (!celula   || s.celula === celula) &&
    s.score >= minScore &&
    (!tier     || s.tier === tier) &&
    (!search   || s.nombre.toLowerCase().includes(search) || s.celula.toLowerCase().includes(search))
  );

  // Ordenar
  filteredStudents.sort((a, b) => {{
    let av = a[sortKey] ?? a.dims?.[sortKey] ?? 0;
    let bv = b[sortKey] ?? b.dims?.[sortKey] ?? 0;
    if (typeof av === 'string') av = av.toLowerCase();
    if (typeof bv === 'string') bv = bv.toLowerCase();
    return sortAsc ? (av > bv ? 1 : -1) : (av < bv ? 1 : -1);
  }});

  renderTable();
  renderRankingChart();
  updateSidebarStats();
}}

function sortTable(key) {{
  if (sortKey === key) sortAsc = !sortAsc;
  else {{ sortKey = key; sortAsc = key === 'rank'; }}
  applyFilters();
}}

function renderTable() {{
  const tbody = document.getElementById('tableBody');
  const footer = document.getElementById('table-footer');
  tbody.innerHTML = filteredStudents.map(s => `
    <tr class="${{s.coder_id === selectedCoderId ? 'selected' : ''}}"
        onclick="selectStudent('${{s.coder_id}}')">
      <td style="color:var(--muted)">${{s.rank}}</td>
      <td><b>${{s.nombre}}</b><br><small style="color:var(--muted)">${{s.email}}</small></td>
      <td>${{s.celula}}</td>
      <td class="score-cell ${{s.tier === 'Alto' ? 'green' : s.tier === 'Medio' ? 'amber' : 'red'}}">
        ${{s.score}}
      </td>
      <td><span class="badge badge-${{s.tier.toLowerCase()}}">${{s.tier}}</span></td>
      ${{DIM_KEYS.map(k => `
        <td>
          <div class="dim-bar">
            <div class="dim-bar-fill" style="width:${{Math.round(s.dims[k] * 0.6)}}px;background:${{DIM_COLORS[DIM_KEYS.indexOf(k)]}}"></div>
            <span class="dim-bar-val">${{s.dims[k]}}</span>
          </div>
        </td>`).join('')}}
    </tr>
  `).join('');
  footer.textContent = `Mostrando ${{filteredStudents.length}} de ${{ALL_STUDENTS.length}} estudiantes`;
}}

function renderRankingChart() {{
  const top = filteredStudents.slice(0, 30); // máximo 30 para legibilidad
  chartRanking.data.labels   = top.map(s => s.nombre);
  chartRanking.data.datasets[0].data = top.map(s => s.score);
  chartRanking.data.datasets[0].backgroundColor = top.map(s =>
    s.tier === 'Alto'  ? 'rgba(34,197,94,0.75)'  :
    s.tier === 'Medio' ? 'rgba(245,158,11,0.75)' :
                         'rgba(239,68,68,0.75)'
  );
  chartRanking.update();
}}

function updateSidebarStats() {{
  const n = filteredStudents.length;
  const avg = n ? (filteredStudents.reduce((a,s) => a + s.score, 0) / n).toFixed(1) : 0;
  const celulas = new Set(filteredStudents.map(s => s.celula)).size;
  document.getElementById('sb-total').textContent  = n;
  document.getElementById('sb-avg').textContent    = avg;
  document.getElementById('sb-celulas').textContent = celulas;
  document.getElementById('c-total').textContent   = n;
  document.getElementById('c-avg').textContent     = avg;
  if (filteredStudents.length) {{
    document.getElementById('c-top').textContent      = filteredStudents[0].score;
    document.getElementById('c-top-name').textContent = filteredStudents[0].nombre;
  }}
}}

function selectStudent(coderId) {{
  selectedCoderId = coderId;
  const s = ALL_STUDENTS.find(x => x.coder_id === coderId);
  if (!s) return;

  // Actualizar radar
  chartRadar.data.datasets[0].data  = DIM_KEYS.map(k => s.dims[k]);
  chartRadar.data.datasets[0].label = s.nombre;
  chartRadar.update();
  document.getElementById('radar-label').textContent = `Perfil: ${{s.nombre}} (${{s.celula}})`;

  // Re-render tabla para marcar seleccionado
  renderTable();
  document.querySelectorAll('#tableBody tr').forEach((tr, i) => {{
    if (filteredStudents[i]?.coder_id === coderId) tr.scrollIntoView({{ block: 'nearest' }});
  }});
}}

function resetFilters() {{
  document.getElementById('filterCelula').value = '';
  document.getElementById('filterScore').value  = 0;
  document.getElementById('filterTier').value   = '';
  document.getElementById('tableSearch').value  = '';
  document.getElementById('minScoreVal').textContent = '0';
  applyFilters();
}}

// ── Init ──────────────────────────────────────────────────────────────────────
applyFilters();
if (ALL_STUDENTS.length) selectStudent(ALL_STUDENTS[0].coder_id);
</script>
</body>
</html>"""
    return html


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="B612 Dashboard Generator")
    parser.add_argument(
        "--exec-date",
        help="Fecha de ejecución (YYYY-MM-DD). Por defecto: última partición disponible en S3.",
    )
    parser.add_argument(
        "--output",
        default=OUTPUT_DEFAULT,
        help=f"Nombre del archivo HTML de salida (default: {OUTPUT_DEFAULT})",
    )
    parser.add_argument(
        "--no-ai",
        action="store_true",
        help="Omitir llamada a OpenAI (útil para pruebas o sin API key)",
    )
    args = parser.parse_args()

    # 1. Resolver exec_date
    if args.exec_date:
        exec_date = args.exec_date
    else:
        print("🔍 Buscando última partición en S3...")
        fs = get_s3fs()
        exec_date = latest_exec_date(fs, f"{CURATED}/employment/employment_score")
        if not exec_date:
            print("ERROR: No se encontraron particiones en S3. ¿Ya corrió el pipeline ETL?")
            sys.exit(1)
        print(f"  → Usando exec_date={exec_date}")

    # 2. Cargar datos
    data = load_dashboard_data(exec_date)
    print(f"  ✓ {len(data)} estudiantes cargados")

    # 3. Insights IA
    if args.no_ai:
        insights = "<p class='insight-warn'>Modo --no-ai activo. Insights de IA omitidos.</p>"
    else:
        insights = generate_insights(data)

    # 4. Generar HTML
    print("\n🎨 Generando dashboard HTML...")
    html = generate_html(data, insights, exec_date)

    # 5. Guardar
    output_path = Path(args.output)
    output_path.write_text(html, encoding="utf-8")
    size_kb = output_path.stat().st_size // 1024
    print(f"\n✅ Dashboard generado: {output_path.resolve()} ({size_kb} KB)")
    print(f"   Abre en tu navegador: file://{output_path.resolve()}")


if __name__ == "__main__":
    main()
