"""
B612 Talent Passport Analytics — Glue ETL Transform (PySpark)
--------------------------------------------------------------
Cada KPI escrito a S3 incluye columnas de metadatos:
  kpi_id        → identificador oficial del catálogo (ej. "KPI-001")
  kpi_name      → nombre descriptivo
  dimension     → dimensión del Employment Score
  source_tables → tablas OLTP de origen (linaje)
  formula       → descripción de la fórmula aplicada

Al final se escribe curated/kpi_lineage/ con el catálogo completo
de los 24 KPIs + sus tablas fuente, consumible directamente como
referencia de data lineage.
"""
import sys
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job
from pyspark.sql import functions as F, DataFrame
from pyspark.sql.window import Window
from pyspark.sql.types import DoubleType

# ─── Init ─────────────────────────────────────────────────────
args = getResolvedOptions(
    sys.argv, ["JOB_NAME", "S3_BUCKET", "execution_date"]
)
sc = SparkContext()
glue_ctx = GlueContext(sc)
spark = glue_ctx.spark_session
job = Job(glue_ctx)
job.init(args["JOB_NAME"], args)

BUCKET    = args["S3_BUCKET"]
EXEC_DATE = args["execution_date"]          # "YYYY-MM-DD"
year, month, day = EXEC_DATE.split("-")
PARTITION = f"year={year}/month={month}/day={day}"
RAW     = f"s3://{BUCKET}/raw"
CURATED = f"s3://{BUCKET}/curated/kpis"

print(f"[B612 Transform] exec_date={EXEC_DATE} | partition={PARTITION}")


