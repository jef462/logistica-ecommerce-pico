import os
import requests

RAW_DIR = os.path.join("data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

ARQUIVOS_OLIST = [
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_customers_dataset.csv",
]

# Espelhos públicos no GitHub para não depender de login no Kaggle
ESPELHOS = [
    "https://raw.githubusercontent.com/mayank953/BigDataProjects/main/",
    "https://raw.githubusercontent.com/Ganesh7699/Brazilian-E-Commerce-OList/main/",
    "https://raw.githubusercontent.com/ayushic2899/Brazilian-E-Commerce-Public-Dataset-by-Olist/main/",
]


def baixar_arquivo(nome_arquivo):
    caminho_destino = os.path.join(RAW_DIR, nome_arquivo)
    if os.path.exists(caminho_destino) and os.path.getsize(caminho_destino) > 0:
        print(f"  [OK] {nome_arquivo} já existe.")
        return True

    for base_url in ESPELHOS:
        url = base_url + nome_arquivo
        try:
            print(f"  -> Baixando {nome_arquivo}...")
            resp = requests.get(url, timeout=60)
            if resp.status_code == 200 and len(resp.content) > 1000:
                with open(caminho_destino, "wb") as f:
                    f.write(resp.content)
                tamanho_mb = len(resp.content) / (1024 * 1024)
                print(f"  [OK] Salvo em {caminho_destino} ({tamanho_mb:.2f} MB)")
                return True
        except requests.RequestException:
            continue

    print(f"  [ERRO] Não foi possível baixar {nome_arquivo}.")
    return False


if __name__ == "__main__":
    print("Iniciando extração da base real de E-commerce (Olist)...")
    sucesso_total = all(baixar_arquivo(arq) for arq in ARQUIVOS_OLIST)
    if sucesso_total:
        print("\nExtração concluída com sucesso!")
    else:
        print("\nAlgum arquivo falhou. Verifique sua conexão e tente novamente.")