# Acessibilidade Urbana no Brasil

Projeto desenvolvido por Diego Favretto na disciplina de Projeto de Bloco — Inteligência Artificial Aplicada, do curso de Ciência de Dados.

## 1. Apresentação

A aplicação reúne dados públicos e informações coletadas na web para facilitar a consulta, a visualização e a interpretação de indicadores relacionados à acessibilidade urbana no Brasil.

O projeto integra análise de dados, Web Scraping, desenvolvimento de interfaces, APIs e Inteligência Artificial Generativa. A proposta está relacionada ao ODS 11 — Cidades e Comunidades Sustentáveis — e à dimensão Social do ESG.

## 2. Problema e objetivo

Embora existam informações públicas sobre as condições do ambiente urbano brasileiro, a consulta e comparação desses dados nem sempre são simples. O projeto reúne essas informações em uma aplicação interativa, permitindo identificar diferenças entre estados e regiões e consultar informações complementares sobre as condições das calçadas.

A Inteligência Artificial é utilizada como ferramenta complementar de interpretação dos indicadores e sumarização dos textos coletados.

## 3. Funcionalidades

- Consulta aos indicadores das 27 Unidades da Federação;
- rankings estaduais e comparação entre estados e regiões;
- gráficos, tabelas e indicadores interativos;
- análise das avaliações de calçadas coletadas do Mobilize Brasil;
- frequência de termos e categorias;
- upload e download de dados;
- consulta de informações por meio de API e registro de observações;
- geração de resumos dos indicadores do IBGE com IA local;
- sumarização automatizada de textos e consulta às evidências utilizadas.

## 4. Fontes de dados

### IBGE

