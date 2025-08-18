// Configurações da aplicação
const API_BASE_URL = '/api/radio';
let isPlaying = false;
let currentAudio = null;

// Inicialização da aplicação
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
    startPeriodicUpdates();
});

// Inicialização
function initializeApp() {
    updateCurrentTime();
    loadCurrentProgram();
    loadNews();
    loadStatistics();
    updateWeatherInfo();
}

// Event Listeners
function setupEventListeners() {
    // Player controls
    const playBtn = document.getElementById('playBtn');
    const volumeSlider = document.getElementById('volumeSlider');
    
    playBtn.addEventListener('click', togglePlay);
    volumeSlider.addEventListener('input', adjustVolume);
    
    // News tabs
    const tabBtns = document.querySelectorAll('.tab-btn');
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => switchNewsTab(btn.dataset.tab));
    });
}

// Atualização periódica
function startPeriodicUpdates() {
    // Atualiza o horário a cada segundo
    setInterval(updateCurrentTime, 1000);
    
    // Atualiza o programa atual a cada minuto
    setInterval(loadCurrentProgram, 60000);
    
    // Atualiza as notícias a cada 5 minutos
    setInterval(loadNews, 300000);
    
    // Atualiza as estatísticas a cada 2 minutos
    setInterval(loadStatistics, 120000);
    
    // Atualiza a previsão do tempo a cada 30 minutos
    setInterval(updateWeatherInfo, 1800000);
}

// Funções de tempo
function updateCurrentTime() {
    const now = new Date();
    const timeString = now.toLocaleTimeString('pt-BR', {
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    });
    document.getElementById('currentTime').textContent = timeString;
}

// Funções do player
function togglePlay() {
    const playBtn = document.getElementById('playBtn');
    const icon = playBtn.querySelector('i');
    
    if (!isPlaying) {
        // Simula o início da reprodução (aqui você conectaria com o stream real)
        playBtn.classList.add('loading');
        
        setTimeout(() => {
            playBtn.classList.remove('loading');
            playBtn.classList.add('playing');
            icon.className = 'fas fa-pause';
            isPlaying = true;
            
            // Aqui você iniciaria o stream de áudio real
            // startAudioStream();
        }, 1000);
    } else {
        // Para a reprodução
        playBtn.classList.remove('playing');
        icon.className = 'fas fa-play';
        isPlaying = false;
        
        // Aqui você pararia o stream de áudio real
        // stopAudioStream();
    }
}

function adjustVolume() {
    const volume = document.getElementById('volumeSlider').value;
    // Aqui você ajustaria o volume do stream de áudio real
    console.log('Volume ajustado para:', volume);
}

// Funções de programa
async function loadCurrentProgram() {
    try {
        const response = await fetch(`${API_BASE_URL}/current-program`);
        if (response.ok) {
            const data = await response.json();
            document.getElementById('currentProgram').textContent = data.program_name;
            document.getElementById('programDescription').textContent = `Tocando ${data.music_type.replace('_', ' ')} - ${data.current_time}`;
            
            // Atualiza a programação visual
            updateScheduleHighlight(data.current_time);
        }
    } catch (error) {
        console.error('Erro ao carregar programa atual:', error);
        document.getElementById('currentProgram').textContent = 'Erro ao carregar';
        document.getElementById('programDescription').textContent = 'Tente novamente mais tarde';
    }
}

function updateScheduleHighlight(currentTime) {
    const scheduleItems = document.querySelectorAll('.schedule-item');
    const hour = parseInt(currentTime.split(':')[0]);
    
    scheduleItems.forEach(item => item.classList.remove('active'));
    
    if (hour >= 6 && hour < 12) {
        scheduleItems[0].classList.add('active'); // Manhã
    } else if (hour >= 12 && hour < 18) {
        scheduleItems[1].classList.add('active'); // Meio do dia
    } else if (hour >= 18 && hour < 21) {
        scheduleItems[2].classList.add('active'); // Final de tarde
    } else {
        scheduleItems[3].classList.add('active'); // Noite
    }
}

// Funções de notícias
async function loadNews() {
    const newsTypes = ['nacional', 'local', 'weather'];
    
    for (const type of newsTypes) {
        try {
            const response = await fetch(`${API_BASE_URL}/news?type=${type}&limit=5`);
            if (response.ok) {
                const news = await response.json();
                displayNews(type, news);
            }
        } catch (error) {
            console.error(`Erro ao carregar notícias ${type}:`, error);
            displayNewsError(type);
        }
    }
}

function displayNews(type, news) {
    const container = document.getElementById(type);
    
    if (news.length === 0) {
        container.innerHTML = '<div class="news-loading">Nenhuma notícia disponível</div>';
        return;
    }
    
    const newsHTML = news.map(item => `
        <div class="news-item">
            <h4>${item.title}</h4>
            <p>${item.content.substring(0, 200)}${item.content.length > 200 ? '...' : ''}</p>
            <div class="news-meta">
                ${item.source} - ${formatDate(item.published_at)}
            </div>
        </div>
    `).join('');
    
    container.innerHTML = newsHTML;
}

function displayNewsError(type) {
    const container = document.getElementById(type);
    container.innerHTML = '<div class="news-loading">Erro ao carregar notícias</div>';
}

function switchNewsTab(tabName) {
    // Atualiza botões
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
    
    // Atualiza conteúdo
    document.querySelectorAll('.news-tab-content').forEach(content => {
        content.classList.remove('active');
    });
    document.getElementById(tabName).classList.add('active');
}

