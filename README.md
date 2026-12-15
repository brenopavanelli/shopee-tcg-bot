# Shopee TCG Bot 🤖

Um bot de automação para busca e monetização de ofertas de Pokémon TCG, One Piece TCG, Magic The Gathering e outros jogos de cartas colecionáveis na Shopee Affiliate.

---

## 🎯 Por que este projeto existe? (A Necessidade)

A proposta principal deste projeto é **estritamente financeira e de negócios**: gerar receita passiva através do **marketing de afiliados**. 

Como criador de conteúdo voltado ao cenário de card games, construí autoridade e público potencial engajado com o nicho de TCGs. Fazer a curadoria e a divulgação manual de produtos lucrativos demora tempo e esforço operacional. 

### O objetivo de negócio:
- **Monetização de audiência:** Automatizar a captura e o envio de links de afiliado com alta conversão diretamente para a comunidade.
- **Eficiência total:** O bot trabalha 24 horas por dia garimpando as melhores oportunidades de comissão sem intervenção manual.
- **Qualidade como pilar de conversão:** A curadoria automatizada com filtros rígidos de avaliação e vendas não é apenas um detalhe técnico, mas uma **consequência lógica do negócio** — afinal, garantir produtos confiáveis protege a credibilidade perante o público e maximiza as taxas de conversão de vendas.

---

## 📺 Canal Zayo TCG

Conheça o canal de conteúdo:

👉 **[YouTube: @zayo_tcg](https://youtube.com/@zayo_tcg?si=9zp33MqMicx0YfNC)**

---

## 📋 Visão Geral

O bot coleta ofertas de cards de jogos de cartas populares, aplica filtros de qualidade (rating, vendas, preço) e publica mensagens personalizadas no Telegram com ganchos naturais e formatados.

**Principais recursos:**
- 🔎 Busca múltiplas keywords de TCGs via API GraphQL da Shopee
- ⚙️ Configuração via variáveis de ambiente (`.env`)
- 🧹 Deduplicação de títulos e prevencimento de repetições
- 📦 Sistema de filas com expiração automática
- 🧪 100% de testes cobertos (24 testes)
- 💬 Mensagens dinâmicas com 50 ganchos e 25 CTAs

---

## 🚀 Tecnologias

| Camada | Tecnologia |
|--------|------------|
| **Linguagem** | Python 3.11+ |
| **HTTP Client** | `requests` |
| **Autenticação Shopee** | HMAC-SHA256 (AppId + Secret + Timestamp) |
| **Autenticação Telegram** | Bot API via token |
| **Persistência** | JSON local (histórico, fila, estado de keywords) |
| **Testes** | `pytest` |
| **Tipagem** | Type hints com `dataclass` |

---

## 🔧 Arquitetura

```
src/tcgbot/
├── collector.py      # Coleta ofertas da Shopee
├── publisher.py       # Publica messages no Telegram
├── filters.py         # Valida ofertas (rating, vendas, preço)
├── keywords.py        # Gerencia rotação de palavras-chave
├── dedup.py           # Deduplica títulos
├── shopee_client.py   # Cliente API GraphQL Shopee
├── telegram_client.py # Wrapper Telegram
├── message.py         # Montagem de mensagens (50 hooks, 25 CTAs)
├── config.py          # Configurações via .env
└── storage.py         # Persistência JSON
```

---

## 📦 Instalação

### Pré-requisitos

```bash
python3 >= 3.11
pip
curl
```

### Passo a passo

```bash
# 1. Clonar repositório
git clone https://github.com/brenopavanelli/shopee-tcg-bot.git
cd shopee-tcg-bot

# 2. Criar venv e instalar dependências
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Configurar variáveis de ambiente
cp .env.example .env
# Editar .env com suas credenciais:
# - SHOPEE_APP_ID
# - SHOPEE_APP_SECRET  
# - TELEGRAM_BOT_TOKEN
# - TELEGRAM_CHAT_ID (opcional, fallback usa config)
```

---

## ⚙️ Configuração

### Variáveis obrigatórias (`.env`)

| Variable | Descrição |
|----------|-----------|
| `SHOPEE_APP_ID` | App ID da Shopee Affiliate |
| `SHOPEE_APP_SECRET` | App Secret da Shopee Affiliate |
| `TELEGRAM_BOT_TOKEN` | Token do bot Telegram |
| `TELEGRAM_CHAT_ID` | Chat para receber as mensagens |

### Opcionais

| Variable | Default | Descrição |
|----------|---------|-----------|
| `KEYWORDS` | Pokémon TCG, One Piece TCG, etc. | Lista de palavras-chave (separadas por vírgula) |
| `QUEUE_MAX_AGE_HOURS` | 6 | TTL da fila de ofertas |
| `MIN_RATING_IDEAL` | 4.8 | Rating mínimo (ideal) |
| `MIN_RATING_FALLBACK` | 4.7 | Rating mínimo (fallback) |
| `MIN_SALES_IDEAL` | 20 | Vendas mínimas (ideal) |
| `MIN_SALES_FALLBACK` | 10 | Vendas mínimas (fallback) |
| `TITLE_DEDUP_DAYS` | 3 | Dias para deduplicação de títulos |

---

## 🏃 Executando

### Modo produção (real)

```bash
python -m tcgbot.collector  # Ou via cron job
```

### Modo dry-run (teste)

```bash
# Para testar sem consumir credenciais
python -m tcgbot.collector
```

### Testes

```bash
source .venv/bin/activate
pytest -v
# 24 passed em 0.17s
```

---

## 🧪 Testes

```bash
pytest/
├── test_collector_publisher.py
├── test_dedup_storage.py
├── test_filters.py
├── test_keywords.py
├── test_message.py
├── test_models.py
├── test_queue_store.py
└── test_shopee_signature.py
```

---

## 📄 Licença

MIT License – veja [LICENSE](LICENSE) para detalhes.

---

## ✉️ Contato

**Desenvolvedor:** Breno Pavanelli dos Santos  
**Email:** brenopavanelli3@gmail.com  
**GitHub:** [@brenopavanelli](https://github.com/brenopavanelli)