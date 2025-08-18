import requests
from datetime import datetime, timedelta
import feedparser
from bs4 import BeautifulSoup
import time
import logging
from src.models.radio_schedule import db, NewsContent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NewsFetcher:
    def __init__(self):
        self.sources = {
            'nacional': [
                {
                    'name': 'Agência Brasil',
                    'url': 'https://agenciabrasil.ebc.com.br/rss.xml',
                    'type': 'rss'
                },
                {
                    'name': 'G1',
                    'url': 'https://g1.globo.com/rss/g1/',
                    'type': 'rss'
                }
            ],
            'local': [
                {
                    'name': 'G1 Bauru/Marília',
                    'url': 'https://g1.globo.com/sp/bauru-marilia/rss.xml',
                    'type': 'rss'
                }
            ]
        }
    
    def fetch_rss_news(self, url, source_name, news_type):
        """Busca notícias de um feed RSS"""
        try:
            feed = feedparser.parse(url)
            news_items = []
            
            for entry in feed.entries[:5]:  # Pega apenas as 5 mais recentes
                # Verifica se a notícia já existe
                existing_news = NewsContent.query.filter_by(
                    title=entry.title,
                    source=source_name
                ).first()
                
                if existing_news:
                    continue
                
                # Extrai o conteúdo
                content = entry.summary if hasattr(entry, 'summary') else entry.description
                if hasattr(entry, 'content') and entry.content:
                    content = entry.content[0].value
                
                # Remove tags HTML
                soup = BeautifulSoup(content, 'html.parser')
                clean_content = soup.get_text().strip()
                
                # Data de publicação
                published_at = datetime.now()
                if hasattr(entry, 'published_parsed') and entry.published_parsed:
                    published_at = datetime(*entry.published_parsed[:6])
                
                news_item = NewsContent(
                    title=entry.title,
                    content=clean_content,
                    source=source_name,
                    news_type=news_type,
                    published_at=published_at
                )
                
                news_items.append(news_item)
            
            return news_items
            
        except Exception as e:
            logger.error(f"Erro ao buscar notícias de {url}: {str(e)}")
            return []
    
    def fetch_weather_data(self):
        """Busca dados de previsão do tempo para Pederneiras usando o WeatherService"""
        try:
            from src.services.weather_api import weather_service
            return weather_service.update_weather_news()
        except Exception as e:
            logger.error(f"Erro ao buscar dados do tempo: {str(e)}")
            return []
    
    def fetch_all_news(self):
        """Busca todas as notícias de todas as fontes"""
        all_news = []
        
        # Busca notícias nacionais e locais
        for news_type, sources in self.sources.items():
            for source in sources:
                if source['type'] == 'rss':
                    news_items = self.fetch_rss_news(
                        source['url'], 
                        source['name'], 
                        news_type
                    )
                    all_news.extend(news_items)
                    time.sleep(1)  # Pausa entre requisições
        
        # Busca previsão do tempo
        weather_success = self.fetch_weather_data()
        if weather_success:
            logger.info("Dados meteorológicos atualizados")
        
        # Salva no banco de dados
        try:
            for news_item in all_news:
                db.session.add(news_item)
            db.session.commit()
            logger.info(f"Salvou {len(all_news)} notícias no banco de dados")
        except Exception as e:
            logger.error(f"Erro ao salvar notícias: {str(e)}")
            db.session.rollback()
        
        return len(all_news)
    
    def cleanup_old_news(self, days_to_keep=7):
        """Remove notícias antigas do banco de dados"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days_to_keep)
            old_news = NewsContent.query.filter(
                NewsContent.published_at < cutoff_date
            ).all()
            
            for news in old_news:
                db.session.delete(news)
            
            db.session.commit()
            logger.info(f"Removeu {len(old_news)} notícias antigas")
            
        except Exception as e:
            logger.error(f"Erro ao limpar notícias antigas: {str(e)}")
            db.session.rollback()

# Função para ser chamada periodicamente
def update_news():
    """Função para atualizar as notícias (pode ser chamada por um scheduler)"""
    fetcher = NewsFetcher()
    
    # Busca novas notícias
    count = fetcher.fetch_all_news()
    
    # Limpa notícias antigas
    fetcher.cleanup_old_news()
    
    return count

