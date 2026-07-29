"""
Baixa e indexa a documentação oficial do Windows 11 para RAG.

Fluxo:
  1. Baixa páginas da Microsoft Learn e Support via trafilatura
  2. Limpa o HTML extraído para texto puro
  3. Salva em windows_docs_cleaned/
  4. Indexa no ChromaDB com metadados de versão

Uso:
  python scrape_windows_docs.py                     # baixa tudoe indexa
  python scrape_windows_docs.py --rebuild            # limpa e re-indexa
  python scrape_windows_docs.py --download-only      # só baixa, não indexa
"""

import os
import re
import sys
import shutil
import json
import argparse
import hashlib

# ── caminhos ──────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOCS_OUT = os.path.join(BASE_DIR, "windows_docs_cleaned")
CHROMA_DIR = os.path.join(BASE_DIR, "chroma_db")
CACHE_FILE = os.path.join(BASE_DIR, ".doc_cache.json")

# ── URLS da documentação oficial da Microsoft ────────────────────────────
# Todas verificadas como URLs válidas de support.microsoft.com e learn.microsoft.com
DOC_URLS = {
    # ── CONCEITOS BÁSICOS ──────────────────────────────────────────────
    "basicos": [
        "https://support.microsoft.com/en-us/windows/exploring-windows-settings-56bdfb5a-b809-4e65-9c90-4bab76745e19",
        "https://support.microsoft.com/en-us/topic/understand-and-explore-windows-settings-b241cbf6-9b4c-4e3b-aa77-900ebbd766ff",
        "https://support.microsoft.com/en-us/windows/keyboard-shortcuts-in-windows-dcc61a57-8ff0-cffe-9796-cb9706c75eec",
        "https://support.microsoft.com/en-us/windows/customize-the-taskbar-in-windows-0657a50f-0cc7-dbfd-ae6b-05020b195b07",
        "https://support.microsoft.com/en-us/windows/getting-ready-for-the-windows-11-upgrade-eb50813f-c7da-4cf8-89a3-6ba0d33b2773",
    ],
    # ── INSTALAÇÃO E ATUALIZAÇÃO ──────────────────────────────────────
    "instalacao": [
        "https://support.microsoft.com/en-us/windows/update-windows-3d556fff-0fea-4ee3-b81e-019e7bb0313b",
        "https://support.microsoft.com/en-us/windows/windows-update-faq-8a903416-6f45-0718-f5c7-375e92dddeb2",
        "https://learn.microsoft.com/en-us/windows/whats-new/windows-11-overview",
    ],
    # ── SOLUÇÃO DE PROBLEMAS ───────────────────────────────────────────
    "solucao_problemas": [
        "https://support.microsoft.com/en-us/windows/recovery-options-in-windows-31ce2444-7de3-818c-d626-e3b5a3024da5",
        "https://support.microsoft.com/en-us/windows/windows-recovery-environment-0eb14733-6301-41cb-8d26-06a12b42770b",
        "https://support.microsoft.com/en-us/windows/reset-your-pc-0ef73740-b927-549b-b7c9-e6f2b48d275e",
    ],
    # ── APRENDIZADO MICROSOFT LEARN ────────────────────────────────────
    "learn_security": [
        "https://learn.microsoft.com/en-us/windows/security/operating-system-security/data-protection/bitlocker/",
    ],
    "learn_update": [
        "https://learn.microsoft.com/en-us/windows/deployment/update/windows-update-overview",
        "https://learn.microsoft.com/en-us/windows/deployment/update/quality-updates",
    ],
    # ── RELEASE INFO (versões específicas) ────────────────────────────
    "versoes": [
        "https://learn.microsoft.com/en-us/windows/release-health/windows11-release-information",
        "https://learn.microsoft.com/en-us/windows/whats-new/whats-new-windows-11-version-24h2",
        "https://learn.microsoft.com/en-us/windows/whats-new/whats-new-windows-11-version-25h2",
    ],
}

# ── utilitarios ──────────────────────────────────────────────────────────
def slug(text):
    return re.sub(r'[^a-z0-9]+', '_', text.lower()).strip('_')

def load_cache():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "r") as f:
            return json.load(f)
    return {}

def save_cache(cache):
    with open(CACHE_FILE, "w") as f:
        json.dump(cache, f, indent=2)

# ── download com trafilatura ────────────────────────────────────────────
def fetch_page(url):
    """Baixa uma página e extrai o texto limpo com trafilatura."""
    import trafilatura
    try:
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            return None
        text = trafilatura.extract(
            downloaded,
            include_comments=False,
            include_tables=True,
            no_fallback=False,
            favor_recall=True,
        )
        return text
    except Exception as e:
        print(f"    ERRO ao baixar {url}: {e}")
        return None