# ══════════════════════════════════════════════════════════════
# CATÁLOGO DE KPIs — fuente única de verdad de metadatos
# Cada entrada define el id, nombre, dimensión, tablas fuente
# y fórmula en lenguaje natural.
# ══════════════════════════════════════════════════════════════
KPI_META = {
    # ── Dimensión: Student (auxiliar) ────────────────────────
    "dim_student": {
        "kpi_id":        "DIM-001",
        "kpi_name":      "Student Dimension",
        "dimension":     "Dimension",
        "source_tables": "users, coders, clans, cohorts, campuses",
        "formula":       "JOIN users → coders → clans → cohorts → campuses",
    },
    # ── Technical Excellence ──────────────────────────────────
    "kpi_001": {
        "kpi_id":        "KPI-001",
        "kpi_name":      "Technical Score",
        "dimension":     "Technical Excellence",
        "source_tables": "evaluations, evaluation_scores, evaluation_criteria",
        "formula":       "AVG(evaluation_scores.score * 20) donde evaluations.ceremony_type='retrospective'",
    },
    "kpi_002": {
        "kpi_id":        "KPI-002",
        "kpi_name":      "Competency Score",
        "dimension":     "Technical Excellence",
        "source_tables": "evaluations, evaluation_scores, evaluation_criteria",
        "formula":       "AVG(score * 20) agrupado por coder + criterio",
    },
    "kpi_003": {
        "kpi_id":        "KPI-003",
        "kpi_name":      "Evaluation Consistency",
        "dimension":     "Technical Excellence",
        "source_tables": "evaluations, evaluation_scores",
        "formula":       "100 - STDDEV(score * 20) por coder; mayor valor = mayor consistencia",
    },
    "kpi_004": {
        "kpi_id":        "KPI-004",
        "kpi_name":      "Technical Strength Index",
        "dimension":     "Technical Excellence",
        "source_tables": "evaluations, evaluation_scores, evaluation_criteria",
        "formula":       "COUNT(criterios con avg_score >= 85) por coder",
    },
    "kpi_005": {
        "kpi_id":        "KPI-005",
        "kpi_name":      "Technical Weakness Index",
        "dimension":     "Technical Excellence",
        "source_tables": "evaluations, evaluation_scores, evaluation_criteria",
        "formula":       "COUNT(criterios con avg_score < 70) por coder",
    },
    # ── Delivery Performance ──────────────────────────────────
    "kpi_006": {
        "kpi_id":        "KPI-006",
        "kpi_name":      "Throughput",
        "dimension":     "Delivery Performance",
        "source_tables": "user_stories, backlogs, projects, cell_assignments, sprints",
        "formula":       "AVG(COUNT(user_stories.kanban_status='done') por sprint) por coder",
    },
    "kpi_007": {
        "kpi_id":        "KPI-007",
        "kpi_name":      "Sprint Completion Rate",
        "dimension":     "Delivery Performance",
        "source_tables": "user_stories, backlogs, projects, cell_assignments",
        "formula":       "AVG(done / total_stories * 100) por sprint por coder",
    },
    "kpi_008_gap": {
        "kpi_id":        "KPI-008",
        "kpi_name":      "Lead Time (GAP)",
        "dimension":     "Delivery Performance",
        "source_tables": "user_stories — FALTAN columnas created_at / done_at",
        "formula":       "No computable: user_stories no tiene timestamps de cambio de estado",
    },
    "kpi_009_gap": {
        "kpi_id":        "KPI-009",
        "kpi_name":      "Cycle Time (GAP)",
        "dimension":     "Delivery Performance",
        "source_tables": "user_stories — FALTAN columnas in_progress_at / done_at",
        "formula":       "No computable: user_stories no tiene timestamps de cambio de estado",
    },
    "kpi_010": {
        "kpi_id":        "KPI-010",
        "kpi_name":      "Productivity Index",
        "dimension":     "Delivery Performance",
        "source_tables": "user_stories, backlogs, projects, cell_assignments, sprints",
        "formula":       "0.5 * norm(Throughput) + 0.5 * Sprint Completion Rate",
    },
    # ── Team Collaboration ────────────────────────────────────
    "kpi_011": {
        "kpi_id":        "KPI-011",
        "kpi_name":      "Collaboration Score",
        "dimension":     "Team Collaboration",
        "source_tables": "evaluations, evaluation_scores",
        "formula":       "AVG(score * 20) de evaluaciones peer (eval_type='peer', ceremony='retrospective')",
    },
    "kpi_012": {
        "kpi_id":        "KPI-012",
        "kpi_name":      "Team Diversity Index",
        "dimension":     "Team Collaboration",
        "source_tables": "cell_assignments",
        "formula":       "COUNT DISTINCT(cell_id) por coder donde status='confirmed'",
    },
    "kpi_013": {
        "kpi_id":        "KPI-013",
        "kpi_name":      "Participation Index",
        "dimension":     "Team Collaboration",
        "source_tables": "cell_assignments",
        "formula":       "COUNT DISTINCT(sprint_id) por coder donde status='confirmed'",
    },
    "kpi_014": {
        "kpi_id":        "KPI-014",
        "kpi_name":      "Peer Recognition",
        "dimension":     "Team Collaboration",
        "source_tables": "evaluations, evaluation_scores",
        "formula":       "COUNT(peer evaluations recibidas con score >= 80) por coder",
    },
    # ── Professional Behavior ─────────────────────────────────
    "kpi_015": {
        "kpi_id":        "KPI-015",
        "kpi_name":      "Performance Stability",
        "dimension":     "Professional Behavior",
        "source_tables": "evaluations, evaluation_scores",
        "formula":       "Derivado de KPI-003 Evaluation Consistency (100 - stddev)",
    },
    "kpi_016": {
        "kpi_id":        "KPI-016",
        "kpi_name":      "Participation Continuity",
        "dimension":     "Professional Behavior",
        "source_tables": "cell_assignments, sprints",
        "formula":       "(sprints_activos / total_sprints_activos) * 100 por coder",
    },
    "kpi_017": {
        "kpi_id":        "KPI-017",
        "kpi_name":      "Commitment Score",
        "dimension":     "Professional Behavior",
        "source_tables": "evaluations, evaluation_scores, cell_assignments, sprints",
        "formula":       "0.5 * Evaluation Consistency + 0.5 * Participation Continuity",
    },
    # ── Achievements & Recognition ────────────────────────────
    "kpi_018_019": {
        "kpi_id":        "KPI-018/019",
        "kpi_name":      "Achievement & Badge Count",
        "dimension":     "Achievements & Recognition",
        "source_tables": "coder_roses, roses",
        "formula":       "COUNT(roses recibidas) por coder via coder_roses JOIN roses",
    },
    "kpi_020": {
        "kpi_id":        "KPI-020",
        "kpi_name":      "Recognition Index",
        "dimension":     "Achievements & Recognition",
        "source_tables": "coder_roses, roses",
        "formula":       "MIN-MAX normalization de achievement_count a escala 0-100",
    },
    # ── Continuous Improvement ────────────────────────────────
    "kpi_021": {
        "kpi_id":        "KPI-021",
        "kpi_name":      "Technical Growth Rate",
        "dimension":     "Continuous Improvement",
        "source_tables": "evaluations, evaluation_scores, ceremonies",
        "formula":       "((last_score - first_score) / first_score) * 100; ordenado por ceremonies.date",
    },
    "kpi_022": {
        "kpi_id":        "KPI-022",
        "kpi_name":      "Productivity Growth Rate",
        "dimension":     "Continuous Improvement",
        "source_tables": "user_stories, backlogs, projects, cell_assignments, sprints",
        "formula":       "Comparación avg_throughput primera mitad vs segunda mitad de sprints",
    },
    "kpi_023_gap": {
        "kpi_id":        "KPI-023",
        "kpi_name":      "Trend Score (GAP)",
        "dimension":     "Continuous Improvement",
        "source_tables": "evaluations, evaluation_scores — requiere más historial",
        "formula":       "Pendiente regresión lineal — se activa con 3+ periodos acumulados en DW",
    },
    "kpi_024": {
        "kpi_id":        "KPI-024",
        "kpi_name":      "Continuous Improvement Score",
        "dimension":     "Continuous Improvement",
        "source_tables": "evaluations, evaluation_scores, ceremonies, user_stories, cell_assignments, sprints",
        "formula":       "0.6 * norm(Technical Growth Rate) + 0.4 * norm(Productivity Growth Rate)",
    },
    # ── Employment Score ──────────────────────────────────────
    "employment_score": {
        "kpi_id":        "ES-001",
        "kpi_name":      "Employment Score",
        "dimension":     "Employment Score",
        "source_tables": "users, coders, clans, cohorts, campuses, evaluations, evaluation_scores, "
                         "evaluation_criteria, user_stories, backlogs, projects, cell_assignments, "
                         "sprints, ceremonies, coder_roses, roses",
        "formula":       "30%*TechnicalExcellence + 20%*DeliveryPerformance + 15%*TeamCollaboration "
                         "+ 10%*ProfessionalBehavior + 10%*Achievements + 15%*ContinuousImprovement",
    },
}


