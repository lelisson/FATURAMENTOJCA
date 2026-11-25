# Painel unificado · JCA (Matriz · Filial · Olaria)

App único: [https://faturamentojca.streamlit.app/](https://faturamentojca.streamlit.app/) — botões **MATRIZ | FILIAL | OLARIA**. Em Matriz e Filial há ainda **Faturamento | Financeiro**. A Olaria mostra o painel de custos do galpão (`olaria/`).

Painel igual ao relatório estático do trimestre, mas alimentado pela API Omie (NF de saída).  
As **chaves da API ficam somente no `.env` desta pasta**, no PC onde o painel roda — **não vão para git, nuvem nem frontend**.

## Estrutura

```
painel-omie/
  .env                 ← você cria (copie de .env.example)
  Iniciar Painel.bat   ← atalho no Windows
  backend/app/         ← FastAPI + cliente Omie
  frontend/index.html  ← painel (Chart.js)
  scripts/             ← teste de conexão e inspeção de NF
```

## 1. Rodar com dados de exemplo (sem chaves)

```powershell
cd "...\painel-omie\painel-omie"
python -m venv .venv
.\.venv\Scripts\activate
pip install -r backend\requirements.txt
copy .env.example .env
uvicorn app.main:app --app-dir backend --reload
```

Abra http://localhost:8000

## 2. Conectar vendas reais da JCA Filial (Omie)

1. No Omie da filial: crie/obtenha **App Key** e **App Secret** (somente leitura basta para consultas).
2. Crie as variáveis de ambiente **do usuário** do Windows (não no `.env`): `OMIE_FILIAL_APP_KEY`, `OMIE_FILIAL_APP_SECRET` e `PAINEL_DATA_KEY`.
3. Edite o `.env`:
   - `DATA_SOURCE=omie`
   - Ajuste `DEFAULT_INICIO` / `DEFAULT_FIM` se quiser outro período.
4. Teste: `python scripts/test_conexao.py`
5. (Opcional) Ver JSON bruto de NF: `python scripts/inspect_omie.py 2026-10-01 2026-10-07`
6. Inicie: duplo clique em **Iniciar Painel.bat** ou o comando uvicorn acima.

O navegador **atualiza sozinho** a cada `PANEL_REFRESH_SEC` segundos (padrão 300). O servidor também cacheia a API por `CACHE_TTL` segundos.

Período na URL: `http://localhost:8000/?inicio=2026-07-01&fim=2026-09-30`

## Oportunidades (só com DATA_SOURCE=omie)

Compara o período na tela com o **trimestre anterior inteiro** e com o **estoque de hoje**:

- **Clientes que pararam de comprar**: compraram no trimestre anterior e ainda não compraram no período atual.
- **Produtos que pararam de vender ou caíram**: zeraram ou estão abaixo de metade do ritmo diário anterior.
- **Produtos com estoque e sem venda**: saldo hoje (`ListarPosEstoque`) sem venda no período, com custo parado.

No começo de um trimestre as listas de "parados" são naturalmente longas; elas diminuem conforme as vendas entram.

## Relatório para a diretoria (HTML estático)

Botão **Gerar relatório** no painel: escolha o modelo, o mês (ou um período personalizado) e clique em **Visualizar** ou **Baixar HTML**.
Também por URL: `http://localhost:8000/api/relatorio?inicio=2026-09-01&fim=2026-09-30` (acrescente `&download=true` para baixar e `&modelo=executivo` para o documento A4).

- **Layout do painel** (padrão): o próprio `frontend/index.html` com os dados do período e o Chart.js (`frontend/vendor/`) embutidos. Filtros, abas e tema funcionam offline; botão Imprimir / PDF.
- **Documento executivo**: página A4 com destaques em texto e gráficos SVG.
- Arquivo único, sem dependências externas: abre offline e imprime em PDF.
- Compara com o mês anterior (mesmo intervalo de dias se o mês estiver em andamento) ou com o período de mesma duração imediatamente anterior.
- Uma cópia fica em `relatorios/` (fora do git). Nenhuma chave vai para o arquivo.

## Streamlit (deploy)

`streamlit_app.py` é o app unificado. Repositório: [FATURAMENTOJCA](https://github.com/lelisson/FATURAMENTOJCA) (**privado**; sucessor do `FATURAMENTOLOJAJCA` bloqueado por ToS). Limites de automação: `limites_github.py` (publicar ≥ 6 h; manter-ativo ≤ 1×/dia; sem auto-chain de workflows).

Secrets Streamlit: `PAINEL_DATA_URL`/`PAINEL_DATA_KEY` (Filial), `PAINEL_MATRIZ_DATA_URL`/`PAINEL_MATRIZ_DATA_KEY` (Matriz), `APP_PASSWORD_HASH` e **`GITHUB_DATA_TOKEN`** (PAT fine-grained, Contents: Read, para baixar `.enc` do repo privado). A Matriz continua com robô próprio em [FATURAMENTOMATRIZJCA](https://github.com/lelisson/FATURAMENTOMATRIZJCA); Olaria standalone: [galpaoolaria.streamlit.app](https://galpaoolaria.streamlit.app/).

Os botões **Faturamento** e **Financeiro** (Matriz/Filial) trocam de painel. O Financeiro é gerado pelo robô e publicado como `financeiro.enc` ao lado do `painel.enc`.

- Local: `streamlit run streamlit_app.py` (usa o `.env`).
- Streamlit Community Cloud: conectar o app ao repo **FATURAMENTOJCA**; arquivo principal `streamlit_app.py`; Secrets no formato de `.streamlit/secrets.toml.example`.
- **Publicação:** Actions `publicar.yml` ~4×/dia (cron UTC em `limites_github.py`). Sem corrente `gh workflow run` + sleep. Publicação imediata: **Actions > Publicar dados do painel > Run workflow**.
- **Manter ativo:** no máximo 1×/dia (`manter-ativo.yml`). Preferível UptimeRobot apontando para o app. Secret `STREAMLIT_APP_URL`.
- Chaves Actions: `OMIE_APP_KEY`, `OMIE_APP_SECRET`, `PAINEL_DATA_KEY`, `STREAMLIT_APP_URL` — nunca no Git. Cadastro: `python scripts/enviar_secrets_github.py`.
- Sem credenciais, o app abre com `backend/data/vendas_demo.json`. Teste: `python scripts/testar_streamlit.py`.

## Segurança

- `.env` está no `.gitignore` — nunca faça commit das chaves.
- O frontend só chama `/api/vendas` no mesmo servidor; **app_key/app_secret não saem do backend**.
- Para expor na rede, coloque autenticação na frente (dados financeiros).

## Conferência

Compare o **faturamento total** do painel com o relatório de faturamento do Omie no mesmo período.  
Se canal (PDV / consumo final / empresas) divergir da planilha Omie, rode `inspect_omie.py` e ajuste `mapear_nf` em `backend/app/omie.py` (campos `pedido.consumidor_final`, operação 13 = PDV, modelo 65 = NFC-e).

## Limitações

- Textos de “Sugestões” e “Resumo executivo” são do 3º tri de exemplo; com `DATA_SOURCE=omie` essas seções ficam ocultas e entra a seção “Oportunidades”.
- A Omie bloqueia por alguns minutos um método chamado em excesso. O painel respeita o bloqueio e guarda em `backend/data/cache_pedidos.json` o indicador de consumo final de cada pedido, para não consultar o mesmo pedido de novo.
- A API Omie não traz quantidade física por item neste fluxo; rankings usam faturamento e nº de linhas em NF.
