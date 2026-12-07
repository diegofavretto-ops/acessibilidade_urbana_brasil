# Project Charter

## Nome do projeto

**Acessibilidade Urbana no Brasil**

## Problema

Informações sobre acessibilidade urbana, mobilidade de pedestres e características do entorno estão distribuídas em diferentes fontes. Isso dificulta a comparação territorial e a identificação de locais que merecem investigação para planejamento de intervenções. O projeto reúne indicadores e evidências sem classificar uma UF como simplesmente acessível ou inacessível.

## Objetivo

Desenvolver uma aplicação de Ciência de Dados que integre aquisição, tratamento, análise, visualização e inteligência artificial para apoiar decisões de planejamento urbano. A solução utiliza Censo 2022, API SIDRA, Web Scraping do Mobilize, Python, Pandas, Streamlit, FastAPI e Qwen local.

## Relação com o problema de negócio

O gestor público pode consultar os indicadores, comparar territórios e selecionar áreas para investigação, reduzindo o esforço de reunir dados dispersos. O painel permite consultar as evidências textuais e elaborar uma triagem inicial; não substitui vistorias ou projetos técnicos.

## Escopo dos dados

### Fonte quantitativa principal

IBGE — Censo Demográfico 2022 — Características Urbanísticas do Entorno dos Domicílios, [SIDRA 9584](https://sidra.ibge.gov.br/tabela/9584). A base contém 27 UFs e sete indicadores: calçada, ausência de obstáculos, rampas, arborização, iluminação pública, pontos de ônibus/van e vias para bicicleta. Rampas e ausência de obstáculos usam como referência os entornos com calçada. Os valores não representam percentuais de todas as ruas.

### Fontes complementares

Mobilize Brasil — Calçadas do Brasil: notas em 228 locais; Panorama das Calçadas: 17 trechos classificados em categorias como rampas, degraus, largura, obstáculos, iluminação e sinalização. São fontes com unidades de análise, períodos e metodologias diferentes do IBGE; não são diretamente comparáveis.

## Ciclo de Ciência de Dados

### 1. Entendimento do problema

Identificação da necessidade de reunir informações sobre acessibilidade e apoiar a triagem territorial.

### 2. Aquisição e entendimento dos dados

A coleta do SIDRA é reproduzível pelo script `02_data_acquisition_understanding/coleta_ibge_sidra.py`. O resultado registrado contém 27 UFs e zero divergências em relação ao CSV original. Os scripts de scraping utilizam Requests e BeautifulSoup e preservam os últimos dados válidos em caso de indisponibilidade da fonte.

### 3. Preparação e análise

Python e Pandas organizam os indicadores, calculam percentuais, médias simples entre UFs, rankings e comparações, além de frequências de termos e categorias dos textos.

### 4. Modelagem e Inteligência Artificial

O Qwen2.5-0.5B-Instruct é executado em CPU para análises textuais de indicadores e sumarização do Mobilize, sem fine-tuning. O modelo de 1.5B foi avaliado experimentalmente e não será integrado, conforme [escolha do modelo](../03_modeling/escolha_modelo.md).

### 5. Apresentação dos resultados

O Streamlit apresenta gráficos, tabelas, filtros, evidências e o caso concreto de impacto. A FastAPI disponibiliza consultas e as funcionalidades do LLM.

## Funcionalidade de sumarização de textos

Na versão 3.3.0 da API, o usuário escolhe uma categoria, a API recupera os textos correspondentes, o Qwen seleciona até duas unidades numeradas e Python recupera o texto original. O método utilizado e as fontes são exibidos no Streamlit. A integração real desta versão deve ser comprovada no relatório de aceitação.

## Engenharia de Prompt

A geração livre anterior apresentou extrapolações mesmo com instruções detalhadas. A nova estratégia reduz a tarefa do LLM à seleção de identificadores, com limite de 16 novos tokens por tentativa. A análise estadual mantém geração livre e deve ser conferida com os indicadores originais.

## Validação da resposta da IA

O módulo `sumarizacao.py` valida formato, faixa e duplicidade dos IDs. Caso duas tentativas falhem, apresenta as evidências originais, sem resumo fixo. O controle impede a inserção de novas frases pelo LLM no resultado extrativo, mas não garante relevância, completude ou preservação de todo o contexto.

## ODS e ESG

O projeto relaciona-se ao pilar Social do ESG e ao ODS 11, especialmente à meta 11.7 de acesso universal a espaços públicos seguros, inclusivos, acessíveis e verdes. A página Impacto ESG e ODS exemplifica a decisão de um gestor estadual: Santa Catarina e Rio Grande do Sul apresentam 26,7% no indicador de rampas e Paraná 43,4%, diferença de 16,7 pontos percentuais. O gestor pode iniciar diagnósticos nos territórios com menor cobertura, solicitar vistorias municipais em rotas próximas a escolas, serviços de saúde e transporte coletivo e, após avaliação técnica, priorizar adequações. Não se trata de comprovação de impacto já realizado nem de indicador oficial da meta 11.7. Veja [caso concreto](impacto_esg_ods.md).

## Stakeholders

Gestores públicos, engenheiros, arquitetos e urbanistas, estudantes, pesquisadores e cidadãos interessados em mobilidade e acessibilidade.

## Critérios de sucesso

- Consultar 27 UFs e sete indicadores e reproduzir a base a partir do SIDRA.
- Visualizar e comparar indicadores, avaliações e textos coletados.
- Apresentar um caso concreto de apoio à decisão vinculado ao ODS 11.
- Permitir solicitar sínteses em tempo de execução, identificar o método e consultar as evidências.
- Validar IDs de seleção, distinguir contingência e revisar manualmente a relevância.
- Comprovar o fluxo Streamlit/FastAPI/Qwen, documentar limitações e permitir instalação a partir do GitHub.

## Resultado esperado

Aplicação acadêmica que integra coleta, análise exploratória, visualização e IA para apoiar diagnósticos e decisões de planejamento, sem substituir a avaliação técnica local. A conclusão dos testes integrados deve ser registrada no relatório de aceitação.