# ─── Utilidades ───────────────────────────────────────────────
def read_csv(table: str) -> DataFrame:
    path = f"{RAW}/{table}/{PARTITION}/data.csv"
    return (spark.read
            .option("header", "true")
            .option("inferSchema", "true")
            .csv(path))


def min_max_norm(df: DataFrame, col_in: str,
                 col_out: str, scale: float = 100.0) -> DataFrame:
    """Normaliza col_in a [0, scale] usando min-max global."""
    stats = df.agg(
        F.min(col_in).alias("mn"),
        F.max(col_in).alias("mx")
    ).collect()[0]
    mn = float(stats["mn"] or 0)
    mx = float(stats["mx"] or 0)
    if mx == mn:
        return df.withColumn(col_out, F.lit(scale / 2.0))
    return df.withColumn(
        col_out,
        F.round(
            ((F.col(col_in).cast(DoubleType()) - mn) / (mx - mn)) * scale, 2
        )
    )


def save(df: DataFrame, domain: str, kpi_file: str,
         meta_key: str = None) -> DataFrame:
    """
    Escribe el DataFrame como Parquet en curated/.
    Si meta_key está en KPI_META, inyecta columnas de identidad/linaje
    antes de escribir para que cualquier consumidor sepa qué KPI es
    y de qué tablas proviene.
    """
    if meta_key and meta_key in KPI_META:
        m = KPI_META[meta_key]
        df = (df
              .withColumn("kpi_id",        F.lit(m["kpi_id"]))
              .withColumn("kpi_name",      F.lit(m["kpi_name"]))
              .withColumn("dimension",     F.lit(m["dimension"]))
              .withColumn("source_tables", F.lit(m["source_tables"]))
              .withColumn("formula",       F.lit(m["formula"])))

    path = f"{CURATED}/{domain}/{kpi_file}/exec_date={EXEC_DATE}/"
    df.write.mode("overwrite").parquet(path)
    count = df.count()

    meta_tag = f" [{KPI_META[meta_key]['kpi_id']}]" if meta_key else ""
    print(f"  [✓]{meta_tag} {domain}/{kpi_file} → {count} registros")
    return df


