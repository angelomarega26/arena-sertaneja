import requests
import os
from datetime import datetime
import logging
from src.models.radio_schedule import db, NewsContent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WeatherService:
    def __init__(self):
        # Usando Open-Meteo que é gratuito e não requer API key
        self.base_url = "https://api.open-meteo.com/v1/forecast"
        # Coordenadas de Pederneiras, SP
        self.latitude = -22.3517
        self.longitude = -48.7750
        
    def get_current_weather(self):
        """Busca o tempo atual para Pederneiras"""
        try:
            params = {
                'latitude': self.latitude,
                'longitude': self.longitude,
                'current': 'temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m',
                'timezone': 'America/Sao_Paulo'
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            current = data['current']
            
            # Converte código do tempo para descrição
            weather_description = self._get_weather_description(current['weather_code'])
            
            weather_info = {
                'temperature': f"{round(current['temperature_2m'])}°C",
                'humidity': f"{current['relative_humidity_2m']}%",
                'wind_speed': f"{round(current['wind_speed_10m'])} km/h",
                'condition': weather_description,
                'timestamp': current['time']
            }
            
            return weather_info
            
        except Exception as e:
            logger.error(f"Erro ao buscar tempo atual: {str(e)}")
            return None
    
    def get_weekly_forecast(self):
        """Busca a previsão para os próximos 7 dias"""
        try:
            params = {
                'latitude': self.latitude,
                'longitude': self.longitude,
                'daily': 'temperature_2m_max,temperature_2m_min,weather_code',
                'timezone': 'America/Sao_Paulo',
                'forecast_days': 7
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            daily = data['daily']
            
            forecast = []
            days_of_week = ['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo']
            
            for i in range(len(daily['time'])):
                date = datetime.fromisoformat(daily['time'][i])
                day_name = days_of_week[date.weekday()]
                
                if i == 0:
                    day_name = 'Hoje'
                elif i == 1:
                    day_name = 'Amanhã'
                
                forecast_day = {
                    'day': day_name,
                    'date': daily['time'][i],
                    'max_temp': f"{round(daily['temperature_2m_max'][i])}°C",
                    'min_temp': f"{round(daily['temperature_2m_min'][i])}°C",
                    'condition': self._get_weather_description(daily['weather_code'][i])
                }
                
                forecast.append(forecast_day)
            
            return forecast
            
        except Exception as e:
            logger.error(f"Erro ao buscar previsão semanal: {str(e)}")
            return []
    
    def _get_weather_description(self, weather_code):
        """Converte código do tempo em descrição em português"""
        weather_codes = {
            0: 'Céu limpo',
            1: 'Principalmente limpo',
            2: 'Parcialmente nublado',
            3: 'Nublado',
            45: 'Neblina',
            48: 'Neblina com geada',
            51: 'Garoa leve',
            53: 'Garoa moderada',
            55: 'Garoa forte',
            56: 'Garoa gelada leve',
            57: 'Garoa gelada forte',
            61: 'Chuva leve',
            63: 'Chuva moderada',
            65: 'Chuva forte',
            66: 'Chuva gelada leve',
            67: 'Chuva gelada forte',
            71: 'Neve leve',
            73: 'Neve moderada',
            75: 'Neve forte',
            77: 'Granizo',
            80: 'Pancadas de chuva leves',
            81: 'Pancadas de chuva moderadas',
            82: 'Pancadas de chuva fortes',
            85: 'Pancadas de neve leves',
            86: 'Pancadas de neve fortes',
            95: 'Tempestade',
            96: 'Tempestade com granizo leve',
            99: 'Tempestade com granizo forte'
        }
        
        return weather_codes.get(weather_code, 'Condição desconhecida')
    
    def update_weather_news(self):
        """Atualiza as notícias de tempo no banco de dados"""
        try:
            # Busca tempo atual
            current_weather = self.get_current_weather()
            if current_weather:
                today_content = (
                    f"Tempo agora em Pederneiras: {current_weather['temperature']}, "
                    f"{current_weather['condition']}. "
                    f"Umidade: {current_weather['humidity']}, "
                    f"Vento: {current_weather['wind_speed']}."
                )
                
                # Verifica se já existe notícia de tempo para hoje
                today = datetime.now().date()
                existing_today = NewsContent.query.filter(
                    NewsContent.news_type == 'weather',
                    NewsContent.title.contains('Tempo agora'),
                    db.func.date(NewsContent.published_at) == today
                ).first()
                
                if existing_today:
                    # Atualiza a notícia existente
                    existing_today.content = today_content
                    existing_today.fetched_at = datetime.now()
                else:
                    # Cria nova notícia
                    today_news = NewsContent(
                        title='Tempo agora em Pederneiras',
                        content=today_content,
                        source='Open-Meteo',
                        news_type='weather',
                        published_at=datetime.now()
                    )
                    db.session.add(today_news)
            
            # Busca previsão semanal
            weekly_forecast = self.get_weekly_forecast()
            if weekly_forecast:
                week_content = "Previsão para os próximos dias em Pederneiras: "
                for day_data in weekly_forecast[:5]:  # Próximos 5 dias
                    week_content += (
                        f"{day_data['day']}: máxima {day_data['max_temp']}, "
                        f"mínima {day_data['min_temp']}, {day_data['condition']}. "
                    )
                
                # Verifica se já existe previsão semanal para hoje
                existing_week = NewsContent.query.filter(
                    NewsContent.news_type == 'weather',
                    NewsContent.title.contains('Previsão para os próximos dias'),
                    db.func.date(NewsContent.published_at) == today
                ).first()
                
                if existing_week:
                    # Atualiza a previsão existente
                    existing_week.content = week_content
                    existing_week.fetched_at = datetime.now()
                else:
                    # Cria nova previsão
                    week_news = NewsContent(
                        title='Previsão para os próximos dias em Pederneiras',
                        content=week_content,
                        source='Open-Meteo',
                        news_type='weather',
                        published_at=datetime.now()
                    )
                    db.session.add(week_news)
            
            db.session.commit()
            logger.info("Informações meteorológicas atualizadas com sucesso")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao atualizar informações meteorológicas: {str(e)}")
            db.session.rollback()
            return False

# Instância global do serviço de tempo
weather_service = WeatherService()

