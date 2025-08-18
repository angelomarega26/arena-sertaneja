import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
from src.models.user import db
from src.routes.user import user_bp

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.config['SECRET_KEY'] = 'asdf#FGSgvasgf$5$WGT'

# Habilita CORS para todas as rotas
CORS(app)

app.register_blueprint(user_bp, url_prefix='/api')

# Configuração do banco de dados
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Rotas simples da rádio
@app.route('/api/radio/status')
def radio_status():
    return jsonify({
        'system_status': 'online',
        'music_library': {'total': 150},
        'news_content': {'total': 25}
    })

@app.route('/api/radio/current-program')
def current_program():
    from datetime import datetime
    now = datetime.now()
    hour = now.hour
    
    if 6 <= hour < 12:
        program = {'program_name': 'Manhã Sertaneja', 'music_type': 'sertanejo_raiz'}
    elif 12 <= hour < 18:
        program = {'program_name': 'Sertanejo Atual', 'music_type': 'sertanejo_atual'}
    elif 18 <= hour < 21:
        program = {'program_name': 'Final de Tarde', 'music_type': 'sertanejo_raiz'}
    else:
        program = {'program_name': 'Flashback Internacional', 'music_type': 'internacional'}
    
    program['current_time'] = now.strftime('%H:%M')
    return jsonify(program)

@app.route('/api/radio/news')
def get_news():
    from flask import request
    news_type = request.args.get('type', 'nacional')
    limit = int(request.args.get('limit', 5))
    
    # Dados simulados para teste
    sample_news = [
        {
            'title': 'Notícia de Teste 1',
            'content': 'Esta é uma notícia de teste para verificar o funcionamento do sistema.',
            'source': 'Fonte Teste',
            'published_at': '2025-08-12T15:30:00'
        },
        {
            'title': 'Notícia de Teste 2',
            'content': 'Segunda notícia de teste com mais conteúdo para demonstração.',
            'source': 'Fonte Teste',
            'published_at': '2025-08-12T14:30:00'
        }
    ]
    
    return jsonify(sample_news[:limit])

with app.app_context():
    db.create_all()

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    static_folder_path = app.static_folder
    if static_folder_path is None:
            return "Static folder not configured", 404

    if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
        return send_from_directory(static_folder_path, path)
    else:
        index_path = os.path.join(static_folder_path, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(static_folder_path, 'index.html')
        else:
            return "index.html not found", 404

if __name__ == '__main__':
    print("Iniciando Rádio Online - Versão Simplificada...")
    app.run(host='0.0.0.0', port=5002, debug=False)

