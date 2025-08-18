import schedule
import time
import threading
from datetime import datetime
import logging
from src.services.news_fetcher import update_news

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RadioScheduler:
    def __init__(self):
        self.running = False
        self.scheduler_thread = None
    
    def setup_schedules(self):
        """Configura os agendamentos da rádio"""
        
        # Atualiza notícias a cada 30 minutos
        schedule.every(30).minutes.do(self.update_news_job)
        
        # Atualiza previsão do tempo a cada 2 horas
        schedule.every(2).hours.do(self.update_weather_job)
        
        # Limpeza de dados antigos uma vez por dia às 02:00
        schedule.every().day.at("02:00").do(self.cleanup_job)
        
        # Log de status a cada hora
        schedule.every().hour.do(self.status_log_job)
        
        logger.info("Agendamentos configurados com sucesso")
    
    def update_news_job(self):
        """Job para atualizar notícias"""
        try:
            logger.info("Iniciando atualização de notícias...")
            count = update_news()
            logger.info(f"Atualização de notícias concluída. {count} novas notícias adicionadas.")
        except Exception as e:
            logger.error(f"Erro na atualização de notícias: {str(e)}")
    
    def update_weather_job(self):
        """Job para atualizar previsão do tempo"""
        try:
            logger.info("Atualizando previsão do tempo...")
            from src.services.weather_api import weather_service
            success = weather_service.update_weather_news()
            
            if success:
                logger.info("Previsão do tempo atualizada com sucesso.")
            else:
                logger.warning("Falha na atualização da previsão do tempo.")
        except Exception as e:
            logger.error(f"Erro na atualização do tempo: {str(e)}")
    
    def cleanup_job(self):
        """Job para limpeza de dados antigos"""
        try:
            logger.info("Iniciando limpeza de dados antigos...")
            from src.services.news_fetcher import NewsFetcher
            fetcher = NewsFetcher()
            fetcher.cleanup_old_news()
            logger.info("Limpeza de dados concluída.")
        except Exception as e:
            logger.error(f"Erro na limpeza de dados: {str(e)}")
    
    def status_log_job(self):
        """Job para log de status do sistema"""
        try:
            current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            logger.info(f"Sistema de rádio online - Status: OK - {current_time}")
        except Exception as e:
            logger.error(f"Erro no log de status: {str(e)}")
    
    def start(self):
        """Inicia o scheduler em uma thread separada"""
        if self.running:
            logger.warning("Scheduler já está rodando")
            return
        
        self.setup_schedules()
        self.running = True
        
        def run_scheduler():
            logger.info("Scheduler iniciado")
            while self.running:
                schedule.run_pending()
                time.sleep(60)  # Verifica a cada minuto
            logger.info("Scheduler parado")
        
        self.scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
        self.scheduler_thread.start()
        
        # Executa uma atualização inicial de notícias
        self.update_news_job()
    
    def stop(self):
        """Para o scheduler"""
        self.running = False
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)
        logger.info("Scheduler parado")
    
    def get_status(self):
        """Retorna o status do scheduler"""
        return {
            'running': self.running,
            'next_jobs': [
                {
                    'job': str(job.job_func),
                    'next_run': job.next_run.isoformat() if job.next_run else None
                }
                for job in schedule.jobs
            ]
        }

# Instância global do scheduler
radio_scheduler = RadioScheduler()

