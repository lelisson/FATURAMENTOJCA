"""Limites para não ferir as regras / ToS do GitHub (Actions e automação).

Qualquer mudança em workflows (.github/workflows/*) DEVE respeitar estes tetos.
Valores em horas/dia — não reduzir os intervalos sem revisar a regra Cursor github-tos.
"""
from __future__ import annotations

# Publicação Omie → branch dados (GitHub Actions)
PUBLICAR_INTERVALO_MINIMO_HORAS = 6
# Cron UTC equivalente a ~4×/dia (manhã/tarde/noite BR aprox.)
PUBLICAR_CRON_UTC = "17 1,7,13,19 * * *"

# Keep-alive do Streamlit via Actions+Playwright (alto risco de abuso)
MANTER_ATIVO_MAX_POR_DIA = 1
MANTER_ATIVO_CRON_UTC = "30 14 * * *"  # ~11:30 BR

# Proibido: encadear workflow com `gh workflow run` + sleep para simular cron curto
PROIBIDO_AUTOCHAIN_WORKFLOW = True

# Repositório do painel unificado (código + dados cifrados)
REPO_GITHUB = "lelisson/FATURAMENTOJCA"
REPO_VISIBILIDADE = "private"

# URL raw / API dos snapshots (Filial). Com repo privado, Streamlit precisa de GITHUB_DATA_TOKEN.
URL_DADOS_PAINEL = (
    "https://raw.githubusercontent.com/lelisson/FATURAMENTOJCA/dados/painel.enc"
)
URL_DADOS_API = (
    "https://api.github.com/repos/lelisson/FATURAMENTOJCA/contents/painel.enc?ref=dados"
)

# Secrets que NUNCA entram no Git
SECRETS_PROIBIDOS_NO_GIT = (
    ".env",
    ".streamlit/secrets.toml",
    "*APP_SECRET*",
    "*_DATA_KEY*",
    "GITHUB_DATA_TOKEN",
    "APP_PASSWORD",
)