# ─── Lectura de tablas crudas ─────────────────────────────────
users         = read_csv("users")
coders        = read_csv("coders")
campuses      = read_csv("campuses")
cohorts       = read_csv("cohorts")
clans         = read_csv("clans")
sprints       = read_csv("sprints")
cell_assign   = read_csv("cell_assignments")
projects      = read_csv("projects")
backlogs      = read_csv("backlogs")
user_stories  = read_csv("user_stories")
ceremonies    = read_csv("ceremonies")
eval_criteria = read_csv("evaluation_criteria")
evaluations   = read_csv("evaluations")
eval_scores   = read_csv("evaluation_scores")
roses         = read_csv("roses")
coder_roses   = read_csv("coder_roses")

# ─── Dimensión: Estudiante ────────────────────────────────────
dim_student = (
    coders.alias("cd")
    .join(users.alias("u"),     F.col("cd.user_id")   == F.col("u.id"),  "left")
    .join(clans.alias("cl"),    F.col("cd.clan_id")   == F.col("cl.id"), "left")
    .join(cohorts.alias("co"),  F.col("cl.cohort_id") == F.col("co.id"), "left")
    .join(campuses.alias("ca"), F.col("co.campus_id") == F.col("ca.id"), "left")
    .select(
        F.col("cd.user_id").alias("coder_id"),
        F.col("u.first_name"),
        F.col("u.last_name"),
        F.col("u.email"),
        F.col("u.status").alias("student_status"),
        F.col("cl.name").alias("clan_name"),
        F.col("co.name").alias("cohort_name"),
        F.col("ca.name").alias("campus_name"),
    )
)
save(dim_student, "dimensions", "dim_student", meta_key="dim_student")

# Solo asignaciones confirmadas
confirmed = cell_assign.filter(F.col("status") == "confirmed")


# ══════════════════════════════════════════════════════════════
# DIMENSIÓN 1: TECHNICAL EXCELLENCE  (30%)
# Fuente principal: evaluations + evaluation_scores + evaluation_criteria
# Tipo de evaluación: retrospective → user_id = coder evaluado
# ══════════════════════════════════════════════════════════════
print("\n[1] Technical Excellence")

retro_ev = (evaluations
            .filter(F.col("ceremony_type") == "retrospective")
            .filter(F.col("user_id").isNotNull()))

tech_raw = (
    eval_scores.alias("es")
    .join(retro_ev.alias("ev"),
          F.col("es.evaluation_id") == F.col("ev.id"), "inner")
    .join(eval_criteria.alias("ec"),
          F.col("es.criterion_id") == F.col("ec.id"), "left")
    .select(
        F.col("ev.user_id").alias("coder_id"),
        F.col("ec.name").alias("criterion"),
        (F.col("es.score").cast(DoubleType()) * 20).alias("score_100"),
    )
)

# KPI-001
kpi_001 = (tech_raw
           .groupBy("coder_id")
           .agg(
               F.round(F.avg("score_100"), 2).alias("technical_score"),
               F.count("*").alias("total_evaluations"),
           ))
save(kpi_001, "technical_excellence", "kpi_001_technical_score", "kpi_001")

# KPI-002
kpi_002 = (tech_raw
           .groupBy("coder_id", "criterion")
           .agg(F.round(F.avg("score_100"), 2).alias("competency_score")))
save(kpi_002, "technical_excellence", "kpi_002_competency_score", "kpi_002")

# KPI-003
kpi_003 = (tech_raw
           .groupBy("coder_id")
           .agg(F.round(F.stddev("score_100"), 2).alias("score_stddev"))
           .withColumn(
               "evaluation_consistency",
               F.round(F.greatest(F.lit(0.0),
                                  F.lit(100.0) - F.col("score_stddev")), 2)
           )
           .select("coder_id", "score_stddev", "evaluation_consistency"))
save(kpi_003, "technical_excellence", "kpi_003_evaluation_consistency", "kpi_003")

criterion_avg = (tech_raw
                 .groupBy("coder_id", "criterion")
                 .agg(F.avg("score_100").alias("avg_score")))

# KPI-004
kpi_004 = (criterion_avg.filter(F.col("avg_score") >= 85)
           .groupBy("coder_id")
           .agg(F.count("*").alias("strength_index")))
save(kpi_004, "technical_excellence", "kpi_004_strength_index", "kpi_004")

# KPI-005
kpi_005 = (criterion_avg.filter(F.col("avg_score") < 70)
           .groupBy("coder_id")
           .agg(F.count("*").alias("weakness_index")))
save(kpi_005, "technical_excellence", "kpi_005_weakness_index", "kpi_005")

