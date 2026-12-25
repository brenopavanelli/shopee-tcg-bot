# Shopee TCG Bot 🤖

Bot que monitora ofertas de **TCG** (*trading card games*) na Shopee e publica as
melhores oportunidades no Telegram. Focado em Pokémon TCG por padrão, mas com
catálogos de keywords curados para outros jogos (ver [Niches](#niches)).

O bot roda em containers **Docker** efêmeros (`--rm`) em duas etapas:

1. **Coletor (`tcgbot-collect`)** — busca ofertas na Shopee por keyword, filtra
   pelas notas/vendas mínimas configuradas, remove duplicatas e enfileira as que
   passaram.
2. **Publicador (`tcgbot-publish`)** — tira o item mais antigo da fila e o envia
   ao Telegram (com foto + legenda). Se a fila estiver vazia, coleta na hora.

## Como funciona

```text
Shopee GraphQL → coletor → /app/data/fila.json → publicador → Telegram
```

- **Persistência fora do container e do Git**: `fila.json`, `postados.json` e
  `keywords_state.json` ficam em um volume montado no host (`/app/data`), sem
  versionar dados em runtime no repositório.
- **Dedup por título**: títulos são normalizados (minúsculo, sem acento/emoji),
  e ofertas duplicadas já publicadas nos últimos `TITLE_DEDUP_DAYS` dias são
  ignoradas.
- **Fila com validade**: itens expiram após `QUEUE_MAX_AGE_HOURS` (padrão 6h) —
  uma oferta velha nunca é publicada como se fosse nova.
- **Rotação de keywords**: as keywords são embaralhadas e percorridas de forma
  que todas aparecem antes de qualquer uma repetir (`next_keyword`).
- **Dry-run**: tanto a Shopee quanto o Telegram têm modo simulado por padrão,
  ideal para testes locais e validação antes de ativar em produção.

## Execução com Docker (VPS Linux)

A imagem usa `python:3.12-slim` (multi-arch: funciona em **AMD64** e **ARM64**,
como instâncias Oracle Cloud Ampere) e executa como usuário não-root (`tcgbot`,
UID `1000`).

### 1. Estrutura recomendada no servidor

```text
/opt/shopee-tcg-bot/
├── .env              # credenciais e configurações (chmod 600)
├── data/             # volume persistente (fila.json, postados.json, keywords_state.json)
├── logs/             # saída do cron (tcgbot.log)
└── repo/             # clone deste repositório
```

```bash
sudo mkdir -p /opt/shopee-tcg-bot/{data,logs}
sudo chown -R $USER:$USER /opt/shopee-tcg-bot
git clone https://github.com/brenopavanelli/shopee-tcg-bot.git /opt/shopee-tcg-bot/repo

cp /opt/shopee-tcg-bot/repo/.env.example /opt/shopee-tcg-bot/.env
chmod 600 /opt/shopee-tcg-bot/.env
```

Preencha `/opt/shopee-tcg-bot/.env` com as credenciais da Shopee e do Telegram.
Para operar em produção, defina `SHOPEE_DRY_RUN=false` e
`TELEGRAM_DRY_RUN=false`.

### 2. Build da imagem

```bash
cd /opt/shopee-tcg-bot/repo
docker build -t shopee-tcg-bot:latest .
```

### 3. Execução manual

```bash
# Coletar ofertas e preencher a fila
docker run --rm --env-file /opt/shopee-tcg-bot/.env \
  -v /opt/shopee-tcg-bot/data:/app/data \
  -e TZ=America/Sao_Paulo \
  shopee-tcg-bot:latest tcgbot-collect

# Publicar a próxima oferta da fila no Telegram
docker run --rm --env-file /opt/shopee-tcg-bot/.env \
  -v /opt/shopee-tcg-bot/data:/app/data \
  -e TZ=America/Sao_Paulo \
  shopee-tcg-bot:latest tcgbot-publish
```

### 4. Agendamento com `cron` nativo + `flock`

No `crontab -e` da VPS, use `flock` para garantir que o coletor e o publicador
nunca leiam/escrevam `data/` ao mesmo tempo:

```cron
SHELL=/bin/bash
PATH=/usr/local/bin:/usr/bin:/bin

# Coletor a cada 2 horas
0 */2 * * * /usr/bin/flock /tmp/tcgbot.lock docker run --rm --env-file /opt/shopee-tcg-bot/.env -v /opt/shopee-tcg-bot/data:/app/data -e TZ=America/Sao_Paulo shopee-tcg-bot:latest tcgbot-collect >> /opt/shopee-tcg-bot/logs/tcgbot.log 2>&1

# Publicador a cada 30 minutos
*/30 * * * * /usr/bin/flock /tmp/tcgbot.lock docker run --rm --env-file /opt/shopee-tcg-bot/.env -v /opt/shopee-tcg-bot/data:/app/data -e TZ=America/Sao_Paulo shopee-tcg-bot:latest tcgbot-publish >> /opt/shopee-tcg-bot/logs/tcgbot.log 2>&1
```

Acompanhe a execução pelos logs:

```bash
tail -f /opt/shopee-tcg-bot/logs/tcgbot.log
```

### 5. CI/CD (GitHub Actions) e Deploy

O workflow [`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml) automatiza
validação e deploy em duas etapas:

1. **CI (`Lint e Testes`)** — roda em todo `pull_request` e `push` para `main`,
   executando `ruff check src tests` e `pytest -v`.
2. **CD (`Deploy na VPS Oracle`)** — roda somente quando o CI passa em `push` na
   `main` (ou disparo manual via `workflow_dispatch`), conectando na VPS via SSH
   para executar `git pull --ff-only`, `docker build` e `docker image prune -f`
   (com `concurrency` para evitar deploys simultâneos).

#### Secrets necessários no GitHub

Configure em **Settings → Secrets and variables → Actions** (*Repository secrets*):

| Secret | Descrição |
|---|---|
| `VPS_HOST` | IP público (ou domínio) da VPS |
| `VPS_USER` | Usuário SSH com permissão no grupo `docker` (ex.: `ubuntu` ou `opc`) |
| `VPS_SSH_KEY` | Chave privada SSH dedicada ao deploy (cuja `.pub` está em `~/.ssh/authorized_keys` na VPS) |

#### Deploy manual (alternativa)

Caso precise atualizar a imagem manualmente na VPS (sem perder `data/` nem mexer
no `cron`):

```bash
cd /opt/shopee-tcg-bot/repo
git pull --ff-only origin main
docker build -t shopee-tcg-bot:latest .
docker image prune -f
```

## Configuração

| Variável | Padrão | Descrição |
|---|---|---|
| `SHOPEE_APP_ID` / `SHOPEE_APP_SECRET` | — | Credenciais da Open API de Afiliados da Shopee |
| `TELEGRAM_BOT_TOKEN` / `TELEGRAM_CHAT_ID` | — | Bot e chat/canal do Telegram |
| `SHOPEE_DRY_RUN` | `true` | `false` consulta a Shopee de verdade |
| `TELEGRAM_DRY_RUN` | `true` | `false` envia ao Telegram de verdade |
| `SHOPEE_NICHE` | `pokemon` | Nome do nicho (ver [Niches](#niches)) |
| `KEYWORDS` | — | Lista de keywords separadas por vírgula (sobrescreve `SHOPEE_NICHE`) |
| `MIN_RATING_IDEAL` / `MIN_RATING_FALLBACK` | `4.8` / `4.7` | Nota mínima para os tiers |
| `MIN_SALES_IDEAL` / `MIN_SALES_FALLBACK` | `20` / `10` | Vendas mínimas para os tiers |
| `QUEUE_MAX_AGE_HOURS` | `6` | Validade dos itens na fila |
| `TITLE_DEDUP_DAYS` | `3` | Janela de dedup por título |
| `MAX_SEARCH_ATTEMPTS` | `3` | Keywords coletadas por rodada |
| `DATA_DIR` | `data/` (`/app/data` no Docker) | Diretório de persistência do estado em runtime |
| `DRY_RUN_FILE` | `data/dry_run_offers.json` (`/app/dry_run_offers.json` no Docker) | Fixture usada quando `SHOPEE_DRY_RUN=true` |

## Niches

O catálogo de keywords é separado por jogo em `src/tcgbot/niches/`. Selecione um
nicho com `SHOPEE_NICHE`:

| Niche | `SHOPEE_NICHE` |
|---|---|
| Pokemon TCG (padrão) | `pokemon` |
| Yu-Gi-Oh! | `yugioh` |
| One Piece TCG | `one-piece` |

Uma variável `KEYWORDS` explícita sempre sobrescreve o nicho. Para adicionar um
novo jogo, basta registrar um `Niche` novo em `src/tcgbot/niches/__init__.py`.

## Filtros

Uma oferta entra na fila se atende ao **tier ideal**:

- tem avaliação (`ratingStar`) `>= MIN_RATING_IDEAL`
- `sales >= MIN_SALES_IDEAL`
- é de loja oficial/preferencial (`shopType` em `1|2|4`)

Ou ao **tier fallback** (sem exigência de loja oficial):

- `ratingStar >= MIN_RATING_FALLBACK` e `sales >= MIN_SALES_FALLBACK`

Ofertas sem avaliação são sempre rejeitadas. A razão da rejeição fica em
`FilterResult.reason`.

## Desenvolvimento local e Testes

Para desenvolver e rodar testes fora do Docker (requer **Python 3.10+**):

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env
```

Comandos úteis no ambiente local:

```bash
# Testes offline (sem chamar Shopee nem Telegram) e lint
pytest -v
ruff check .

# Execução local (em dry-run por padrão)
tcgbot-collect              # ou: python -m tcgbot.collector
tcgbot-publish              # ou: python -m tcgbot.publisher

# Verificação manual da API real da Shopee com uma keyword arbitrária
python scripts/validate_shopee.py "Pokemon TCG"
```

## Estrutura

```text
.
├── .github/workflows/
│   └── ci-cd.yml                # CI (ruff + pytest) e CD (deploy SSH na VPS)
├── Dockerfile                   # imagem Python 3.12-slim (AMD64/ARM64, non-root)
├── .dockerignore                # exclui .env, testes e estado em runtime da imagem
├── data/
│   └── dry_run_offers.json      # fixture usada no modo dry-run
├── scripts/
│   └── validate_shopee.py       # consulta manual à API da Shopee
├── tests/                       # suíte de testes offline (pytest)
└── src/tcgbot/
    ├── collector.py             # busca, filtra e enfileira ofertas
    ├── publisher.py             # publica a próxima oferta da fila no Telegram
    ├── config.py                # configuração e resolução de DATA_DIR via env
    ├── models.py                # dataclass Offer
    ├── filters.py               # tiers ideal/fallback
    ├── dedup.py                 # normalização de título + checagem de duplicata
    ├── keywords.py              # rotação de keywords com estado persistido
    ├── queue_store.py           # fila de ofertas com validade
    ├── storage.py               # histórico de publicações com janela de dias
    ├── message.py               # montagem da mensagem do Telegram
    ├── telegram_client.py       # envio ao Telegram
    ├── shopee_client.py         # consulta à Shopee (GraphQL) + assinatura
    └── niches/                  # catálogo de keywords por jogo
```
