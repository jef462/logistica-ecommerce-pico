import os
import pandas as pd
import matplotlib.pyplot as plt

PROCESSED_DIR = os.path.join("data", "processed")
REPORTS_DIR = "reports"
os.makedirs(REPORTS_DIR, exist_ok=True)

plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#CCCCCC"
plt.rcParams["axes.linewidth"] = 0.8


def grafico_sazonalidade(df):
    meses_nomes = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
    df = df.sort_values("mes").copy()
    df["mes_nome"] = df["mes"].apply(lambda m: meses_nomes[int(m) - 1])

    cores = ["#C0392B" if m in [11, 12] else "#34495E" for m in df["mes"]]

    fig, ax = plt.subplots(figsize=(11, 5.5), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    barras = ax.bar(df["mes_nome"], df["taxa_atraso_pct"], color=cores, width=0.65)

    for barra in barras:
        h = barra.get_height()
        ax.text(
            barra.get_x() + barra.get_width() / 2, h + 0.35,
            f"{h:.1f}%", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color="#222222"
        )

    ax.set_title(
        "O Gargalo do Fim de Ano: Taxa de Atraso nas Entregas por Mês",
        fontsize=14, fontweight="bold", loc="left", pad=22, color="#222222"
    )
    ax.text(
        0, 1.02,
        "Em vermelho: pico de Black Friday (Nov) e Natal (Dez) | Base: 96.470 pedidos reais (Olist)",
        transform=ax.transAxes, fontsize=9.5, color="#555555"
    )

    ax.set_ylabel("Pedidos Atrasados (%)", fontsize=10, color="#333333")
    ax.set_ylim(0, df["taxa_atraso_pct"].max() + 3.5)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()
    caminho = os.path.join(REPORTS_DIR, "01_atrasos_sazonalidade.png")
    plt.savefig(caminho, dpi=300)
    plt.close()
    print(f"Gráfico salvo em: {caminho}")


def grafico_estados(df):
    top10 = df.head(10).sort_values("taxa_atraso_pct", ascending=True)

    fig, ax = plt.subplots(figsize=(11, 6), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    cores = ["#C0392B" if v >= 15 else "#E67E22" for v in top10["taxa_atraso_pct"]]
    barras = ax.barh(top10["customer_state"], top10["taxa_atraso_pct"], color=cores, height=0.65)

    for barra, (_, row) in zip(barras, top10.iterrows()):
        w = barra.get_width()
        ax.text(
            w + 0.4, barra.get_y() + barra.get_height() / 2,
            f"{w:.1f}% atraso  (Frete: {row['pct_frete_medio']:.1f}% do pedido)",
            va="center", ha="left", fontsize=9.5, fontweight="bold", color="#222222"
        )

    ax.set_title(
        "Mapa da Dor Logística: Top 10 Estados com Maior Taxa de Atraso",
        fontsize=14, fontweight="bold", loc="left", pad=22, color="#222222"
    )
    ax.text(
        0, 1.02,
        "Estados com mais atrasos também pagam o frete proporcionalmente mais caro | Fonte: Olist E-Commerce",
        transform=ax.transAxes, fontsize=9.5, color="#555555"
    )

    ax.set_xlabel("Taxa de Atraso (%)", fontsize=10, color="#333333")
    ax.set_xlim(0, top10["taxa_atraso_pct"].max() + 12)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()
    caminho = os.path.join(REPORTS_DIR, "02_top10_estados_atraso.png")
    plt.savefig(caminho, dpi=300)
    plt.close()
    print(f"Gráfico salvo em: {caminho}")


def grafico_reputacao(df):
    df = df.set_index("status_entrega").loc[["No Prazo", "Atrasado"]].reset_index()

    fig, axes = plt.subplots(1, 2, figsize=(11, 5), dpi=300)
    fig.patch.set_facecolor("white")

    cores = ["#1B9E77", "#C0392B"]

    # Painel 1: Nota Média
    ax1 = axes[0]
    b1 = ax1.bar(df["status_entrega"], df["nota_media"], color=cores, width=0.5)
    for barra in b1:
        h = barra.get_height()
        ax1.text(barra.get_x() + barra.get_width() / 2, h + 0.12, f"{h:.2f} ★",
                 ha="center", va="bottom", fontsize=12, fontweight="bold", color="#222222")
    ax1.set_title("Nota Média do Cliente (1 a 5)", fontsize=12, fontweight="bold", pad=12, color="#222222")
    ax1.set_ylim(0, 5.5)
    ax1.grid(axis="y", linestyle=":", alpha=0.5)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Painel 2: % Nota 1 Estrela
    ax2 = axes[1]
    b2 = ax2.bar(df["status_entrega"], df["pct_nota_1"], color=cores, width=0.5)
    for barra in b2:
        h = barra.get_height()
        ax2.text(barra.get_x() + barra.get_width() / 2, h + 1.5, f"{h:.1f}%",
                 ha="center", va="bottom", fontsize=12, fontweight="bold", color="#222222")
    ax2.set_title("Pedidos Avaliados com 1 Estrela (%)", fontsize=12, fontweight="bold", pad=12, color="#222222")
    ax2.set_ylim(0, 56)
    ax2.grid(axis="y", linestyle=":", alpha=0.5)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.suptitle(
        "O Custo do Atraso: Como a Entrega Fora do Prazo Destrói a Reputação",
        fontsize=14, fontweight="bold", x=0.04, ha="left", y=0.98, color="#222222"
    )

    plt.tight_layout(rect=[0, 0, 1, 0.92])
    caminho = os.path.join(REPORTS_DIR, "03_impacto_atraso_reputacao.png")
    plt.savefig(caminho, dpi=300)
    plt.close()
    print(f"Gráfico salvo em: {caminho}")


if __name__ == "__main__":
    df_saz = pd.read_csv(os.path.join(PROCESSED_DIR, "sazonalidade_mensal.csv"))
    df_est = pd.read_csv(os.path.join(PROCESSED_DIR, "desempenho_por_estado.csv"))
    df_rep = pd.read_csv(os.path.join(PROCESSED_DIR, "impacto_atraso_avaliacao.csv"))

    grafico_sazonalidade(df_saz)
    grafico_estados(df_est)
    grafico_reputacao(df_rep)
    print("Todos os gráficos foram gerados em reports/!")