# Score agregado para Employment Score
tech_excellence_agg = (
    kpi_001.join(kpi_003.select("coder_id", "evaluation_consistency"),
                 "coder_id", "left")
    .withColumn(
        "technical_excellence_score",
        F.round(
            F.coalesce(F.col("technical_score"),        F.lit(0.0))  * 0.70 +
            F.coalesce(F.col("evaluation_consistency"), F.lit(50.0)) * 0.30,
            2
        )
    )
    .select("coder_id", "technical_excellence_score")
)


# ══════════════════════════════════════════════════════════════
# DIMENSIÓN 2: DELIVERY PERFORMANCE  (20%)
# Fuente: user_stories → backlogs → projects → cell_assignments → sprints
# ══════════════════════════════════════════════════════════════
print("\n[2] Delivery Performance")

stories_base = (
    user_stories.alias("us")
    .join(backlogs.alias("bl"),
          F.col("us.backlog_id") == F.col("bl.id"), "left")
    .join(projects.alias("pj"),
          F.col("bl.project_id") == F.col("pj.id"), "left")
    .join(confirmed.alias("ca"),
          (F.col("us.assignee_coder_id") == F.col("ca.coder_id")) &
          (F.col("pj.cell_id")           == F.col("ca.cell_id")),
          "left")
    .select(
        F.col("us.assignee_coder_id").alias("coder_id"),
        F.col("ca.sprint_id"),
        F.col("us.kanban_status"),
    )
    .filter(F.col("coder_id").isNotNull())
    .filter(F.col("sprint_id").isNotNull())
)

per_sprint = (
    stories_base
    .groupBy("coder_id", "sprint_id")
    .agg(
        F.count(F.when(F.col("kanban_status") == "done", 1)).alias("done"),
        F.count("*").alias("total")
    )
)

# KPI-006
kpi_006 = (per_sprint
           .groupBy("coder_id")
           .agg(
               F.round(F.avg("done"), 2).alias("avg_throughput"),
               F.sum("done").alias("total_done"),
               F.count("sprint_id").alias("sprints_count"),
           ))
save(kpi_006, "delivery_performance", "kpi_006_throughput", "kpi_006")

# KPI-007
kpi_007 = (
    per_sprint
    .withColumn("rate",
                F.when(F.col("total") > 0,
                       (F.col("done") / F.col("total")) * 100
                ).otherwise(F.lit(0.0)))
    .groupBy("coder_id")
    .agg(F.round(F.avg("rate"), 2).alias("sprint_completion_rate"))
)
save(kpi_007, "delivery_performance", "kpi_007_sprint_completion_rate", "kpi_007")

# KPI-008 / KPI-009: GAP documentado en KPI_META["kpi_008_gap"] / ["kpi_009_gap"]

# KPI-010
kpi_010_base = kpi_006.join(kpi_007, "coder_id", "left")
kpi_010_base = min_max_norm(kpi_010_base, "avg_throughput", "throughput_norm")
kpi_010 = (
    kpi_010_base
    .withColumn(
        "productivity_index",
        F.round(
            F.coalesce(F.col("throughput_norm"),        F.lit(0.0)) * 0.50 +
            F.coalesce(F.col("sprint_completion_rate"), F.lit(0.0)) * 0.50,
            2
        )
    )
    .select("coder_id", "avg_throughput", "sprint_completion_rate",
            "throughput_norm", "productivity_index")
)
save(kpi_010, "delivery_performance", "kpi_010_productivity_index", "kpi_010")

delivery_agg = (kpi_010
                .withColumnRenamed("productivity_index", "delivery_performance_score")
                .select("coder_id", "delivery_performance_score"))


# ══════════════════════════════════════════════════════════════
# DIMENSIÓN 3: TEAM COLLABORATION  (15%)
# Fuente peer reviews: evaluations (eval_type='peer') + evaluation_scores
# Fuente diversidad: cell_assignments
# ══════════════════════════════════════════════════════════════
print("\n[3] Team Collaboration")

peer_ev = (evaluations
           .filter(F.col("ceremony_type") == "retrospective")
           .filter(F.col("eval_type")     == "peer")
           .filter(F.col("user_id").isNotNull()))

peer_scores = (
    eval_scores.alias("es")
    .join(peer_ev.alias("pev"),
          F.col("es.evaluation_id") == F.col("pev.id"), "inner")
    .select(
        F.col("pev.user_id").alias("coder_id"),
        (F.col("es.score").cast(DoubleType()) * 20).alias("score_100"),
    )
)

