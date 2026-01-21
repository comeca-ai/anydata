# AGENTS.md

Este arquivo contém instruções e contexto para agentes de IA trabalhando neste repositório. O escopo destas instruções abrange todo o diretório raiz.

## Contexto do Projeto: Lipstick Signals BR

O objetivo é investigar se o aumento na venda/consumo de batom no Brasil está associado a 3 hipóteses principais (Efeito Substituição, Retorno de Mobilidade, Tendências Digitais). O projeto deve ser tratado como uma investigação de evidências e não como prova causal definitiva.

## Diretrizes Principais

### 1. Hipóteses a Investigar
O agente deve implementar e validar as seguintes hipóteses:
*   **H1 (Efeito Substituição / 'Pequenos Luxos'):** Correlação com confiança do consumidor, desemprego, inflação, renda.
*   **H2 (Mobilidade/Social):** Correlação com dados de mobilidade, eventos, setor de serviços.
*   **H3 (Tendências Digitais):** Correlação com Google Trends, virais, datas promocionais.

### 2. Dados
*   **Prioridade:** Dados públicos.
*   **Target (Batom):** Se dados reais de venda (Scanner/Retail) não estiverem disponíveis, utilizar proxies como **Google Trends** (termos relacionados a batom) ou dados de importação (Comex Stat - NCM de preparações para lábios).
*   **Explicativas:** Buscar dados macroeconômicos (BCB, IBGE) e de mobilidade.
*   **Organização:**
    *   `/data/raw`: Dados brutos ingestados.
    *   `/data/clean`: Dados processados e padronizados.
    *   Sempre documentar fonte, data de coleta e licença em `/docs/data_dictionary.md`.

### 3. Pipeline de Código (`src/`)
*   Manter o código modular.
*   **`src/ingest.py`**: Coleta de dados. Deve lidar com falhas graciosamente (ex: se a API falhar, logar o erro; se necessário para desenvolvimento, gerar dados mockados explicitamente marcados como tal).
*   **`src/transform.py`**: Limpeza, feature engineering (lags, rolling means, sazonalidade).
*   **`src/analyze.py`**: EDA, correlação, modelagem simples, validação fora da amostra (out-of-sample).
*   **`src/dashboard_app.py`**: Aplicação Streamlit (ou similar) para visualização.

### 4. Guardrails (Segurança Estatística)
*   **Evitar Look-ahead bias:** Garantir que os dados usados para previsão em um tempo T estariam disponíveis em T.
*   **Correlações Espúrias:** Aplicar correções ou ser cético com múltiplos testes.
*   **Robustez:** Testar estabilidade dos sinais em diferentes janelas de tempo.

### 5. Definition of Done (DoD)
Antes de considerar uma tarefa concluída, verificar:
*   [ ] O código roda de ponta a ponta (Ingestão -> Dashboard)?
*   [ ] As 3 hipóteses foram abordadas?
*   [ ] Os dados estão documentados?
*   [ ] O dashboard exibe as evidências e limitações claramente?

## Comandos Úteis
*   Para rodar o dashboard: `streamlit run src/dashboard_app.py` (assumindo Streamlit).
*   Para rodar o pipeline: Scripts devem ser executáveis via linha de comando (ex: `python src/ingest.py`).

## Estrutura de Pastas Esperada
Respeitar a estrutura definida no README:
.
├── config/
├── data/ (raw/clean)
├── src/
├── docs/
└── reports/
