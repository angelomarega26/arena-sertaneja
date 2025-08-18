# Guia de Implementação - Streaming de Áudio Real

## Visão Geral

Este guia explica como implementar streaming de áudio real na Rádio Sertaneja Online, transformando o sistema atual em uma rádio funcional com transmissão de música.

## Opções de Streaming

### 1. Icecast (Recomendado)
Servidor de streaming open source, ideal para rádios online.

#### Instalação do Icecast
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install icecast2

# Configuração básica
sudo nano /etc/icecast2/icecast.xml
```

#### Configuração Básica do Icecast
```xml
<icecast>
    <location>Pederneiras, SP</location>
    <admin>admin@radiosertaneja.com</admin>
    
    <limits>
        <clients>100</clients>
        <sources>2</sources>
        <queue-size>524288</queue-size>
        <client-timeout>30</client-timeout>
        <header-timeout>15</header-timeout>
        <source-timeout>10</source-timeout>
    </limits>
    
    <authentication>
        <source-password>senha_fonte</source-password>
        <relay-password>senha_relay</relay-password>
        <admin-user>admin</admin-user>
        <admin-password>senha_admin</admin-password>
    </authentication>
    
    <hostname>localhost</hostname>
    <listen-socket>
        <port>8000</port>
    </listen-socket>
    
    <mount>
        <mount-name>/radio</mount-name>
        <password>senha_fonte</password>
        <max-listeners>100</max-listeners>
        <dump-file>/var/log/icecast2/radio.dump</dump-file>
        <burst-on-connect>1</burst-on-connect>
        <fallback-mount>/silence.mp3</fallback-mount>
        <fallback-override>1</fallback-override>
    </mount>
    
    <fileserve>1</fileserve>
    <paths>
        <basedir>/usr/share/icecast2</basedir>
        <logdir>/var/log/icecast2</logdir>
        <webroot>/usr/share/icecast2/web</webroot>
        <adminroot>/usr/share/icecast2/admin</adminroot>
        <alias source="/" destination="/status.xsl"/>
    </paths>
    
    <logging>
        <accesslog>access.log</accesslog>
        <errorlog>error.log</errorlog>
        <loglevel>3</loglevel>
    </logging>
</icecast>
```

### 2. Liquidsoap (Automação)
Software para automação de rádio que funciona com Icecast.

#### Instalação do Liquidsoap
```bash
# Ubuntu/Debian
sudo apt install liquidsoap

# Ou via OPAM (mais recente)
opam install liquidsoap
```

#### Script Básico do Liquidsoap
```liquidsoap
#!/usr/bin/liquidsoap

# Configurações
set("log.file.path", "/var/log/liquidsoap/radio.log")
set("server.telnet", true)
set("server.telnet.port", 1234)

# Diretórios de música
sertanejo_raiz = "/home/ubuntu/musicas/sertanejo_raiz"
sertanejo_atual = "/home/ubuntu/musicas/sertanejo_atual"
internacional = "/home/ubuntu/musicas/internacional"

# Playlists por horário
manha = playlist(mode="randomize", reload_mode="watch", sertanejo_raiz)
meio_dia = playlist(mode="randomize", reload_mode="watch", sertanejo_atual)
tarde = playlist(mode="randomize", reload_mode="watch", sertanejo_raiz)
noite = playlist(mode="randomize", reload_mode="watch", internacional)

# Programação por horário
def programacao() =
  hora = int_of_float(time.hour())
  if hora >= 6 and hora < 12 then
    manha
  elsif hora >= 12 and hora < 18 then
    meio_dia
  elsif hora >= 18 and hora < 21 then
    tarde
  else
    noite
  end
end

# Fonte principal
radio = switch(track_sensitive=false, [
  ({6h-12h}, manha),
  ({12h-18h}, meio_dia),
  ({18h-21h}, tarde),
  ({21h-6h}, noite)
])

# Jingles e vinhetas (opcional)
jingles = playlist(mode="randomize", "/home/ubuntu/jingles")
radio = random(weights=[1, 10], [jingles, radio])

# Normalização de áudio
radio = normalize(radio)

# Saída para Icecast
output.icecast(%mp3(bitrate=128),
  host="localhost", port=8000, password="senha_fonte",
  mount="radio", radio)
```

## Integração com o Sistema Atual

### 1. Atualizar o Frontend

#### Modificar script.js
```javascript
// Adicionar ao script.js existente

function startAudioStream() {
    const audioElement = document.getElementById('radioStream');
    // URL do stream Icecast
    audioElement.src = 'http://localhost:8000/radio';
    audioElement.load();
    audioElement.play().catch(e => {
        console.error('Erro ao iniciar stream:', e);
        // Fallback para stream alternativo se necessário
    });
}

function stopAudioStream() {
    const audioElement = document.getElementById('radioStream');
    audioElement.pause();
    audioElement.src = '';
}