# KPI-011
kpi_011 = (peer_scores
           .groupBy("coder_id")
           .agg(
               F.round(F.avg("score_100"), 2).alias("collaboration_score"),
               F.count("*").alias("peer_reviews_received"),
           ))
save(kpi_011, "team_collaboration", "kpi_011_collaboration_score", "kpi_011")

# KPI-012
kpi_012 = (confirmed
           .groupBy("coder_id")
           .agg(F.countDistinct("cell_id").alias("team_diversity_index")))
save(kpi_012, "team_collaboration", "kpi_012_team_diversity_index", "kpi_012")

# KPI-013
kpi_013 = (confirmed
           .groupBy("coder_id")
           .agg(F.countDistinct("sprint_id").alias("participation_index")))
save(kpi_013, "team_collaboration", "kpi_013_participation_index", "kpi_013")

# KPI-014
kpi_014 = (peer_scores
           .filter(F.col("score_100") >= 80)
           .groupBy("coder_id")
           .agg(F.count("*").alias("peer_recognition")))
save(kpi_014, "team_collaboration", "kpi_014_peer_recognition", "kpi_014")

collab_base = (
    dim_student.select("coder_id")
    .join(kpi_011, "coder_id", "left")
    .join(kpi_012, "coder_id", "left")
    .join(kpi_013, "coder_id", "left")
)
collab_base = min_max_norm(collab_base, "team_diversity_index", "diversity_norm")
collab_base = min_max_norm(collab_base, "participation_index",  "part_norm")

collab_agg = (
    collab_base
    .withColumn(
        "team_collaboration_score",
        F.round(
            F.coalesce(F.col("collaboration_score"), F.lit(0.0)) * 0.50 +
            F.coalesce(F.col("diversity_norm"),       F.lit(0.0)) * 0.25 +
            F.coalesce(F.col("part_norm"),            F.lit(0.0)) * 0.25,
            2
        )
    )
    .select("coder_id", "team_collaboration_score")
)


# ══════════════════════════════════════════════════════════════
# DIMENSIÓN 4: PROFESSIONAL BEHAVIOR  (10%)
# Fuente: evaluations + evaluation_scores (consistencia)
#         cell_assignments + sprints (continuidad)
# ══════════════════════════════════════════════════════════════
print("\n[4] Professional Behavior")

total_active_sprints = int(
    sprints.filter(~F.col("status").isin("cancelled", "")).count()
) or 1

# KPI-015 = derivado de KPI-003 (evaluation_consistency)
# KPI-016
kpi_016 = (
    confirmed
    .groupBy("coder_id")
    .agg(F.countDistinct("sprint_id").alias("sprints_active"))
    .withColumn(
        "participation_continuity",
        F.round(
            (F.col("sprints_active") / F.lit(total_active_sprints)) * 100, 2
        )
    )
)
save(kpi_016, "professional_behavior", "kpi_016_participation_continuity", "kpi_016")

# KPI-017
prof_agg = (
    dim_student.select("coder_id")
    .join(kpi_003.select("coder_id", "evaluation_consistency"), "coder_id", "left")
    .join(kpi_016.select("coder_id", "participation_continuity"), "coder_id", "left")
    .withColumn(
        "professional_behavior_score",
        F.round(
            F.coalesce(F.col("evaluation_consistency"),   F.lit(50.0)) * 0.50 +
            F.coalesce(F.col("participation_continuity"), F.lit(0.0))  * 0.50,
            2
        )
    )
    .select("coder_id", "professional_behavior_score")
)
save(prof_agg, "professional_behavior", "kpi_017_commitment_score", "kpi_017")


# ══════════════════════════════════════════════════════════════
# DIMENSIÓN 5: ACHIEVEMENTS & RECOGNITION  (10%)
# Fuente: coder_roses JOIN roses
# ══════════════════════════════════════════════════════════════
print("\n[5] Achievements & Recognition")

rose_base = (
    coder_roses.alias("cr")
    .join(roses.alias("r"), F.col("cr.rose_id") == F.col("r.id"), "left")
    .groupBy("cr.coder_id")
    .agg(F.count("*").alias("rose_count"))
)

kpi_018 = (
    dim_student.select("coder_id")
    .join(rose_base, "coder_id", "left")
    .withColumn("achievement_count",
                F.coalesce(F.col("rose_count"), F.lit(0)))
    .select("coder_id", "achievement_count")
)
save(kpi_018, "achievements_recognition", "kpi_018_019_achievement_count", "kpi_018_019")