Censo Demográfico 2022 — Características Urbanísticas do Entorno dos Domicílios, [Tabela SIDRA 9584](https://sidra.ibge.gov.br/tabela/9584).

Os indicadores incluem calçadas, rampas, obstáculos, arborização, iluminação pública, pontos de transporte coletivo e vias para bicicletas. Os percentuais representam características observadas no entorno dos domicílios considerados na pesquisa, não percentuais de todas as ruas de cada estado.

### Mobilize Brasil

- [Calçadas do Brasil: notas em 228 locais](https://www.mobilize.org.br/estatisticas/31/calcadas-do-brasil-ficam-com-media-34.html)
- [Panorama das calçadas](https://www.mobilize.org.br/campanhas/calcadas-do-brasil/levantamento)

A primeira fonte contém avaliações numéricas e a segunda contém textos organizados em categorias. As informações foram coletadas com Requests e BeautifulSoup. As fontes possuem metodologias diferentes e não são diretamente equivalentes.

## 5. Metodologia

O projeto foi organizado de acordo com o Team Data Science Process (TDSP).

| Fase | Atividades |
|---|---|
| Business Understanding | Definição do problema, objetivos e contexto |
| Data Acquisition and Understanding | Coleta, tratamento e análise dos dados |
| Modeling | Análise exploratória, integração do LLM e Engenharia de Prompt |
| Deployment | Integração do Streamlit, FastAPI e modelo local |
| Customer Acceptance | Testes, avaliação dos resultados e identificação das limitações |

## 6. Tecnologias utilizadas

Python, Pandas, Streamlit, Requests, BeautifulSoup, FastAPI, Uvicorn, Pydantic, PyTorch, Hugging Face Transformers, Hugging Face Hub, Git e GitHub.

## 7. Arquitetura

```text
                 USUÁRIO
                    |
                STREAMLIT
                    |
                 FASTAPI
              /     |     \
           IBGE  MOBILIZE  QWEN 0.5B
             \      |      /
               RESULTADOS
                    |
                STREAMLIT
```

O Streamlit é responsável pela interface, filtros e apresentação das informações. A FastAPI disponibiliza rotas de consulta e geração de textos. O módulo `llm_local.py` carrega e executa o modelo. O dashboard também realiza análises diretamente sobre os arquivos de dados.

## 8. Estrutura do projeto

```text
acessibilidade_urbana_brasil/
├── app.py
├── api.py
├── comum.py
├── llm_local.py
├── README.md
├── requirements.txt
├── .gitignore
├── pages/
│   ├── inicio.py
│   ├── panorama.py
│   ├── comparacoes.py
│   ├── mobilize.py
│   ├── dados.py
│   └── api_llm.py
├── 01_business_understanding/
│   └── project_charter.md
├── 02_data_acquisition_understanding/
│   ├── data_summary_report.md
│   ├── scraping_mobilize.py
│   ├── scraping_mobilize_panorama.py
│   └── ufs_streamlit_resumo.csv
├── 03_modeling/
│   ├── baixar_modelo.py
│   ├── testar_modelo_local.py
│   ├── escolha_modelo.md
│   ├── integracao_llm.md
│   ├── prompt_engineering.md
│   └── modeling_report.md
├── 04_deployment/
│   └── deployment_report.md
├── 05_customer_acceptance/
│   ├── acceptance_report.md
│   └── evidencias/
├── data/
└── models/
    └── qwen2.5-0.5b-instruct/
```

O experimento comparativo também utilizou localmente o script `03_modeling/comparar_modelos.py`, que produziu arquivos na pasta `03_modeling/resultados_comparacao/`. Esses arquivos devem ser preservados no versionamento se disponíveis na cópia local.

A pasta `models/` é criada após o download do modelo e não é enviada ao GitHub.

## 9. Instalação

```powershell
git clone https://github.com/diegofavretto-ops/acessibilidade_urbana_brasil.git
cd acessibilidade_urbana_brasil
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 10. Coleta de dados por Web Scraping

O projeto contém os arquivos coletados durante o desenvolvimento. Para atualizar os dados do Mobilize, executar:

```powershell
python 02_data_acquisition_understanding\scraping_mobilize.py
python 02_data_acquisition_understanding\scraping_mobilize_panorama.py
```

Os scripts utilizam Requests e BeautifulSoup. Selenium foi considerado, mas não foi necessário nas páginas utilizadas, pois os dados podem ser obtidos diretamente do HTML quando disponíveis. Em caso de indisponibilidade, os scripts procuram preservar o último conjunto válido de dados.

## 11. Modelo de linguagem

O modelo utilizado na aplicação é `Qwen/Qwen2.5-0.5B-Instruct`, com aproximadamente 490 milhões de parâmetros, execução local em CPU, suporte a instruções em português, licença Apache 2.0 e integração com Hugging Face Transformers.

Referência: https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct

Não foi realizado treinamento ou fine-tuning.

### Comparação experimental e decisão

Em 06/12/2026, foram realizados testes locais com o Qwen 0.5B e o Qwen 1.5B, utilizando quatro categorias de textos do Mobilize. Os tempos médios de geração observados com o prompt curto foram de 7,58 e 77,04 segundos, respectivamente.

O modelo maior apresentou melhora parcial em algumas respostas, mas continuou produzindo informações não sustentadas pelas evidências. Considerando a diferença de desempenho e os recursos disponíveis, optou-se por manter o modelo menor. O Qwen 1.5B não será incorporado à aplicação e não é necessário para executá-la.

A comparação foi exploratória, com três configurações e 12 respostas, sem repetição estatística. Os resultados completos e as limitações estão registrados em [Escolha do modelo](03_modeling/escolha_modelo.md).

### Download do modelo utilizado

```powershell
python 03_modeling\baixar_modelo.py
```

### Teste isolado

```powershell
python 03_modeling\testar_modelo_local.py
```

## 12. Executar a aplicação

São necessários dois terminais com o ambiente virtual ativado.

### Terminal 1 — FastAPI

```powershell
python -m uvicorn api:app
```

API: http://127.0.0.1:8000

Documentação automática: http://127.0.0.1:8000/docs

### Terminal 2 — Streamlit

```powershell
python -m streamlit run app.py
```

Aplicação: http://localhost:8501

A FastAPI deve permanecer em execução durante o uso das funcionalidades de IA e integração.

## 13. Rotas da API

| Método | Rota | Funcionalidade |
|---|---|---|
| GET | `/` | Verificar a API |
| GET | `/ufs` | Listar as UFs |
| GET | `/ufs/{estado}` | Consultar uma UF |
| POST | `/observacoes` | Registrar observação |
| GET | `/observacoes` | Listar observações |
| GET | `/ia/status` | Verificar modelo local |
| POST | `/ia/resumo-uf` | Gerar resumo de indicadores |
| POST | `/ia/resumo-mobilize` | Sumarizar textos coletados |

A API utiliza Pydantic para definição e validação da estrutura dos dados.

## 14. Engenharia de Prompt

Na análise do IBGE, o modelo recebe os indicadores da UF selecionada e instruções para utilizar somente essas informações.

Na sumarização do Mobilize, a aplicação recupera os textos associados à categoria selecionada e organiza as evidências no prompt. A implementação atual verifica expressões específicas, realiza uma segunda tentativa quando necessário e utiliza uma saída alternativa se a verificação continuar falhando. A interface identifica o método e disponibiliza os textos originais.

Essa verificação não garante fidelidade semântica. A comparação experimental mostrou que prompts menores e modelos maiores não eliminam extrapolações por si só. Como próxima melhoria, propõe-se a seleção de evidências e a sumarização extrativa orientada pelo Qwen 0.5B. A integração e a validação dessa melhoria ainda estão pendentes.

## 15. Resultados e testes

Os testes anteriores confirmaram a execução local do Qwen, a integração Streamlit/FastAPI, a geração de textos a partir dos indicadores, a recuperação de textos por categoria, o funcionamento da contingência e os retornos HTTP 200 e HTTP 503 nas situações testadas.

Foram identificadas limitações, incluindo extrapolações e respostas incompletas. Na categoria Obstáculos, uma resposta apresentou informações não sustentadas, apesar de passar pela verificação automática. Os testes de 06/12/2026 também demonstraram que o modelo de 1.5B não eliminou esses problemas.

### Ambiente de testes

Windows; Python 3.14; PyTorch 2.15.0+cpu; Transformers 5.23.0; Intel Core i7-1260P; aproximadamente 15,6 GB de RAM; execução em CPU.

Em teste anterior com até 80 novos tokens, foram observados 9,48 segundos na primeira geração e 8,44 segundos na segunda. Esses tempos são específicos do ambiente e das condições testadas.

A IA é complementar e seus resultados devem ser conferidos com as fontes. Os testes das futuras melhorias não são considerados concluídos.

## 16. ESG e ODS 11

A análise dos indicadores de acessibilidade, mobilidade e condições das calçadas pode contribuir para estudos de inclusão social e planejamento urbano. A proposta relaciona-se ao ODS 11 e principalmente à dimensão Social do ESG. A aplicação não substitui avaliações técnicas ou diagnósticos nos locais analisados.

## 17. Documentação do projeto

- [Project Charter](01_business_understanding/project_charter.md)
- [Data Summary Report](02_data_acquisition_understanding/data_summary_report.md)
- [Modeling Report](03_modeling/modeling_report.md)
- [Escolha do modelo](03_modeling/escolha_modelo.md)
- [Integração do LLM](03_modeling/integracao_llm.md)
- [Engenharia de Prompt](03_modeling/prompt_engineering.md)
- [Deployment Report](04_deployment/deployment_report.md)
- [Customer Acceptance Report](05_customer_acceptance/acceptance_report.md)

## 18. Limitações

A aplicação é um protótipo acadêmico. O modelo apresenta limitações de interpretação e geração textual. As fontes possuem diferentes metodologias, períodos e abrangências. A arquitetura completa foi executada localmente, sem implantação pública em servidor externo.

A comparação experimental entre os modelos é limitada às configurações testadas. A melhoria da sumarização e a revisão final das demais funcionalidades permanecem pendentes de validação.

## 19. Autor

Diego Favretto

Curso: Ciência de Dados

Disciplina: Projeto de Bloco — Inteligência Artificial Aplicada

Repositório: https://github.com/diegofavretto-ops/acessibilidade_urbana_brasil
