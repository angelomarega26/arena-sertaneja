from src.models.user import db
from datetime import datetime

class RadioSchedule(db.Model):
    __tablename__ = 'radio_schedule'
    
    id = db.Column(db.Integer, primary_key=True)
    time_slot = db.Column(db.String(10), nullable=False)  # e.g., "06:00", "12:00", "21:00"
    music_type = db.Column(db.String(50), nullable=False)  # "sertanejo_atual", "moda_viola", "internacional_80_90"
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'time_slot': self.time_slot,
            'music_type': self.music_type,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class NewsSchedule(db.Model):
    __tablename__ = 'news_schedule'
    
    id = db.Column(db.Integer, primary_key=True)
    news_type = db.Column(db.String(50), nullable=False)  # "nacional", "local", "weather"
    frequency_minutes = db.Column(db.Integer, default=60)  # Frequência em minutos
    last_update = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'news_type': self.news_type,
            'frequency_minutes': self.frequency_minutes,
            'last_update': self.last_update.isoformat() if self.last_update else None,
            'is_active': self.is_active
        }

class MusicLibrary(db.Model):
    __tablename__ = 'music_library'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    artist = db.Column(db.String(200), nullable=False)
    genre = db.Column(db.String(50), nullable=False)  # "sertanejo_atual", "moda_viola", "internacional_80_90"
    file_path = db.Column(db.String(500), nullable=False)
    duration_seconds = db.Column(db.Integer)
    play_count = db.Column(db.Integer, default=0)
    last_played = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'artist': self.artist,
            'genre': self.genre,
            'file_path': self.file_path,
            'duration_seconds': self.duration_seconds,
            'play_count': self.play_count,
            'last_played': self.last_played.isoformat() if self.last_played else None,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class NewsContent(db.Model):
    __tablename__ = 'news_content'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    content = db.Column(db.Text, nullable=False)
    source = db.Column(db.String(100), nullable=False)
    news_type = db.Column(db.String(50), nullable=False)  # "nacional", "local", "weather"
    published_at = db.Column(db.DateTime, nullable=False)
    fetched_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'source': self.source,
            'news_type': self.news_type,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'fetched_at': self.fetched_at.isoformat() if self.fetched_at else None,
            'is_active': self.is_active
        }