// Monitorar status do stream
function monitorStream() {
    const audioElement = document.getElementById('radioStream');
    
    audioElement.addEventListener('loadstart', () => {
        console.log('Carregando stream...');
        updatePlayerStatus('loading');
    });
    
    audioElement.addEventListener('canplay', () => {
        console.log('Stream pronto para reprodução');
        updatePlayerStatus('ready');
    });
    
    audioElement.addEventListener('playing', () => {
        console.log('Stream reproduzindo');
        updatePlayerStatus('playing');
    });
    
    audioElement.addEventListener('error', (e) => {
        console.error('Erro no stream:', e);
        updatePlayerStatus('error');
    });
}

function updatePlayerStatus(status) {
    const playBtn = document.getElementById('playBtn');
    const icon = playBtn.querySelector('i');
    
    switch(status) {
        case 'loading':
            playBtn.classList.add('loading');
            break;
        case 'ready':
            playBtn.classList.remove('loading');
            break;
        case 'playing':
            playBtn.classList.remove('loading');
            playBtn.classList.add('playing');
            icon.className = 'fas fa-pause';
            break;
        case 'error':
            playBtn.classList.remove('loading', 'playing');
            icon.className = 'fas fa-exclamation-triangle';
            break;
    }
}

// Inicializar monitoramento
document.addEventListener('DOMContentLoaded', function() {
    monitorStream();
});
```

### 2. Adicionar Rota de Status do Stream

#### Atualizar routes/radio.py
```python
import requests
from xml.etree import ElementTree as ET

@radio_bp.route('/stream-status')
def stream_status():
    """Verifica status do stream Icecast"""
    try:
        # Consulta status do Icecast
        response = requests.get('http://localhost:8000/status-json.xsl', timeout=5)
        if response.status_code == 200:
            data = response.json()
            
            # Extrai informações do mount point
            sources = data.get('icestats', {}).get('source', [])
            if not isinstance(sources, list):
                sources = [sources]
            
            radio_mount = None
            for source in sources:
                if source.get('mount') == '/radio':
                    radio_mount = source
                    break
            
            if radio_mount:
                return jsonify({
                    'status': 'online',
                    'listeners': radio_mount.get('listeners', 0),
                    'bitrate': radio_mount.get('bitrate', 0),
                    'title': radio_mount.get('title', 'Rádio Sertaneja'),
                    'genre': radio_mount.get('genre', 'Sertanejo'),
                    'url': 'http://localhost:8000/radio'
                })
        
        return jsonify({'status': 'offline', 'error': 'Stream não encontrado'})
        
    except Exception as e:
        return jsonify({'status': 'error', 'error': str(e)})

@radio_bp.route('/now-playing')
def now_playing():
    """Retorna informações da música atual"""
    try:
        # Consulta metadados do Liquidsoap via telnet
        import telnetlib
        
        tn = telnetlib.Telnet('localhost', 1234, timeout=5)
        tn.write(b'request.metadata\n')
        response = tn.read_until(b'\n', timeout=2)
        tn.close()
        
        # Parse da resposta (formato: artist="Artista" title="Música")
        metadata = response.decode('utf-8').strip()
        
        # Extração simples (pode ser melhorada com regex)
        artist = ""
        title = ""
        
        if 'artist=' in metadata:
            artist = metadata.split('artist="')[1].split('"')[0]
        if 'title=' in metadata:
            title = metadata.split('title="')[1].split('"')[0]
        
        return jsonify({
            'artist': artist,
            'title': title,
            'full_title': f"{artist} - {title}" if artist and title else "Rádio Sertaneja"
        })
        
    except Exception as e:
        return jsonify({
            'artist': '',
            'title': 'Rádio Sertaneja Online',
            'full_title': 'Rádio Sertaneja Online'
        })
```

## Organização da Biblioteca Musical

### Estrutura de Diretórios
```
/home/ubuntu/musicas/
├── sertanejo_raiz/
│   ├── tonico_e_tinoco/
│   ├── tiao_carreiro_e_pardinho/
│   ├── milionario_e_jose_rico/
│   └── ...
├── sertanejo_atual/
│   ├── gusttavo_lima/
│   ├── marilia_mendonca/
│   ├── henrique_e_juliano/
│   └── ...
├── internacional/
│   ├── anos_80/
│   ├── anos_90/
│   └── ...
└── jingles/
    ├── vinheta_abertura.mp3
    ├── vinheta_noticias.mp3
    └── ...
```

### Script de Organização
```python
#!/usr/bin/env python3
import os
import shutil
from mutagen.mp3 import MP3
from mutagen.id3 import ID3

