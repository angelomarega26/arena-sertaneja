# Manual do Usuário - Rádio Sertaneja Online

## Visão Geral

A Rádio Sertaneja Online é um sistema completo de transmissão de rádio via internet, desenvolvido especialmente para Pederneiras - SP. O sistema oferece programação musical automatizada, notícias atualizadas e previsão do tempo.

## Características Principais

### 🎵 Programação Musical Automatizada
- **06:00 - 12:00**: Manhã Sertaneja (Modas de viola e sertanejo raiz)
- **12:00 - 18:00**: Sertanejo Atual (Sucessos do momento)
- **18:00 - 21:00**: Final de Tarde (Modas de viola e clássicos)
- **21:00 - 06:00**: Flashback Internacional (Anos 80 e 90)

### 📰 Sistema de Notícias
- Notícias nacionais atualizadas automaticamente
- Notícias locais de Pederneiras e região
- Previsão do tempo local em tempo real

### 🌐 Interface Web Responsiva
- Design moderno e profissional
- Compatível com desktop e mobile
- Player de áudio integrado
- Controle de volume

## Como Usar

### Acessando a Rádio
1. Abra seu navegador web
2. Acesse o endereço da rádio
3. A interface será carregada automaticamente

### Player de Áudio
- **Botão Play/Pause**: Inicia ou para a transmissão
- **Controle de Volume**: Ajuste o volume usando o slider
- **Informações do Programa**: Mostra o programa atual e horário

### Seção de Notícias
- **Nacional**: Notícias do Brasil
- **Pederneiras**: Notícias locais e regionais
- **Tempo**: Previsão meteorológica

### Programação
A programação é exibida em tempo real, destacando o programa atual.

## Instalação e Configuração

### Requisitos do Sistema
- Python 3.11+
- Flask e dependências
- Conexão com internet
- Navegador web moderno

### Instalação
```bash
# Clone o projeto
cd radio_automation_system

# Ative o ambiente virtual
source venv/bin/activate

# Instale as dependências
pip install -r requirements.txt

# Execute o servidor
python src/main.py
```

### Configuração
1. O sistema usa SQLite como banco de dados (criado automaticamente)
2. As notícias são atualizadas automaticamente a cada 30 minutos
3. A previsão do tempo é atualizada a cada 2 horas
4. O sistema funciona 24/7 sem intervenção manual

## Arquitetura do Sistema

### Backend (Flask)
- **API REST**: Endpoints para dados da rádio
- **Scheduler**: Automação de tarefas
- **News Fetcher**: Coleta automática de notícias
- **Weather Service**: Integração com API meteorológica

### Frontend (HTML/CSS/JavaScript)
- **Interface Responsiva**: Design adaptável
- **Player Integrado**: Controles de áudio
- **Atualizações em Tempo Real**: JavaScript assíncrono

### Banco de Dados
- **SQLite**: Armazenamento local
- **Tabelas**: Programação, notícias, configurações

## APIs Utilizadas

### Notícias
- **Agência Brasil**: RSS feed oficial
- **G1**: Notícias nacionais
- **Fontes Locais**: Configuráveis

### Previsão do Tempo
- **Open-Meteo**: API gratuita e confiável
- **Localização**: Pederneiras, SP (-22.3517, -48.7750)

## Manutenção

### Logs do Sistema
- Logs são gerados automaticamente
- Localização: Console do servidor
- Níveis: INFO, WARNING, ERROR

### Backup
- Banco de dados: `src/database/app.db`
- Configurações: Arquivos Python
- Backup recomendado: Diário

### Atualizações
- Notícias: Automáticas a cada 30 minutos
- Tempo: Automáticas a cada 2 horas
- Sistema: Manual (quando necessário)

## Solução de Problemas

### Problemas Comuns

**Servidor não inicia**
- Verifique se a porta 5000 está livre
- Confirme se todas as dependências estão instaladas
- Verifique os logs de erro

**Notícias não carregam**
- Verifique conexão com internet
- Confirme se as URLs dos RSS estão funcionando
- Reinicie o scheduler

**Player não funciona**
- Verifique se o navegador suporta HTML5 audio
- Confirme se não há bloqueadores de conteúdo
- Teste em navegador diferente

### Contato para Suporte
- Consulte os logs do sistema
- Verifique a documentação técnica
- Entre em contato com o desenvolvedor

## Expansões Futuras

### Funcionalidades Planejadas
- Stream de áudio real (Icecast/Shoutcast)
- Sistema de playlist dinâmica
- Integração com redes sociais
- App mobile nativo
- Sistema de ouvintes online
- Chat ao vivo
- Pedidos musicais

### Melhorias Técnicas
- CDN para melhor performance
- Sistema de cache avançado
- Monitoramento em tempo real
- Backup automático na nuvem

## Licença e Créditos

Sistema desenvolvido para demonstração de rádio online.
Utiliza tecnologias open source e APIs públicas.

**Tecnologias Utilizadas:**
- Flask (Python)
- SQLite
- HTML5/CSS3/JavaScript
- Font Awesome (ícones)
- Open-Meteo API (tempo)

---

*Manual atualizado em: Agosto 2025*

