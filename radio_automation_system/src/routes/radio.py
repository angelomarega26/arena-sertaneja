from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
import random
from src.models.radio_schedule import db, RadioSchedule, NewsSchedule, MusicLibrary, NewsContent
from src.services.rodeo_narrator import rodeo_narrator

radio_bp = Blueprint('radio', __name__)

@radio_bp.route('/schedule', methods=['GET'])
def get_schedule():
    """Retorna a programação atual da rádio"""
    schedules = RadioSchedule.query.filter_by(is_active=True).all()
    return jsonify([schedule.to_dict() for schedule in schedules])

@radio_bp.route('/schedule', methods=['POST'])
def create_schedule():
    """Cria uma nova programação"""
    data = request.get_json()
    
    schedule = RadioSchedule(
        time_slot=data['time_slot'],
        music_type=data['music_type']
    )
    
    db.session.add(schedule)
    db.session.commit()
    
    return jsonify(schedule.to_dict()), 201

@radio_bp.route('/current-program', methods=['GET'])
def get_current_program():
    """Retorna o programa atual baseado no horário"""
    current_time = datetime.now().strftime('%H:%M')
    current_hour = int(current_time.split(':')[0])
    
    # Lógica de programação baseada nos requisitos
    if 6 <= current_hour < 12:  # Manhã
        music_type = "moda_viola"
        program_name = "Manhã Sertaneja - Modas de Viola"
    elif 12 <= current_hour < 18:  # Meio do dia
        music_type = "sertanejo_atual"
        program_name = "Sertanejo Atual"
    elif current_hour >= 21 or current_hour < 6:  # Noite
        music_type = "internacional_80_90"
        program_name = "Flashback Internacional"
    else:  # Final do dia (18h às 21h)
        music_type = "moda_viola"
        program_name = "Final de Tarde - Modas de Viola"
    
    return jsonify({
        'current_time': current_time,
        'program_name': program_name,
        'music_type': music_type
    })

@radio_bp.route('/music/library', methods=['GET'])
def get_music_library():
    """Retorna a biblioteca de músicas"""
    genre = request.args.get('genre')
    
    query = MusicLibrary.query.filter_by(is_active=True)
    if genre:
        query = query.filter_by(genre=genre)
    
    music_list = query.all()
    return jsonify([music.to_dict() for music in music_list])

@radio_bp.route('/music/library', methods=['POST'])
def add_music():
    """Adiciona uma nova música à biblioteca"""
    data = request.get_json()
    
    music = MusicLibrary(
        title=data['title'],
        artist=data['artist'],
        genre=data['genre'],
        file_path=data['file_path'],
        duration_seconds=data.get('duration_seconds')
    )
    
    db.session.add(music)
    db.session.commit()
    
    return jsonify(music.to_dict()), 201

@radio_bp.route('/music/next', methods=['GET'])
def get_next_music():
    """Retorna a próxima música a ser tocada baseada na programação atual"""
    current_program = get_current_program().get_json()
    music_type = current_program['music_type']
    
    # Busca músicas do tipo atual que não foram tocadas recentemente
    recent_threshold = datetime.now() - timedelta(hours=2)
    
    available_music = MusicLibrary.query.filter(
        MusicLibrary.genre == music_type,
        MusicLibrary.is_active == True,
        (MusicLibrary.last_played == None) | (MusicLibrary.last_played < recent_threshold)
    ).all()
    
    if not available_music:
        # Se não há músicas disponíveis, pega qualquer uma do gênero
        available_music = MusicLibrary.query.filter_by(
            genre=music_type,
            is_active=True
        ).all()
    
    if available_music:
        next_music = random.choice(available_music)
        
        # Atualiza estatísticas
        next_music.play_count += 1
        next_music.last_played = datetime.now()
        db.session.commit()
        
        return jsonify(next_music.to_dict())
    else:
        return jsonify({'error': 'Nenhuma música disponível para o gênero atual'}), 404

@radio_bp.route('/news', methods=['GET'])
def get_news():
    """Retorna as notícias mais recentes"""
    news_type = request.args.get('type', 'all')
    limit = request.args.get('limit', 10, type=int)
    
    query = NewsContent.query.filter_by(is_active=True)
    if news_type != 'all':
        query = query.filter_by(news_type=news_type)
    
    news_list = query.order_by(NewsContent.published_at.desc()).limit(limit).all()
    return jsonify([news.to_dict() for news in news_list])

@radio_bp.route('/news', methods=['POST'])
def add_news():
    """Adiciona uma nova notícia"""
    data = request.get_json()
    
    news = NewsContent(
        title=data['title'],
        content=data['content'],
        source=data['source'],
        news_type=data['news_type'],
        published_at=datetime.fromisoformat(data['published_at']) if 'published_at' in data else datetime.now()
    )
    
    db.session.add(news)
    db.session.commit()
    
    return jsonify(news.to_dict()), 201