def organize_music_library():
    """Organiza biblioteca musical por gênero e artista"""
    
    source_dir = "/home/ubuntu/musicas_raw"
    target_dirs = {
        'sertanejo_raiz': "/home/ubuntu/musicas/sertanejo_raiz",
        'sertanejo_atual': "/home/ubuntu/musicas/sertanejo_atual",
        'internacional': "/home/ubuntu/musicas/internacional"
    }
    
    # Criar diretórios se não existirem
    for dir_path in target_dirs.values():
        os.makedirs(dir_path, exist_ok=True)
    
    # Processar arquivos MP3
    for filename in os.listdir(source_dir):
        if filename.lower().endswith('.mp3'):
            file_path = os.path.join(source_dir, filename)
            
            try:
                # Ler metadados
                audio = MP3(file_path, ID3=ID3)
                genre = str(audio.get('TCON', [''])[0]).lower()
                artist = str(audio.get('TPE1', ['Desconhecido'])[0])
                
                # Determinar categoria
                if 'sertanejo' in genre or 'country' in genre:
                    if any(classic in artist.lower() for classic in 
                           ['tonico', 'tinoco', 'tião carreiro', 'milionário']):
                        category = 'sertanejo_raiz'
                    else:
                        category = 'sertanejo_atual'
                else:
                    category = 'internacional'
                
                # Criar diretório do artista
                artist_dir = os.path.join(target_dirs[category], 
                                        artist.replace('/', '_'))
                os.makedirs(artist_dir, exist_ok=True)
                
                # Mover arquivo
                target_path = os.path.join(artist_dir, filename)
                shutil.move(file_path, target_path)
                
                print(f"Movido: {filename} -> {category}/{artist}")
                
            except Exception as e:
                print(f"Erro ao processar {filename}: {e}")

if __name__ == "__main__":
    organize_music_library()
```

## Configuração de Produção

### 1. Nginx como Proxy Reverso
```nginx
server {
    listen 80;
    server_name radiosertaneja.com.br;
    
    # Interface web
    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    # Stream de áudio
    location /stream {
        proxy_pass http://localhost:8000/radio;
        proxy_set_header Host $host;
        proxy_buffering off;
    }
    
    # Status do Icecast
    location /icecast {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
    }
}
```

### 2. Systemd Services

#### Icecast Service
```ini
[Unit]
Description=Icecast streaming media server
After=network.target

[Service]
Type=forking
User=icecast2
Group=icecast
ExecStart=/usr/bin/icecast2 -b -c /etc/icecast2/icecast.xml
ExecReload=/bin/kill -HUP $MAINPID
KillMode=mixed

[Install]
WantedBy=multi-user.target
```

#### Liquidsoap Service
```ini
[Unit]
Description=Liquidsoap radio automation
After=network.target icecast2.service
Requires=icecast2.service

[Service]
Type=forking
User=liquidsoap
Group=liquidsoap
ExecStart=/usr/bin/liquidsoap /etc/liquidsoap/radio.liq
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### 3. Monitoramento

#### Script de Monitoramento
```bash
#!/bin/bash
# monitor_radio.sh

LOG_FILE="/var/log/radio_monitor.log"

check_icecast() {
    if ! pgrep -x "icecast2" > /dev/null; then
        echo "$(date): Icecast não está rodando, reiniciando..." >> $LOG_FILE
        systemctl restart icecast2
    fi
}

check_liquidsoap() {
    if ! pgrep -x "liquidsoap" > /dev/null; then
        echo "$(date): Liquidsoap não está rodando, reiniciando..." >> $LOG_FILE
        systemctl restart liquidsoap
    fi
}

check_stream() {
    if ! curl -s http://localhost:8000/radio > /dev/null; then
        echo "$(date): Stream não está acessível" >> $LOG_FILE
    fi
}

check_icecast
check_liquidsoap
check_stream
```

#### Crontab
```bash
# Monitorar a cada 5 minutos
*/5 * * * * /usr/local/bin/monitor_radio.sh

# Reiniciar Liquidsoap diariamente às 3h (manutenção)
0 3 * * * systemctl restart liquidsoap
```

## Considerações Legais

### Direitos Autorais
- Obter licenças ECAD para música brasileira
- Licenças internacionais para música estrangeira
- Considerar usar apenas música livre de direitos
- Implementar sistema de relatórios de execução

### Regulamentação
- Registro na ANATEL (se necessário)
- Cumprimento da Lei Geral de Proteção de Dados
- Termos de uso e política de privacidade

## Custos Estimados

### Infraestrutura Mensal
- **Servidor VPS**: R$ 50-150/mês
- **Largura de banda**: R$ 100-300/mês (100 ouvintes)
- **Domínio**: R$ 40/ano
- **SSL**: Gratuito (Let's Encrypt)

### Licenças Musicais
- **ECAD**: Variável conforme audiência
- **Música internacional**: Consultar organizações locais

### Total Estimado
- **Inicial**: R$ 200-500/mês
- **Com crescimento**: R$ 500-1500/mês

---

*Este guia fornece uma base sólida para implementar streaming real. Ajustes podem ser necessários conforme as necessidades específicas.*