// Funções de estatísticas
async function loadStatistics() {
    try {
        const response = await fetch(`${API_BASE_URL}/status`);
        if (response.ok) {
            const data = await response.json();
            
            document.getElementById('totalMusic').textContent = data.music_library.total;
            document.getElementById('totalNews').textContent = data.news_content.total;
            document.getElementById('systemStatus').textContent = data.system_status;
            
            // Atualiza cor do status
            const statusElement = document.getElementById('systemStatus');
            statusElement.style.color = data.system_status === 'online' ? '#27ae60' : '#e74c3c';
        }
    } catch (error) {
        console.error('Erro ao carregar estatísticas:', error);
        document.getElementById('systemStatus').textContent = 'Erro';
        document.getElementById('systemStatus').style.color = '#e74c3c';
    }
}

// Funções de clima
async function updateWeatherInfo() {
    try {
        const response = await fetch(`${API_BASE_URL}/news?type=weather&limit=1`);
        if (response.ok) {
            const weatherData = await response.json();
            if (weatherData.length > 0) {
                const weather = weatherData[0];
                const weatherSpan = document.querySelector('#weatherInfo span');
                
                // Extrai temperatura do conteúdo (formato simples)
                const tempMatch = weather.content.match(/(\d+°C)/);
                if (tempMatch) {
                    weatherSpan.textContent = tempMatch[1];
                } else {
                    weatherSpan.textContent = 'Tempo';
                }
            }
        }
    } catch (error) {
        console.error('Erro ao carregar informações do tempo:', error);
        document.querySelector('#weatherInfo span').textContent = 'N/A';
    }
}

// Funções utilitárias
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('pt-BR', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Função para simular stream de áudio (para demonstração)
function startAudioStream() {
    // Em uma implementação real, você conectaria com um stream de áudio
    console.log('Iniciando stream de áudio...');
    
    // Exemplo de como você poderia usar o elemento audio
    const audioElement = document.getElementById('radioStream');
    // audioElement.src = 'URL_DO_SEU_STREAM';
    // audioElement.play();
}

function stopAudioStream() {
    console.log('Parando stream de áudio...');
    
    const audioElement = document.getElementById('radioStream');
    audioElement.pause();
}

// Tratamento de erros globais
window.addEventListener('error', function(e) {
    console.error('Erro na aplicação:', e.error);
});

// Tratamento de erros de rede
window.addEventListener('online', function() {
    console.log('Conexão restaurada');
    loadCurrentProgram();
    loadNews();
    loadStatistics();
});

window.addEventListener('offline', function() {
    console.log('Conexão perdida');
    document.getElementById('systemStatus').textContent = 'Offline';
    document.getElementById('systemStatus').style.color = '#e74c3c';
});



// Funções para narrativas de rodeio
function checkRodeoNarrative() {
    fetch(`${API_BASE_URL}/rodeo/narrative`)
        .then(response => {
            if (response.status === 204) {
                // Nenhuma narrativa disponível
                return null;
            }
            return response.json();
        })
        .then(data => {
            if (data) {
                showRodeoNarrative(data);
            }
        })
        .catch(error => console.error('Erro ao verificar narrativa de rodeio:', error));
}

function showRodeoNarrative(narrative) {
    // Criar elemento para mostrar a narrativa
    const narrativeElement = document.createElement('div');
    narrativeElement.className = 'rodeo-narrative';
    narrativeElement.innerHTML = `
        <div class="narrative-content">
            <i class="fas fa-horse-head"></i>
            <p>${narrative.text}</p>
            <span class="narrative-type">${getTypeDisplayName(narrative.type)}</span>
        </div>
    `;
    
    // Adicionar ao player
    const playerSection = document.querySelector('.player-section');
    playerSection.appendChild(narrativeElement);
    
    // Remover após a duração especificada
    setTimeout(() => {
        narrativeElement.remove();
    }, narrative.duration * 1000);
    
    console.log(`Narrativa de rodeio: ${narrative.type} - ${narrative.text}`);
}

function getTypeDisplayName(type) {
    const typeNames = {
        'abertura': '🎯 Abertura',
        'montaria': '🐂 Montaria',
        'queda': '💥 Queda',
        'sucesso': '🏆 Sucesso',
        'ambiente': '🌟 Ambiente',
        'tradicao': '🤠 Tradição',
        'preparacao': '⚡ Preparação',
        'palhacos': '🤡 Palhaços',
        'galera': '👏 Galera',
        'final': '🌅 Final'
    };
    return typeNames[type] || type;
}

function loadRodeoStatistics() {
    fetch(`${API_BASE_URL}/rodeo/statistics`)
        .then(response => response.json())
        .then(data => {
            console.log('Estatísticas de narrativas de rodeio:', data);
            // Pode ser usado para mostrar estatísticas no painel admin
        })
        .catch(error => console.error('Erro ao carregar estatísticas de rodeio:', error));
}

// Modificar a função de carregamento do programa para incluir verificação de narrativa
function loadCurrentProgram() {
    fetch(`${API_BASE_URL}/current-program`)
        .then(response => response.json())
        .then(data => {
            document.getElementById('currentProgram').textContent = data.program_name;
            document.getElementById('currentTime').textContent = data.current_time;
            
            // Verificar narrativa de rodeio apenas para programas sertanejos
            if (data.program_name.includes('Sertaneja') || data.program_name.includes('Tarde')) {
                // Chance aleatória de mostrar narrativa (simulação)
                if (Math.random() < 0.3) { // 30% de chance
                    setTimeout(checkRodeoNarrative, 2000); // Aguarda 2 segundos
                }
            }
        })
        .catch(error => console.error('Erro ao buscar programa atual:', error));
}

