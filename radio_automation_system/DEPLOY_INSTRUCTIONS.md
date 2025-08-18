# Instruções de Deploy - Arena Sertaneja

## Opções de Hospedagem Gratuita

### 1. Railway (Recomendado) ⭐
**Plano Gratuito**: $5 de créditos mensais inclusos

#### Passos para Deploy:
1. Acesse [railway.app](https://railway.app)
2. Faça login com GitHub
3. Clique em "New Project" → "Deploy from GitHub repo"
4. Selecione o repositório da Arena Sertaneja
5. O Railway detectará automaticamente que é um projeto Python
6. O deploy será feito automaticamente usando o `railway.json`

#### Configurações Automáticas:
- ✅ Comando de build: `pip install -r requirements.txt`
- ✅ Comando de start: `gunicorn --bind 0.0.0.0:$PORT src.main_simple:app`
- ✅ Variáveis de ambiente configuradas automaticamente

---

### 2. Render
**Plano Gratuito**: Limitado mas funcional

#### Passos para Deploy:
1. Acesse [render.com](https://render.com)
2. Conecte sua conta GitHub
3. Clique em "New" → "Web Service"
4. Selecione o repositório
5. Configure:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn --bind 0.0.0.0:$PORT src.main_simple:app`
   - **Environment**: Python 3

#### Limitações do Plano Gratuito:
- ⚠️ Aplicação "dorme" após 15 minutos de inatividade
- ⚠️ Tempo de inicialização lento após dormir
- ✅ SSL gratuito
- ✅ Domínio personalizado

---

### 3. Heroku (Alternativa)
**Plano Gratuito**: Descontinuado, mas ainda disponível para estudantes

#### Passos para Deploy:
1. Instale o Heroku CLI
2. Faça login: `heroku login`
3. Crie o app: `heroku create arena-sertaneja`
4. Configure buildpack: `heroku buildpacks:set heroku/python`
5. Deploy: `git push heroku main`

#### Arquivo de Configuração:
- ✅ `Procfile` já configurado
- ✅ `runtime.txt` especifica Python 3.11
- ✅ `app.json` para deploy com um clique

---

### 4. Vercel (Para Frontend + API)
**Plano Gratuito**: Excelente para projetos pequenos

#### Passos para Deploy:
1. Acesse [vercel.com](https://vercel.com)
2. Importe o projeto do GitHub
3. Vercel detectará automaticamente o `vercel.json`
4. Deploy automático

#### Características:
- ✅ Deploy extremamente rápido
- ✅ CDN global
- ⚠️ Limitações para aplicações Python complexas

---

### 5. PythonAnywhere
**Plano Gratuito**: Específico para Python

#### Passos para Deploy:
1. Crie conta em [pythonanywhere.com](https://pythonanywhere.com)
2. Abra um console Bash
3. Clone o repositório: `git clone <seu-repo>`
4. Configure o web app no painel
5. Aponte para `src/main_simple.py`

#### Características:
- ✅ Especializado em Python
- ✅ Banco de dados MySQL incluído
- ⚠️ Limitações de CPU no plano gratuito

---

## Preparação do Código

### Arquivos de Configuração Incluídos:
- `Procfile` - Para Heroku e similares
- `requirements.txt` - Dependências Python
- `runtime.txt` - Versão do Python
- `render.yaml` - Configuração do Render
- `railway.json` - Configuração do Railway
- `vercel.json` - Configuração do Vercel
- `app.json` - Configuração geral

### Variáveis de Ambiente Necessárias:
```bash
FLASK_ENV=production
SECRET_KEY=sua-chave-secreta-aqui
PORT=5000  # Configurado automaticamente pelas plataformas
```

---

## Deploy Recomendado: Railway

### Por que Railway?
1. **Mais Generoso**: $5 de créditos mensais
2. **Mais Simples**: Deploy automático
3. **Melhor Performance**: Não dorme como o Render
4. **Suporte Completo**: Python, banco de dados, domínio customizado

### Estimativa de Uso:
- **Aplicação pequena**: ~$2-3/mês
- **Tráfego baixo**: Dentro dos $5 gratuitos
- **Banco SQLite**: Incluído sem custo extra

---

## Pós-Deploy

### Verificações Importantes:
1. ✅ Aplicação carrega corretamente
2. ✅ API endpoints funcionam
3. ✅ Notícias são atualizadas
4. ✅ Programação por horário funciona
5. ✅ Interface responsiva

### Monitoramento:
- Logs da aplicação
- Tempo de resposta
- Uso de recursos
- Erros e exceções

### Domínio Personalizado:
Após o deploy, você pode configurar um domínio personalizado como:
- `arenasertaneja.com.br`
- `radiosertaneja.pederneiras.sp.gov.br`

---

## Suporte e Manutenção

### Atualizações:
1. Faça alterações no código
2. Commit e push para o repositório
3. Deploy automático será acionado

### Backup:
- Código: Versionado no Git
- Banco de dados: Backup automático (Railway/Render)
- Configurações: Documentadas neste arquivo

### Troubleshooting:
- Verifique logs da plataforma
- Teste localmente primeiro
- Consulte documentação da plataforma escolhida

---

*Arena Sertaneja - Rádio Online de Pederneiras, SP*

