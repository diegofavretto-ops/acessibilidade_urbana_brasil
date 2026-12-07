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
- sumarização automatizada de textos e consulta às evidências utilizadas;
- caso prático de impacto ESG e ODS 11.7.

## 4. Fontes de dados

### IBGE

Censo Demográfico 2022 — Características Urbanísticas do Entorno dos Domicílios, [Tabela SIDRA 9584](https://sidra.ibge.gov.br/tabela/9584).

Os indicadores incluem calçadas, rampas, obstáculos, arborização, iluminação pública, pontos de transporte coletivo e vias para bicicletas. Os percentuais representam características observadas no entorno dos domicílios considerados na pesquisa, não percentuais de todas as ruas de cada estado.

### Mobilize Brasil

- [Calçadas do Brasil: notas em 228 locais](https://www.mobilize.org.br/estatisticas/31/calcadas-do-brasil-ficam-com-media-34.html)
- [Panorama das calçadas](https://www.mobilize.org.br/campanhas/calcadas-do-brasil/levantamento)

A primeira fonte contém avaliações numéricas e a segunda contém textos organizados em categorias. As informações foram coletadas com Requests e BeautifulSoup. As fontes possuem metodologias diferentes e não são diretamente equivalentes.

## 5. Metodologia

O projeto foi organizado de acordo com o Team Data Science Process (TDSP), com correspondência às seis fases do [CRISP-DM](crisp_dm.md).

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
├── sumarizacao.py
├── crisp_dm.md
├── tests/
├── README.md
├── requirements.txt
├── .gitignore
├── pages/
│   ├── inicio.py
│   ├── impacto.py
│   ├── panorama.py
│   ├── comparacoes.py
│   ├── mobilize.py
│   ├── dados.py
│   └── api_llm.py
├── 01_business_understanding/
│   ├── project_charter.md
│   └── impacto_esg_ods.md
├── 02_data_acquisition_understanding/
│   ├── data_summary_report.md
│   ├── coleta_ibge_sidra.py
│   ├── auditoria_sidra/
│   ├── scraping_mobilize.py
│   ├── scraping_mobilize_panorama.py
│   └── ufs_streamlit_resumo.csv
├── 03_modeling/
│   ├── baixar_modelo.py
│   ├── testar_modelo_local.py
│   ├── comparar_modelos.py
│   ├── resultados_comparacao/
│   ├── escolha_modelo.md
│   ├── integracao_llm.md
│   ├── prompt_engineering.md
│   └── modeling_report.md
├── 04_deployment/
│   └── deployment_report.md
├── 05_customer_acceptance/
│   ├── acceptance_report.md
│   ├── testar_api_final.py
│   └── evidencias/
├── data/
└── models/
    └── qwen2.5-0.5b-instruct/
```

O script `03_modeling/comparar_modelos.py` e os três CSVs em `03_modeling/resultados_comparacao/` foram publicados no commit `ce3ca97`. O modelo maior não é necessário para executar a aplicação.

A pasta `models/` é criada após o download do modelo e não é enviada ao GitHub.

## 9. Instalação

```powershell
git clone https://github.com/diegofavretto-ops/acessibilidade_urbana_brasil.git
cd acessibilidade_urbana_brasil
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 10. Coleta de dados

### Reprodução da base IBGE/SIDRA

```powershell
python 02_data_acquisition_understanding/coleta_ibge_sidra.py
```

O coletor consulta a tabela 9584, seleciona a espécie de domicílio pelos totais da base versionada, gera prévia e relatório de diferenças em `02_data_acquisition_understanding/auditoria_sidra/`. Os percentuais de rampas e calçadas sem obstáculos usam o total com calçada; os demais usam a base de domicílios. A arborização soma as categorias com árvores. Se for necessário atualizar o CSV e a prévia for idêntica, executar com `--aplicar`. Em divergência ou falha, preserva-se a base original para revisão. A execução registrada no commit `ce3ca97` retornou 27 UFs, zero divergências e origem API. A resposta bruta, metadados, prévia e relatório de diferenças estão versionados.

### Web Scraping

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

No Mobilize, o Qwen 0.5B seleciona um ou dois IDs de unidades de evidência recuperadas da categoria. Python valida o formato, a faixa e a ausência de duplicidades e copia literalmente as unidades escolhidas. Se duas tentativas falharem, apresenta os textos originais com aviso de contingência. A seleção não garante relevância semântica ou completude. O resumo estadual permanece com geração livre e deve ser conferido com os dados.

A API 3.3.0 foi validada em duas execuções reais em 06/12/2026, registradas no commit `1cc4e37`: 9/9 verificações técnicas em cada execução. Nas oito solicitações ao Mobilize, seis retornaram seleção extrativa corrigida e duas retornaram contingência com evidências originais. A aprovação técnica não implica aprovação semântica. A instalação em clone limpo e a verificação visual da interface final ainda não estão comprovadas.

## 15. Resultados e testes

Os testes anteriores confirmaram a execução local do Qwen, a integração Streamlit/FastAPI, a geração de textos a partir dos indicadores, a recuperação de textos por categoria, o funcionamento da contingência e os retornos HTTP 200 e HTTP 503 nas situações testadas.

Foram identificadas limitações, incluindo extrapolações e respostas incompletas. Na categoria Obstáculos, uma resposta apresentou informações não sustentadas, apesar de passar pela verificação automática. Os testes de 06/12/2026 também demonstraram que o modelo de 1.5B não eliminou esses problemas.

### Ambiente de testes

Windows; Python 3.14; PyTorch 2.15.0+cpu; Transformers 5.23.0; Intel Core i7-1260P; aproximadamente 15,6 GB de RAM; execução em CPU.

Em teste anterior com até 80 novos tokens, foram observados 9,48 segundos na primeira geração e 8,44 segundos na segunda. Esses tempos são específicos do ambiente e das condições testadas.

A IA é complementar e seus resultados devem ser conferidos com as fontes. Os registros finais estão disponíveis em [22h29](05_customer_acceptance/evidencias/teste_api_20261206_222916.json) e [22h31](05_customer_acceptance/evidencias/teste_api_20261206_223147.json). Os dois testes totalizaram 18/18 verificações técnicas aprovadas, incluindo consultas às 27 UFs e retornos HTTP 404 e 422. O teste de 22h25 (5/9) foi preservado como histórico: as respostas do Mobilize ainda correspondiam à implementação anterior.

| Indicador | Resultado observado |
|---|---:|
| UFs / indicadores | 27 / 7 |
| Divergências da reprodução SIDRA | 0 |
| Avaliações / trechos do Mobilize | 228 / 17 |
| Seleções extrativas válidas | 6/8 (75%) |
| Contingência com textos originais | 2/8 (25%) |
| Tempo médio HTTP — implementação anterior / última execução | 14,07 s / 5,82 s |

A redução observada de 58,7% é uma comparação exploratória de quatro requisições por execução, sem controle das condições de carregamento, e não um benchmark de desempenho geral. Rampas teve seleção relevante; Obstáculos e Largura tiveram seleção literal, porém pouco específica; Iluminação acionou contingência. O resumo estadual classificou SC incorretamente como cidade e terminou truncado, embora os três percentuais citados correspondessem à base. A avaliação detalhada está no [relatório de aceitação](05_customer_acceptance/acceptance_report.md).

Para validar uma instalação nova, siga o [Deployment Report](04_deployment/deployment_report.md). Os CSVs versionados permitem executar o dashboard sem repetir as coletas. O download inicial do modelo e das dependências exige internet.

## 16. ESG e ODS 11

A página Impacto ESG e ODS apresenta uma triagem de territórios pelo indicador de rampas. Na base atual, Santa Catarina e Rio Grande do Sul têm 26,7% e Paraná 43,4%. O caso propõe investigar os territórios com menor cobertura, realizar vistorias municipais e priorizar intervenções após diagnóstico técnico. A proposta está vinculada à meta 11.7 e ao pilar Social; não demonstra impacto efetivamente alcançado. Consulte [caso prático](01_business_understanding/impacto_esg_ods.md).

## 17. Documentação do projeto

- [Correspondência CRISP-DM e TDSP](crisp_dm.md)
- [Impacto ESG e ODS 11](01_business_understanding/impacto_esg_ods.md)
- [Roteiro de evidências](05_customer_acceptance/evidencias/README.md)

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

A comparação experimental entre os modelos é limitada às configurações testadas. A reprodução da base e os testes HTTP da nova sumarização estão documentados. Ainda não há comprovação de instalação limpa, registro local dos testes unitários finais ou capturas do layout final. As capturas foram solicitadas no feedback, mas não fazem parte das novas evidências apresentadas.

## 19. Autor

Diego Favretto

Curso: Ciência de Dados

Disciplina: Projeto de Bloco — Inteligência Artificial Aplicada

Repositório: https://github.com/diegofavretto-ops/acessibilidade_urbana_brasil
