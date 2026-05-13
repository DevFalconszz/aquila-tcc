import trafilatura
from ddgs import DDGS
import re

class AquilaWeb:
    def __init__(self):
        # A classe DDGS já é a forma recomendada
        self.ddgs = DDGS()

    def search(self, query, max_results=3):
        """Realiza uma busca no DuckDuckGo e retorna os resultados formatados."""
        try:
            results = self.ddgs.text(query, max_results=max_results)
            formatted_results = []
            for r in results:
                formatted_results.append({
                    "title": r.get("title", ""),
                    "href": r.get("href", ""),
                    "body": r.get("body", "")
                })
            return formatted_results
        except Exception as e:
            print(f"Erro na busca web: {e}")
            return []

    def scrape(self, url):
        """Extrai o conteúdo de texto limpo de uma URL."""
        try:
            downloaded = trafilatura.fetch_url(url)
            if downloaded:
                content = trafilatura.extract(downloaded)
                if content:
                    # Limita o tamanho do conteúdo para não estourar o contexto da IA
                    return content[:4000] 
            return "Não foi possível extrair o conteúdo do site."
        except Exception as e:
            print(f"Erro ao extrair site {url}: {e}")
            return f"Erro no scrap: {str(e)}"

    def extract_urls(self, text):
        """Extrai URLs de um bloco de texto (útil para o contexto do OCR)."""
        url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        return re.findall(url_pattern, text)

# if __name__ == "__main__":
#     web = AquilaWeb()
#     print(web.search("noticias linux hoje"))
