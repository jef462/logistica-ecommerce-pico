import os
import pandas as pd

RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")
os.makedirs(PROCESSED_DIR, exist_ok=True)


def transformar_dados():
    print("1/4 - Carregando tabelas brutas da Olist...")
    orders = pd.read_csv(os.path.join(RAW_DIR, "olist_orders_dataset.csv"))
    items = pd.read_csv(os.path.join(RAW_DIR, "olist_order_items_dataset.csv"))
    reviews = pd.read_csv(os.path.join(RAW_DIR, "olist_order_reviews_dataset.csv"))
    customers = pd.read_csv(os.path.join(RAW_DIR, "olist_customers_dataset.csv"))

    print("2/4 - Limpando e consolidando pedidos entregues...")
    # Filtra apenas pedidos entregues com datas válidas
    orders = orders[orders["order_status"] == "delivered"].copy()
    cols_data = [
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for col in cols_data:
        orders[col] = pd.to_datetime(orders[col], errors="coerce")

    orders = orders.dropna(subset=cols_data)

    # Calcula atraso
    orders["atrasado"] = orders["order_delivered_customer_date"] > orders["order_estimated_delivery_date"]
    orders["mes"] = orders["order_purchase_timestamp"].dt.month
    orders["periodo"] = orders["mes"].apply(lambda m: "Pico (Nov/Dez)" if m in [11, 12] else "Meses Normais")

    # Agrega itens por pedido (valor dos produtos e frete)
    items_agg = items.groupby("order_id", as_index=False).agg(
        valor_produtos=("price", "sum"),
        valor_frete=("freight_value", "sum"),
    )
    items_agg["valor_total"] = items_agg["valor_produtos"] + items_agg["valor_frete"]
    items_agg["pct_frete"] = (items_agg["valor_frete"] / items_agg["valor_total"]) * 100

    # Agrega avaliações por pedido (evita duplicidade se houver mais de uma review)
    reviews_agg = reviews.groupby("order_id", as_index=False).agg(
        nota_media=("review_score", "mean")
    )

    # Junta tudo na tabela mestre
    df = (
        orders.merge(items_agg, on="order_id", how="inner")
        .merge(reviews_agg, on="order_id", how="left")
        .merge(customers[["customer_id", "customer_state"]], on="customer_id", how="left")
    )

    print("3/4 - Gerando visões analíticas (Sazonalidade, Estados e Reputação)...")
    # Visão 1: Sazonalidade mensal (Jan a Dez)
    sazonalidade = df.groupby("mes", as_index=False).agg(
        total_pedidos=("order_id", "count"),
        taxa_atraso_pct=("atrasado", lambda x: x.mean() * 100),
        nota_media=("nota_media", "mean"),
    )

    # Visão 2: Desempenho por Estado (UF)
    estados = df.groupby("customer_state", as_index=False).agg(
        total_pedidos=("order_id", "count"),
        taxa_atraso_pct=("atrasado", lambda x: x.mean() * 100),
        pct_frete_medio=("pct_frete", "mean"),
        nota_media=("nota_media", "mean"),
    ).sort_values("taxa_atraso_pct", ascending=False)

    # Visão 3: Impacto do Atraso na Reputação e Receita
    df["status_entrega"] = df["atrasado"].map({False: "No Prazo", True: "Atrasado"})
    reputacao = df.groupby("status_entrega", as_index=False).agg(
        total_pedidos=("order_id", "count"),
        nota_media=("nota_media", "mean"),
        pct_nota_1=("nota_media", lambda x: (x <= 1.5).mean() * 100),
        receita_total=("valor_total", "sum"),
    )

    print("4/4 - Salvando bases tratadas em data/processed/...")
    sazonalidade.to_csv(os.path.join(PROCESSED_DIR, "sazonalidade_mensal.csv"), index=False, encoding="utf-8-sig")
    estados.to_csv(os.path.join(PROCESSED_DIR, "desempenho_por_estado.csv"), index=False, encoding="utf-8-sig")
    reputacao.to_csv(os.path.join(PROCESSED_DIR, "impacto_atraso_avaliacao.csv"), index=False, encoding="utf-8-sig")

    # Resumo executivo no terminal
    pico = df[df["periodo"] == "Pico (Nov/Dez)"]["atrasado"].mean() * 100
    normal = df[df["periodo"] == "Meses Normais"]["atrasado"].mean() * 100
    rep_prazo = reputacao[reputacao["status_entrega"] == "No Prazo"].iloc[0]
    rep_atraso = reputacao[reputacao["status_entrega"] == "Atrasado"].iloc[0]

    print("\n" + "=" * 60)
    print(f"RESUMO EXECUTIVO - LOGÍSTICA E-COMMERCE ({len(df):,} pedidos)")
    print("=" * 60)
    print(f"Taxa de atraso (Meses Normais):   {normal:.2f}%")
    print(f"Taxa de atraso (Pico Nov/Dez):    {pico:.2f}%")
    print("-" * 60)
    print(f"Nota média (No Prazo):            {rep_prazo['nota_media']:.2f} estrelas ({rep_prazo['pct_nota_1']:.1f}% nota 1)")
    print(f"Nota média (Atrasado):            {rep_atraso['nota_media']:.2f} estrelas ({rep_atraso['pct_nota_1']:.1f}% nota 1)")
    print(f"Receita em pedidos atrasados:     R$ {rep_atraso['receita_total']:,.2f}")
    print("-" * 60)
    print("TOP 5 ESTADOS COM MAIOR TAXA DE ATRASO:")
    for _, row in estados.head(5).iterrows():
        print(f"  • {row['customer_state']} | Atraso: {row['taxa_atraso_pct']:.1f}% | Frete/Pedido: {row['pct_frete_medio']:.1f}%")
    print("=" * 60)


if __name__ == "__main__":
    transformar_dados()