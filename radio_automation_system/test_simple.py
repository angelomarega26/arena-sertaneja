#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return '<h1>Teste Flask - Rádio Online</h1><p>Servidor funcionando!</p>'

@app.route('/test')
def test():
    return {'status': 'ok', 'message': 'API funcionando'}

if __name__ == '__main__':
    print("Iniciando servidor de teste...")
    app.run(host='0.0.0.0', port=5001, debug=False)

