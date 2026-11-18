"""Generació dels diagrames tècnics i de planificació per a la Memòria Final de BiciTierra Market."""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT_DIR = Path("evidencies/memoria_assets")
OUT_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#CBD5E1"


def draw_box(ax, x, y, w, h, title, body="", fc="#FFFFFF", ec="#2E75B6", title_color="#1F4E79",
             body_color="#334155", title_size=9.5, body_size=7.8, lw=1.6, pad=0.012, radius=0.018):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad={pad},rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
    )
    ax.add_patch(box)
    if body:
        ax.text(x + w / 2, y + h * 0.70, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, zorder=4)
        ax.text(x + w / 2, y + h * 0.30, body, ha="center", va="center",
                fontsize=body_size, color=body_color, linespacing=1.25, zorder=4)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, linespacing=1.25, zorder=4)


def draw_arrow(ax, x1, y1, x2, y2, color="#475569", lw=1.6, style="-|>", rad=0.0):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle=style, mutation_scale=12,
        linewidth=lw, color=color,
        connectionstyle=f"arc3,rad={rad}", zorder=2
    )
    ax.add_patch(arr)


def generar_arquitectura_pipeline():
    fig, ax = plt.subplots(figsize=(12, 6.6), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    # Título general
    ax.text(0.5, 0.96, "BiciTierra Market — Arquitectura del Flux de Dades i Models",
            ha="center", va="center", fontsize=14, fontweight="bold", color="#1F4E79")
    ax.text(0.5, 0.915, "Dues branques independents (sense join fila a fila) que convergeixen al panell executiu i decisions de negoci",
            ha="center", va="center", fontsize=9.2, color="#475569")

    # Fondo rama superior (Predicció)
    bg_top = FancyBboxPatch((0.02, 0.51), 0.96, 0.36, boxstyle="round,pad=0.01,rounding_size=0.02",
                            facecolor="#F0F6FC", edgecolor="#93C5FD", linewidth=1.3, zorder=1)
    ax.add_patch(bg_top)
    ax.text(0.035, 0.845, "BRANCA 1 · MODELATGE SUPERVISAT (PREDICCIÓ MENSUAL DE VENDES)",
            ha="left", va="center", fontsize=9, fontweight="bold", color="#1E40AF", zorder=2)

    # Fondo rama inferior (Segmentació)
    bg_bot = FancyBboxPatch((0.02, 0.14), 0.96, 0.32, boxstyle="round,pad=0.01,rounding_size=0.02",
                            facecolor="#F0FDF4", edgecolor="#86EFAC", linewidth=1.3, zorder=1)
    ax.add_patch(bg_bot)
    ax.text(0.035, 0.435, "BRANCA 2 · APRENENTATGE NO SUPERVISAT (SEGMENTACIÓ DE CLIENTS)",
            ha="left", va="center", fontsize=9, fontweight="bold", color="#166534", zorder=2)

    # Cajas Rama 1
    draw_box(ax, 0.04, 0.56, 0.17, 0.22,
             "1. Dades d'Origen",
             "sales_history.csv\n(1.188 files, 18 sèries)\nsales_forecast_input.csv\n(juliol 2026)",
             fc="#FFFFFF", ec="#2E75B6")
    draw_box(ax, 0.25, 0.56, 0.19, 0.22,
             "2. Preparació i Lags",
             "Qualitat (nul != 0)\nlag_1, lag_12 per sèrie\nHarmònics + One-Hot\nPredictors pre-mes",
             fc="#FFFFFF", ec="#2E75B6")
    draw_box(ax, 0.48, 0.56, 0.21, 0.22,
             "3. Modelatge i Selecció",
             "Train 2022-24 | Val 2025\n182 globals + 12 segm.\nPipeline Ridge(alpha=100)\nCensura min(pred, estoc)",
             fc="#DBEAFE", ec="#1F4E79", lw=2.0)
    draw_box(ax, 0.73, 0.56, 0.23, 0.22,
             "4. Test 2026, XAI i Juliol",
             "Test únic: MAE 16,14 | WAPE 13,53%\nSHAP (stock, lag_1, lag_12) + LIME\nPrevisió juliol: 2.398 bicis\nAlertes ruptura i campanya",
             fc="#FFFFFF", ec="#1D4ED8")

    draw_arrow(ax, 0.222, 0.67, 0.238, 0.67, color="#1F4E79")
    draw_arrow(ax, 0.452, 0.67, 0.468, 0.67, color="#1F4E79")
    draw_arrow(ax, 0.702, 0.67, 0.718, 0.67, color="#1F4E79")

    # Cajas Rama 2
    draw_box(ax, 0.04, 0.175, 0.17, 0.21,
             "1. Mostra Independent",
             "customers.csv\n(2.000 clients a 30-06-26)\nSense clau transaccional\namb vendes",
             fc="#FFFFFF", ec="#16A34A", title_color="#166534")
    draw_box(ax, 0.25, 0.175, 0.19, 0.21,
             "2. Neteja i RFM",
             "annual_spend recuperat\n(30 nuls: tiquet x comandes)\n5 vars RFM + StandardScaler\nSense ID ni redundàncies",
             fc="#FFFFFF", ec="#16A34A", title_color="#166534")
    draw_box(ax, 0.48, 0.175, 0.21, 0.21,
             "3. Clustering K-Means",
             "k = 4 (colze -30,1% inèrcia)\nSilueta 0,247 | ARI > 0,99\nContrast amb DBSCAN\n(171 casos fronterers)",
             fc="#DCFCE7", ec="#15803D", title_color="#14532D", lw=2.0)
    draw_box(ax, 0.73, 0.175, 0.23, 0.21,
             "4. Perfils i Accions",
             "VIPs (31,9% / 66,4% fact.)\nOcasionals (40,4%), Alta Dev.\n(16,0%), Inactius (11,8%)\nKPIs i proves pilot",
             fc="#FFFFFF", ec="#15803D", title_color="#166534")

    draw_arrow(ax, 0.222, 0.28, 0.238, 0.28, color="#15803D")
    draw_arrow(ax, 0.452, 0.28, 0.468, 0.28, color="#15803D")
    draw_arrow(ax, 0.702, 0.28, 0.718, 0.28, color="#15803D")

    # Barra inferior convergente
    draw_box(ax, 0.08, 0.025, 0.84, 0.075,
             "SORTIDA CONJUNTA: data/derived/  +  Dashboard Power BI (2 Pàgines)  +  Decisions d'Estoc i Campanyes",
             fc="#1F4E79", ec="#0F172A", title_color="#FFFFFF", title_size=9.5, lw=1.5)

    draw_arrow(ax, 0.96, 0.67, 0.86, 0.112, color="#1F4E79", rad=-0.28)
    draw_arrow(ax, 0.845, 0.163, 0.72, 0.112, color="#15803D", rad=0.0)

    # Aviso no-join entre ramas
    ax.text(0.125, 0.485, "X  Prohibit unir fila a fila (mostres independents)",
            ha="center", va="center", fontsize=8, fontweight="bold", color="#B91C1C",
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#FEF2F2", edgecolor="#FCA5A5"))

    plt.tight_layout(pad=0.3)
    plt.savefig(OUT_DIR / "diagrama_arquitectura_pipeline.png", dpi=300, bbox_inches="tight")
    plt.close()


def generar_particions_antifuga():
    fig, ax = plt.subplots(figsize=(12, 5.8), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    ax.text(0.5, 0.95, "Separació Temporal Estricta i Control de Fuga de Dades (Data Leakage)",
            ha="center", va="center", fontsize=13.5, fontweight="bold", color="#1F4E79")

    # Bloque superior: Línea temporal de particiones
    ax.text(0.03, 0.86, "A. PARTICIONS TEMPORALS SENSE BARREJA ALEATÒRIA (18 sèries x 66 mesos + juliol 2026)",
            ha="left", va="center", fontsize=9.2, fontweight="bold", color="#1F4E79")

    blocks = [
        (0.03, 0.135, "#E2E8F0", "#64748B", "#334155", "2021 (12m)\nBase lag_12", "216 files\nNo entra en train\n(any atípic)"),
        (0.19, 0.27, "#DBEAFE", "#2E75B6", "#1E3A8A", "ENTRENAMENT\n2022–2024 (36m)", "648 files útils\nAjust d'imputació,\nescalat i pesos Ridge"),
        (0.485, 0.175, "#DCFCE7", "#16A34A", "#14532D", "VALIDACIÓ\n2025 (12m)", "216 files\nComparativa de models\ni elecció ridge_100"),
        (0.685, 0.165, "#FEF3C7", "#D97706", "#92400E", "TEST RESERVAT\nGen–Jun 2026 (6m)", "108 files\nExecutat 1 sola vegada\n(21-10, model congelat)"),
        (0.875, 0.10, "#EDE9FE", "#7C3AED", "#4C1D95", "PREVISIÓ\nJul 2026", "18 sèries\n2.398 bicis\n(amb censura)"),
    ]
    for x, w, fc, ec, tc, title, body in blocks:
        draw_box(ax, x, 0.60, w, 0.22, title, body, fc=fc, ec=ec, title_color=tc,
                 body_color="#1E293B", title_size=8.4, body_size=7.3, pad=0.008, radius=0.015)

    draw_arrow(ax, 0.173, 0.71, 0.184, 0.71, color="#475569")
    draw_arrow(ax, 0.468, 0.71, 0.479, 0.71, color="#1F4E79")
    draw_arrow(ax, 0.668, 0.71, 0.679, 0.71, color="#D97706")
    draw_arrow(ax, 0.858, 0.71, 0.869, 0.71, color="#7C3AED")

    # Bloque inferior: Variables admitidas vs excluidas
    ax.text(0.03, 0.515, "B. TALL DE CONEIXEMENT TEMPORAL PER MES (DIA 1 DEL MES vs TANCAMENT)",
            ha="left", va="center", fontsize=9.2, fontweight="bold", color="#1F4E79")

    draw_box(ax, 0.03, 0.05, 0.425, 0.35,
             "ADMESOS ABANS DEL MES (Predictors legítims)",
             "• Calendari i estructura: month, days_in_month, channel, product_line, region\n"
             "• Planificació prèvia: stock_units, marketing_budget, planned_discount,\n"
             "  list_price, campaign\n"
             "• Història passada ja observada: lag_1, lag_12\n"
             "• Enginyeria S3_cicl_inter: sin/cos(month), time_index, interaccions",
             fc="#F0FDF4", ec="#16A34A", title_color="#166534", body_color="#1E293B",
             title_size=9.1, body_size=7.7, lw=1.8)

    # Línea vertical separadora día 1
    ax.plot([0.50, 0.50], [0.04, 0.43], linestyle="--", color="#1F4E79", linewidth=2.0, zorder=4)
    ax.text(0.50, 0.462, "DIA 1 DEL MES (Moment de predicció)", ha="center", va="center",
            fontsize=7.8, fontweight="bold", color="#1F4E79", zorder=6,
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#E0F2FE", edgecolor="#0284C7"))

    draw_box(ax, 0.545, 0.05, 0.425, 0.35,
             "EXCLOSOS DEL MATEIX MES (Fuga de dades / Post-tancament)",
             "✗ revenue (facturació coneguda a fi de mes)\n"
             "✗ website_sessions (trànsit acumulat durant el mes)\n"
             "✗ marketing_spend (despesa real executada)\n"
             "✗ avg_discount (descompte mitjà aplicat a tancament)\n"
             "✗ closing_stock_units i stockout (estat final d'inventari)\n"
             "-> Incloure stockout invalida el model (vegeu gràfic s2_grafic12)",
             fc="#FEF2F2", ec="#DC2626", title_color="#991B1B", body_color="#1E293B",
             title_size=9.1, body_size=7.7, lw=1.8)

    plt.tight_layout(pad=0.3)
    plt.savefig(OUT_DIR / "diagrama_particions_antifuga.png", dpi=300, bbox_inches="tight")
    plt.close()


def generar_gantt_repartiment():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8), dpi=300, gridspec_kw={"width_ratios": [1.15, 1]})
    fig.patch.set_facecolor("#FFFFFF")

    # Panel izquierdo: Gantt 6 semanas
    fases = [
        "S6 · CP4: Dashboard, memòria i defensa",
        "S5 · Prova 2026, XAI i juliol",
        "S4 · CP3: Segmentació K-Means",
        "S3 · Comparativa 182+12 models",
        "S2 · CP2: Preparació i baselines",
        "S1 · CP1: EDA i hipòtesis"
    ]
    starts = [5, 4, 3, 2, 1, 0]
    colors = ["#7C3AED", "#D97706", "#16A34A", "#2E75B6", "#0284C7", "#1F4E79"]

    for i, (f, s, c) in enumerate(zip(fases, starts, colors)):
        ax1.barh(i, 1.0, left=s, height=0.58, color=c, edgecolor="#FFFFFF", linewidth=1.2)
        ax1.text(s + 0.5, i, f"Setmana {s + 1}", ha="center", va="center",
                 color="#FFFFFF", fontsize=8, fontweight="bold")

    ax1.set_yticks(range(len(fases)))
    ax1.set_yticklabels(fases, fontsize=8.3, color="#1E293B", fontweight="bold")
    ax1.set_xlim(0, 6)
    ax1.set_xticks([0.5, 1.5, 2.5, 3.5, 4.5, 5.5])
    ax1.set_xticklabels(["S1", "S2", "S3", "S4", "S5", "S6"], fontsize=8.5, color="#334155")
    ax1.set_title("Cronograma per Setmanes i Checkpoints", fontsize=10.5, fontweight="bold", color="#1F4E79", pad=10)
    ax1.grid(axis="x", linestyle=":", color="#CBD5E1", alpha=0.8)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel derecho: Reparto porcentual Jonathan vs Manuel
    semanas = ["S6 (CP4)", "S5", "S4 (CP3)", "S3", "S2 (CP2)", "S1 (CP1)"]
    jonathan = [10, 30, 80, 80, 80, 100]
    manuel = [90, 70, 20, 20, 20, 0]

    y = range(len(semanas))
    ax2.barh(y, jonathan, height=0.58, color="#1F4E79", label="Jonathan David Signes")
    ax2.barh(y, manuel, left=jonathan, height=0.58, color="#0D9488", label="Manuel Padilla")

    for i, (j, m) in enumerate(zip(jonathan, manuel)):
        if j >= 15:
            ax2.text(j / 2, i, f"{j}%", ha="center", va="center", color="#FFFFFF", fontsize=8, fontweight="bold")
        elif j > 0:
            ax2.text(j / 2, i, f"{j}%", ha="center", va="center", color="#FFFFFF", fontsize=7, fontweight="bold")
        if m >= 15:
            ax2.text(j + m / 2, i, f"{m}%", ha="center", va="center", color="#FFFFFF", fontsize=8, fontweight="bold")

    ax2.set_yticks(y)
    ax2.set_yticklabels(semanas, fontsize=8.5, color="#1E293B", fontweight="bold")
    ax2.set_xlim(0, 100)
    ax2.set_xlabel("% orientatiu de dedicació per setmana", fontsize=8.5, color="#334155")
    ax2.set_title("Repartiment Orientatiu del Treball", fontsize=10.5, fontweight="bold", color="#1F4E79", pad=10)
    ax2.legend(loc="lower center", bbox_to_anchor=(0.5, -0.25), ncol=2, frameon=False, fontsize=8.3)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.suptitle("Planificació Temporal i Repartiment de Tasques de l'Equip",
                 fontsize=12.5, fontweight="bold", color="#1F4E79", y=1.02)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "diagrama_gantt_repartiment.png", dpi=300, bbox_inches="tight")
    plt.close()


if __name__ == "__main__":
    generar_arquitectura_pipeline()
    generar_particions_antifuga()
    generar_gantt_repartiment()
    print("Diagrames generats correctament a", OUT_DIR)