@radio_bp.route('/news/commercial', methods=['GET'])
def get_commercial_news():
    """Retorna notícias formatadas para comerciais"""
    # Pega uma notícia de cada tipo para o comercial
    nacional = NewsContent.query.filter_by(news_type='nacional', is_active=True).order_by(NewsContent.published_at.desc()).first()
    local = NewsContent.query.filter_by(news_type='local', is_active=True).order_by(NewsContent.published_at.desc()).first()
    weather = NewsContent.query.filter_by(news_type='weather', is_active=True).order_by(NewsContent.published_at.desc()).first()
    
    commercial_content = []
    
    if nacional:
        commercial_content.append({
            'type': 'nacional',
            'title': nacional.title,
            'summary': nacional.content[:200] + '...' if len(nacional.content) > 200 else nacional.content
        })
    
    if local:
        commercial_content.append({
            'type': 'local',
            'title': local.title,
            'summary': local.content[:200] + '...' if len(local.content) > 200 else local.content
        })
    
    if weather:
        commercial_content.append({
            'type': 'weather',
            'title': weather.title,
            'summary': weather.content[:200] + '...' if len(weather.content) > 200 else weather.content
        })
    
    return jsonify({
        'commercial_news': commercial_content,
        'generated_at': datetime.now().isoformat()
    })

@radio_bp.route('/status', methods=['GET'])
def get_radio_status():
    """Retorna o status geral da rádio"""
    current_program = get_current_program().get_json()
    
    # Estatísticas da biblioteca
    total_music = MusicLibrary.query.filter_by(is_active=True).count()
    sertanejo_atual = MusicLibrary.query.filter_by(genre='sertanejo_atual', is_active=True).count()
    moda_viola = MusicLibrary.query.filter_by(genre='moda_viola', is_active=True).count()
    internacional = MusicLibrary.query.filter_by(genre='internacional_80_90', is_active=True).count()
    
    # Estatísticas de notícias
    total_news = NewsContent.query.filter_by(is_active=True).count()
    nacional_news = NewsContent.query.filter_by(news_type='nacional', is_active=True).count()
    local_news = NewsContent.query.filter_by(news_type='local', is_active=True).count()
    weather_news = NewsContent.query.filter_by(news_type='weather', is_active=True).count()
    
    return jsonify({
        'current_program': current_program,
        'music_library': {
            'total': total_music,
            'sertanejo_atual': sertanejo_atual,
            'moda_viola': moda_viola,
            'internacional_80_90': internacional
        },
        'news_content': {
            'total': total_news,
            'nacional': nacional_news,
            'local': local_news,
            'weather': weather_news
        },
        'system_status': 'online',
        'last_update': datetime.now().isoformat()
    })


@radio_bp.route('/rodeo/narrative', methods=['GET'])
def get_rodeo_narrative():
    """Retorna uma narrativa de rodeio baseada no programa atual"""
    narrative = rodeo_narrator.get_narrative_for_time()
    
    if narrative:
        return jsonify(narrative)
    else:
        return jsonify({'message': 'Nenhuma narrativa disponível no momento'}), 204

@radio_bp.route('/rodeo/narrative/custom', methods=['POST'])
def add_custom_rodeo_narrative():
    """Adiciona uma narrativa personalizada de rodeio"""
    data = request.get_json()
    
    try:
        success = rodeo_narrator.add_custom_narrative(
            narrative_type=data['type'],
            text=data['text'],
            duration=data.get('duration', 10)
        )
        
        if success:
            return jsonify({'message': 'Narrativa personalizada adicionada com sucesso'}), 201
        else:
            return jsonify({'error': 'Erro ao adicionar narrativa'}), 400
            
    except KeyError as e:
        return jsonify({'error': f'Campo obrigatório ausente: {str(e)}'}), 400

@radio_bp.route('/rodeo/statistics', methods=['GET'])
def get_rodeo_statistics():
    """Retorna estatísticas das narrativas de rodeio"""
    stats = rodeo_narrator.get_statistics()
    return jsonify(stats)

@radio_bp.route('/music/next-with-narrative', methods=['GET'])
def get_next_music_with_narrative():
    """Retorna a próxima música e narrativa de rodeio se aplicável"""
    # Pega a próxima música
    music_response = get_next_music()
    music_data = music_response.get_json()
    
    if music_response.status_code != 200:
        return music_response
    
    # Verifica se deve incluir narrativa
    current_program = get_current_program().get_json()
    program_name = current_program['program_name']
    
    narrative = None
    if rodeo_narrator.should_play_narrative(program_name):
        narrative = rodeo_narrator.get_narrative(program_name)
    
    response_data = {
        'music': music_data,
        'narrative': narrative,
        'program': current_program
    }
    
    return jsonify(response_data)