kpi_020 = min_max_norm(kpi_018, "achievement_count", "recognition_index")
save(kpi_020.select("coder_id", "recognition_index"),
     "achievements_recognition", "kpi_020_recognition_index", "kpi_020")

achiev_agg = kpi_020.select(
    "coder_id", F.col("recognition_index").alias("achievements_score")
)


# ══════════════════════════════════════════════════════════════
# DIMENSIÓN 6: CONTINUOUS IMPROVEMENT  (15%)
# Fuente técnica: evaluations + evaluation_scores + ceremonies (proxy fecha)
# Fuente productividad: user_stories + sprints (throughput por periodo)
# ══════════════════════════════════════════════════════════════
print("\n[6] Continuous Improvement")

tech_dated = (
    tech_raw.alias("tr")
    .join(retro_ev.alias("ev"),
          F.col("tr.coder_id") == F.col("ev.user_id"), "left")
    .join(
        ceremonies.filter(F.col("date").isNotNull()).alias("ce"),
        F.col("ev.id") == F.col("ce.id"), "left"
    )
    .select(
        F.col("tr.coder_id"),
        F.col("tr.score_100"),
        F.col("ce.date").alias("eval_date"),
    )
    .filter(F.col("eval_date").isNotNull())
)

w_asc  = Window.partitionBy("coder_id").orderBy("eval_date")
w_desc = Window.partitionBy("coder_id").orderBy(F.desc("eval_date"))

scored = (tech_dated
          .withColumn("rn_asc",  F.row_number().over(w_asc))
          .withColumn("rn_desc", F.row_number().over(w_desc)))

first_tech = (scored.filter(F.col("rn_asc")  == 1)
              .select("coder_id", F.col("score_100").alias("first_score")))
last_tech  = (scored.filter(F.col("rn_desc") == 1)
              .select("coder_id", F.col("score_100").alias("last_score")))

# KPI-021
kpi_021 = (
    first_tech.join(last_tech, "coder_id", "inner")
    .withColumn(
        "technical_growth_rate",
        F.round(
            F.when(F.col("first_score") > 0,
                   ((F.col("last_score") - F.col("first_score"))
                    / F.col("first_score")) * 100
                   ).otherwise(F.lit(0.0)),
            2
        )
    )
    .select("coder_id", "first_score", "last_score", "technical_growth_rate")
)
save(kpi_021, "continuous_improvement", "kpi_021_technical_growth_rate", "kpi_021")

# KPI-022
sprint_num = (
    per_sprint.alias("ps")
    .join(sprints.alias("sp"),
          F.col("ps.sprint_id") == F.col("sp.id"), "left")
    .select("ps.coder_id", "ps.sprint_id", "ps.done",
            F.col("sp.number").alias("sprint_num"))
)

sprint_bounds = (sprint_num
                 .groupBy("coder_id")
                 .agg(F.min("sprint_num").alias("mn"),
                      F.max("sprint_num").alias("mx")))

kpi_022 = (
    sprint_num
    .join(sprint_bounds, "coder_id", "left")
    .withColumn("midpoint", (F.col("mn") + F.col("mx")) / 2.0)
    .withColumn("period",
                F.when(F.col("sprint_num") <= F.col("midpoint"), "first")
                 .otherwise("second"))
    .groupBy("coder_id", "period")
    .agg(F.avg("done").alias("avg_done"))
    .groupBy("coder_id")
    .pivot("period", ["first", "second"])
    .agg(F.first("avg_done"))
    .withColumn(
        "productivity_growth_rate",
        F.round(
            F.when(
                F.col("first").isNotNull() & (F.col("first") > 0),
                ((F.col("second") - F.col("first")) / F.col("first")) * 100
            ).otherwise(F.lit(0.0)),
            2
        )
    )
    .select("coder_id", "productivity_growth_rate")
)
save(kpi_022, "continuous_improvement", "kpi_022_productivity_growth_rate", "kpi_022")

# KPI-023: Trend Score — GAP (documentado en KPI_META)

# KPI-024
ci_base = (
    dim_student.select("coder_id")
    .join(kpi_021.select("coder_id", "technical_growth_rate"),  "coder_id", "left")
    .join(kpi_022,                                              "coder_id", "left")
)
ci_base = min_max_norm(ci_base, "technical_growth_rate",   "tech_growth_norm")
ci_base = min_max_norm(ci_base, "productivity_growth_rate", "prod_growth_norm")

