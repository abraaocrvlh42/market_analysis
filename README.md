# Market Analysis

Projeto educacional em Python para analisar risco e retorno de ativos financeiros. Por padrão, o programa gera dados simulados e reproduzíveis para três ativos.

> Os resultados são apenas para fins educacionais e não constituem recomendação de investimento.

## Exemplo do gráfico

O programa normaliza os preços para que cada ativo comece em 100, facilitando a comparação da evolução ao longo do tempo. A imagem abaixo foi gerada pelo script usando os dados simulados padrão:

![Gráfico de evolução dos preços, base 100](assets/evolution.png)

## Funcionalidades

- Calcula retorno anualizado, volatilidade anualizada, índice de Sharpe, drawdown máximo e VaR histórico diário de 95%.
- Compara uma estratégia de compra e manutenção com uma estratégia de cruzamento de médias móveis.
- Exibe a correlação dos retornos entre os ativos.
- Gera e salva um gráfico de preços normalizados em `evolution.png`.
- Permite carregar preços de um arquivo CSV próprio.
- Valida os dados de entrada e inclui testes automatizados.

O backtest usa o sinal do dia anterior para calcular o retorno do dia atual, reduzindo o risco de look-ahead bias. Quando está fora do mercado, o caixa rende a taxa livre de risco. As duas estratégias são comparadas no mesmo período, após os primeiros 60 registros. Não inclui custos de transação, slippage ou impostos.

## Requisitos

- Git.
- Python 3.10 ou posterior.
- Uma conexão com a internet para clonar o repositório e instalar as dependências.

## Clonar e executar

### 1. Clonar o repositório

Abra um terminal e execute:

```shell
git clone https://github.com/abraaocrvlh42/market_analysis.git
cd market_analysis
```

### 2. Criar e ativar um ambiente virtual (recomendado)

**Windows PowerShell:**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Se o PowerShell bloquear a ativação do ambiente, você pode continuar sem ativá-lo usando o caminho completo para o Python do ambiente nos comandos das próximas etapas.

**macOS ou Linux:**

```shell
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar as dependências

Com o ambiente virtual ativado:

```shell
python -m pip install -r requirements.txt
```

No Windows, se não ativou o ambiente, use:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 4. Executar

Com o ambiente virtual ativado:

```shell
python market_analysis.py
```

No Windows, sem ativar o ambiente virtual:

```powershell
.\.venv\Scripts\python.exe market_analysis.py
```

O programa imprime os resultados no terminal, salva `evolution.png` na pasta atual e abre uma janela com o gráfico. Feche a janela do gráfico para encerrar o programa.

## Executar os testes

Com o ambiente virtual ativado:

```shell
python -m unittest -v
```

No Windows, sem ativar o ambiente virtual:

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

## Usar dados próprios

O programa espera um CSV com uma coluna de datas seguida de uma coluna por ativo. Por exemplo:

```csv
date,ASSET_A,ASSET_B
2026-01-02,100.00,50.00
2026-01-05,101.20,49.80
```

Para usar o arquivo, coloque-o na pasta do projeto e altere em `market_analysis.py`:

```python
CSV_FILE = "prices.csv"
```

As datas devem estar no formato `AAAA-MM-DD`. O CSV precisa ter pelo menos duas linhas de preços. Para executar o backtest com os parâmetros padrão, são necessários mais de 60 registros. As datas devem ser únicas, os preços devem ser numéricos, finitos e maiores que zero, e os dados não podem conter valores ausentes.

## Configuração

Os parâmetros podem ser ajustados no início de `market_analysis.py`:

| Parâmetro | Padrão | Descrição |
|---|---:|---|
| `RISK_FREE_RATE` | `0.12` | Taxa livre de risco anual usada no Sharpe (12%). |
| `TRADING_DAYS` | `252` | Número de dias de negociação por ano. |
| `SHORT_WINDOW` | `20` | Período da média móvel curta. |
| `LONG_WINDOW` | `60` | Período da média móvel longa. |
| `CSV_FILE` | `None` | Caminho para o CSV; `None` usa dados simulados. |

Os dados simulados usam uma seed fixa, portanto são iguais a cada execução.

## Uso de IA

Este projeto foi desenvolvido com o apoio de inteligência artificial.
