# Data Summary Report

## 1. Objetivo deste documento

Registrar as fontes, a aquisição, o tratamento, a qualidade e a utilização dos dados de Acessibilidade Urbana no Brasil. O IBGE constitui a fonte quantitativa principal e duas páginas do Mobilize são fontes complementares.

## 2. Fonte quantitativa principal

IBGE — Censo Demográfico 2022 — Características Urbanísticas do Entorno dos Domicílios, [Tabela SIDRA 9584](https://sidra.ibge.gov.br/tabela/9584). A base utilizada no dashboard e na API é `ufs_streamlit_resumo.csv`, com as 27 UFs.

### 2.1 Reprodução da base

O script `coleta_ibge_sidra.py` consulta a API SIDRA: tabela 9584, variável de contagem 9611, ano 2022, nível N3 e classificações de espécie e características do entorno. A espécie é selecionada pela coincidência dos totais das 27 UFs com a base existente, ou explicitamente para conferência. O código calcula os indicadores, valida a cobertura, gera uma prévia e compara a base obtida com o CSV versionado. Em caso de falha ou divergência, preserva o arquivo original.

```powershell
python 02_data_acquisition_understanding/coleta_ibge_sidra.py
```

O commit `ce3ca97` contém a auditoria da execução real. Conforme `auditoria_sidra/metadados.json`: origem API, ano 2022, espécie 59998, 27 UFs, zero diferenças. O arquivo `diferencas.csv` contém apenas o cabeçalho. A resposta original e a prévia reproduzida também estão versionadas. Esses resultados comprovam a reprodução registrada da base, não uma validação independente de todas as definições estatísticas da fonte. Para reproduzir novamente, basta executar o comando acima; `--aplicar` somente é necessário quando se deseja atualizar o arquivo e a conferência permite.

## 3. Campos utilizados do IBGE

| Campo | Tipo | Finalidade |
|---|---|---|
| Estado | String | UF |
| Regiao | String | Região brasileira |
| Domicilios_base | Integer | Total de domicílios de referência |
| Iluminacao_publica_pct | Float | Iluminação pública |
| Ponto_onibus_van_pct | Float | Ponto de ônibus ou van |
| Via_bicicleta_pct | Float | Via para bicicleta |
| Calcada_passeio_pct | Float | Existência de calçada ou passeio |
| Calcadas_sem_obstaculos_pct | Float | Calçada sem obstáculos |
| Rampas_pct | Float | Rampas |
| Arborizacao_com_arvores_pct | Float | Arborização com árvores |

O cálculo é 100 vezes a contagem da característica dividida pela base correspondente, com uma casa decimal. Rampas e calçadas sem obstáculos utilizam como denominador o total com calçada; os demais indicadores usam a base de domicílios. A arborização soma as categorias com árvores. Não são percentuais de ruas ou certificação geral de acessibilidade.

## 4. Primeira fonte complementar por Web Scraping

Mobilize Brasil — Calçadas do Brasil: notas em 228 locais. O script `scraping_mobilize.py` usa Requests, BeautifulSoup e Pandas e gera `data/calcadas_mobilize.csv`, `data/calcadas_mobilize.txt` e `data/texto_mobilize.txt`. As notas de 0 a 10 avaliam irregularidades, degraus, inclinação, largura, rampas, obstáculos, iluminação, arborização e sinalização.

## 5. Segunda fonte complementar por Web Scraping

Panorama das Calçadas — `scraping_mobilize_panorama.py`. A coleta válida contém 17 trechos com ordem, categorias, texto, fonte e URL em `data/mobilize_panorama_calcadas.csv`, além de arquivo TXT. Um trecho pode pertencer a múltiplas categorias.

## 6. Tratamento de indisponibilidade do Mobilize

O site pode retornar HTTP 200 com aviso de indisponibilidade. Os scripts verificam o conteúdo e preservam o snapshot válido (228 avaliações e 17 trechos) se a coleta falhar. HTTP 200 sozinho não comprova sucesso.

## 7. Tratamento dos dados

Pandas é utilizado para leitura de CSV, seleção de colunas, conversão de valores, cálculo de percentuais e médias, ordenação, agrupamentos, remoção de duplicidades e frequências de termos e categorias. Palavras comuns são removidas na análise de frequência textual.

## 8. Uso dos dados no dashboard

O Streamlit apresenta perfil estadual, rankings, comparação de UFs e regiões, avaliações do Mobilize, frequências textuais, upload/download, consultas da API, resumos e caso concreto ESG. As médias entre UFs são simples e não equivalem a percentuais nacionais ponderados.

## 9. Relação entre os dados do IBGE e Mobilize

As fontes abordam temas comuns, mas possuem metodologias, períodos e unidades diferentes. São complementares e não diretamente comparáveis.

## 10. Decisão sobre Selenium

Requests e BeautifulSoup foram suficientes para as páginas selecionadas quando disponíveis. Não foi necessária interação com navegador ou conteúdo obrigatório carregado por JavaScript.

## 11. API FastAPI

Rotas: `GET /`, `GET /ufs`, `GET /ufs/{estado}`, `POST /observacoes`, `GET /observacoes`, `GET /ia/status`, `POST /ia/resumo-uf` e `POST /ia/resumo-mobilize`. Documentação: http://127.0.0.1:8000/docs.

## 12. Uso do Pydantic

Os modelos Pydantic validam estrutura e tipos de entrada e saída. Essa validação não comprova fidelidade semântica do texto.

## 13. Modelo de linguagem local

Qwen/Qwen2.5-0.5B-Instruct, PyTorch e Transformers, somente inferência. `llm_local.py` utiliza cache para reutilizar o modelo. O Qwen 1.5B foi testado separadamente e não integra a aplicação.

## 14. Ambiente utilizado para o LLM

Ambiente registrado nos testes anteriores: Windows, Python 3.14, PyTorch 2.15.0+cpu, Transformers 5.23.0, Intel Core i7-1260P e aproximadamente 15,6 GB de RAM. Em teste anterior de até 80 novos tokens foram registrados 9,48 e 8,44 segundos. A comparação experimental posterior está em `../03_modeling/escolha_modelo.md`.

## 15. Primeira utilização do LLM — indicadores do IBGE

`POST /ia/resumo-uf` utiliza quatro indicadores: calçada, ausência de obstáculos, rampas e arborização. O prompt restringe o uso de dados externos e a interpretação dos percentuais. A geração permanece livre, sujeita a imprecisões e revisão humana.

## 16. Sumarização automatizada dos textos do Mobilize

`POST /ia/resumo-mobilize`, exemplo `{"categoria":"Rampas"}`, recupera textos associados e solicita a seleção de uma ou duas evidências ao Qwen. A versão 3.3.0 chama `sumarizacao.py`; os trechos são preservados para conferência.

## 17. Engenharia de Prompt

A geração livre anterior confundiu critérios avaliados com problemas constatados. A nova tarefa solicita apenas IDs de unidades numeradas, limitando a geração a 16 tokens por tentativa. O texto exibido é recuperado diretamente da fonte.

## 18. Validação da resposta do LLM

Validação de formato, faixa e IDs distintos. Uma segunda tentativa corrige a forma da resposta; após duas falhas, os textos originais são apresentados como contingência. Não há resumo fixo por categoria. A seleção pode ser irrelevante ou incompleta; a execução integrada precisa ser comprovada.

## 19. Transparência da sumarização

`metodo_resumo` distingue seleção extrativa validada, seleção corrigida e contingência. O Streamlit mostra modelo, dispositivo, quantidade de trechos recuperados e evidências originais.

## 20. Tratamento de erros da API

HTTP 404 para UF ou categoria inexistente; 422 para entrada inválida; 503 para indisponibilidade de modelo ou dados e certas falhas de execução; 500 para erro inesperado. O teste de aceitação deve registrar os resultados reais.

## 21. Integração com Streamlit

`pages/api_llm.py` apresenta indicadores e resumo estadual; `pages/mobilize.py` apresenta notas, análise textual e síntese extrativa. `pages/impacto.py` relaciona dados territoriais a decisões públicas.

## 22. Fluxo completo do projeto

SIDRA e Mobilize → aquisição e tratamento → CSVs → análise exploratória e FastAPI → Qwen e validação → dashboard Streamlit.

## 23. Relação com ODS e ESG

Pilar Social e ODS 11, meta 11.7. O caso de uso descrito em `../01_business_understanding/impacto_esg_ods.md` utiliza o indicador de rampas para orientar investigações e posterior planejamento de obras, sem atribuir causalidade ou impacto realizado.

## 24. Limitações

Fontes com metodologias diferentes, base histórica de 2022, número limitado de textos, eventual indisponibilidade das fontes, processamento em CPU e limitações do modelo. A reprodução foi registrada, mas a seleção extrativa não garante relevância e a geração estadual pode extrapolar. As fontes originais permanecem a referência principal.

## 25. Repositório

https://github.com/diegofavretto-ops/acessibilidade_urbana_brasil