# ── detecção de versão Windows ────────────────────────────────────────
def get_windows_version():
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion")
        try:
            build = winreg.QueryValueEx(key, "CurrentBuildNumber")[0]
            display = winreg.QueryValueEx(key, "DisplayVersion")[0]
            return {"build": build, "display": display}
        finally:
            winreg.CloseKey(key)
    except:
        return None

def detect_version():
    v = get_windows_version()
    if v:
        return v["display"]
    return None

# ── download de todas as URLs ──────────────────────────────────────────
def download_all(rebuild=False):
    if rebuild and os.path.exists(DOCS_OUT):
        shutil.rmtree(DOCS_OUT)
        print("  Diretório de docs limpo (rebuild).")
    os.makedirs(DOCS_OUT, exist_ok=True)

    cache = load_cache()
    total = 0

    for category, urls in DOC_URLS.items():
        cat_dir = os.path.join(DOCS_OUT, category)
        os.makedirs(cat_dir, exist_ok=True)

        for url in urls:
            # gera um nome de arquivo estavel a partir da URL
            url_hash = hashlib.md5(url.encode()).hexdigest()[:12]
            filename = f"{url_hash}.txt"
            fpath = os.path.join(cat_dir, filename)

            # verifica cache
            cached = cache.get(url)
            if cached and os.path.exists(fpath) and not rebuild:
                print(f"  [cache] {category}/{filename}")
                total += 1
                continue

            print(f"  [download] {category}... ", end="", flush=True)
            text = fetch_page(url)
            if not text or len(text.strip()) < 100:
                print("pulado (pouco conteudo)")
                continue

            # Adiciona cabeçalho com metadados
            with open(fpath, "w", encoding="utf-8") as f:
                f.write(f"# FONTE: {url}\n")
                f.write(f"# CATEGORIA: {category}\n\n")
                f.write(text)

            cache[url] = {"category": category, "filename": filename}
            total += 1
            print(f"OK ({len(text)} chars)")

    save_cache(cache)
    print(f"\n  Total: {total} documentos baixados em {DOCS_OUT}")
    return total

# ── indexação no ChromaDB ──────────────────────────────────────────────
def index_to_chromadb(rebuild=False):
    try:
        from langchain_chroma import Chroma
        from langchain_huggingface import HuggingFaceEmbeddings
        from langchain_text_splitters import RecursiveCharacterTextSplitter
    except ImportError:
        print("  AVISO: langchain-chroma ou langchain-huggingface não instalados.")
        return False

    if not os.path.isdir(DOCS_OUT):
        print("  Nada para indexar. Execute sem --index-only primeiro.")
        return False

    print("  Carregando embeddings (all-MiniLM-L6-v2)...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    if rebuild and os.path.exists(CHROMA_DIR):
        shutil.rmtree(CHROMA_DIR)
        print("  ChromaDB removido (rebuild).")

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    all_texts = []
    all_metadatas = []

    for category in sorted(os.listdir(DOCS_OUT)):
        cat_path = os.path.join(DOCS_OUT, category)
        if not os.path.isdir(cat_path):
            continue
        for fname in sorted(os.listdir(cat_path)):
            if not fname.endswith(".txt"):
                continue
            fpath = os.path.join(cat_path, fname)
            with open(fpath, "r", encoding="utf-8") as f:
                text = f.read()

            chunks = splitter.split_text(text)
            for chunk in chunks:
                if len(chunk.strip()) < 30:
                    continue
                all_texts.append(chunk)
                all_metadatas.append({
                    "source": f"{category}/{fname}",
                    "category": category,
                })

    if not all_texts:
        print("  Nenhum texto para indexar.")
        return False

    print(f"  Indexando {len(all_texts)} chunks no ChromaDB ({CHROMA_DIR})...")
    Chroma.from_texts(
        texts=all_texts,
        embedding=embeddings,
        persist_directory=CHROMA_DIR,
        metadatas=all_metadatas,
    )
    print("  OK!")
    return True

# ── main ───────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Baixa e indexa documentação Windows 11")
    parser.add_argument("--rebuild", action="store_true", help="Limpa e baixa tudo de novo")
    parser.add_argument("--download-only", action="store_true", help="Só baixa, não indexa")
    args = parser.parse_args()

    version = detect_version()
    if version:
        print(f"Windows detectado: {version}")
    else:
        print("(versão do Windows não detectada - baixando docs para todas as versões)")

    print("\n[1/2] Baixando documentação...")
    total = download_all(rebuild=args.rebuild)
    if total == 0:
        print("  Nada novo para baixar.")
        if args.download_only:
            return

    if not args.download_only:
        print("\n[2/2] Indexando no ChromaDB...")
        index_to_chromadb(rebuild=args.rebuild)

    print(f"\n  Docs limpos: {DOCS_OUT}")
    print(f"  ChromaDB:    {CHROMA_DIR}")

if __name__ == "__main__":
    main()