ci_agg = (
    ci_base
    .withColumn(
        "continuous_improvement_score",
        F.round(
            F.coalesce(F.col("tech_growth_norm"), F.lit(50.0)) * 0.60 +
            F.coalesce(F.col("prod_growth_norm"), F.lit(50.0)) * 0.40,
            2
        )
    )
    .select("coder_id", "continuous_improvement_score")
)
save(ci_agg, "continuous_improvement", "kpi_024_ci_score", "kpi_024")


# ══════════════════════════════════════════════════════════════
# EMPLOYMENT SCORE FINAL
# ══════════════════════════════════════════════════════════════
print("\n[Employment Score]")

W = {
    "technical":    0.30,
    "delivery":     0.20,
    "collab":       0.15,
    "professional": 0.10,
    "achievement":  0.10,
    "ci":           0.15,
}

employment_score = (
    dim_student
    .join(tech_excellence_agg, "coder_id", "left")
    .join(delivery_agg,        "coder_id", "left")
    .join(collab_agg,          "coder_id", "left")
    .join(prof_agg,            "coder_id", "left")
    .join(achiev_agg,          "coder_id", "left")
    .join(ci_agg,              "coder_id", "left")
    .withColumn("d_technical",    F.coalesce(F.col("technical_excellence_score"),   F.lit(0.0)))
    .withColumn("d_delivery",     F.coalesce(F.col("delivery_performance_score"),   F.lit(0.0)))
    .withColumn("d_collab",       F.coalesce(F.col("team_collaboration_score"),     F.lit(0.0)))
    .withColumn("d_professional", F.coalesce(F.col("professional_behavior_score"),  F.lit(50.0)))
    .withColumn("d_achievement",  F.coalesce(F.col("achievements_score"),           F.lit(0.0)))
    .withColumn("d_ci",           F.coalesce(F.col("continuous_improvement_score"), F.lit(50.0)))
    .withColumn(
        "employment_score",
        F.round(
            F.col("d_technical")    * W["technical"]    +
            F.col("d_delivery")     * W["delivery"]     +
            F.col("d_collab")       * W["collab"]       +
            F.col("d_professional") * W["professional"] +
            F.col("d_achievement")  * W["achievement"]  +
            F.col("d_ci")           * W["ci"],
            2
        )
    )
    .withColumn(
        "employability_level",
        F.when(F.col("employment_score") >= 90, "Excellent")
         .when(F.col("employment_score") >= 80, "Highly Employable")
         .when(F.col("employment_score") >= 70, "Employable")
         .when(F.col("employment_score") >= 60, "Developing")
         .otherwise("Needs Improvement")
    )
    .select(
        "coder_id", "first_name", "last_name", "email",
        "cohort_name", "campus_name",
        "d_technical", "d_delivery", "d_collab",
        "d_professional", "d_achievement", "d_ci",
        "employment_score", "employability_level",
    )
)
save(employment_score, "employment_score", "fact_employment_score", "employment_score")


# ══════════════════════════════════════════════════════════════
# TABLA DE LINAJE — catálogo completo de KPIs + fuentes
# Consumible directamente para saber qué es cada KPI y de dónde viene.
# Path: curated/kpi_lineage/exec_date=YYYY-MM-DD/
# ══════════════════════════════════════════════════════════════
print("\n[Lineage Catalog]")

lineage_rows = [
    (
        m["kpi_id"],
        m["kpi_name"],
        m["dimension"],
        m["source_tables"],
        m["formula"],
        EXEC_DATE,
        "computed" if "GAP" not in m["kpi_name"] else "gap_pending",
    )
    for m in KPI_META.values()
]

lineage_schema = [
    "kpi_id", "kpi_name", "dimension",
    "source_tables", "formula",
    "exec_date", "status",
]

lineage_df = spark.createDataFrame(lineage_rows, schema=lineage_schema)
lineage_path = f"s3://{BUCKET}/curated/kpi_lineage/exec_date={EXEC_DATE}/"
lineage_df.write.mode("overwrite").parquet(lineage_path)

print(f"  [✓] kpi_lineage → {lineage_df.count()} KPIs documentados")
print(f"      Path: {lineage_path}")

print(f"\n[B612] ✓ Pipeline completado → s3://{BUCKET}/curated/")
print(f"  kpis/      → {len(KPI_META)} datasets con metadatos de identidad")
print(f"  kpi_lineage/ → catálogo de linaje consultable")
job.commit()
