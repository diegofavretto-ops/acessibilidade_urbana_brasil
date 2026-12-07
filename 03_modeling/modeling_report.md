# Modeling Report

## 1. Objetivo da modelagem

A etapa de modelagem do projeto Acessibilidade Urbana no Brasil tem como objetivo utilizar técnicas de análise de dados e Inteligência Artificial para facilitar a interpretação das informações relacionadas às condições do entorno urbano.

A proposta combina análise exploratória de dados com um modelo de linguagem executado localmente. Não foi desenvolvido um modelo de previsão ou classificação, pois o problema está relacionado à consulta, comparação e interpretação das informações.

## 2. Dados utilizados

A modelagem utiliza indicadores quantitativos do Censo Demográfico 2022 do IBGE e informações complementares coletadas por Web Scraping no Mobilize Brasil.

Os dados quantitativos permitem comparar indicadores entre Unidades da Federação e regiões brasileiras. Os dados textuais permitem analisar conteúdos relacionados às condições das calçadas e realizar sumarização automatizada.

## 3. Análise exploratória

Antes da integração com Inteligência Artificial, foram desenvolvidas análises utilizando Python e Pandas:

- cálculo de médias e ordenação de indicadores;
- rankings e comparação entre estados e regiões;
- frequência de palavras e categorias;
- filtragem de textos.

As análises são apresentadas no Streamlit por meio de métricas, tabelas, gráficos e seletores interativos.

## 4. Modelo selecionado

O modelo utilizado permanece sendo `Qwen/Qwen2.5-0.5B-Instruct`, considerando sua execução em CPU, tamanho reduzido, suporte ao português e integração com Hugging Face Transformers.

O Qwen2.5-1.5B-Instruct foi testado experimentalmente e não será incorporado à aplicação. O FLAN-T5-base foi estudado documentalmente, sem execução local. A comparação detalhada está em [escolha_modelo.md](escolha_modelo.md).

## 5. Metodologia

O modelo é utilizado para inferência, sem treinamento ou fine-tuning.

### Análise de indicadores do IBGE

O usuário seleciona uma Unidade da Federação. A aplicação recupera quatro indicadores da base e fornece essas informações ao modelo por meio de um prompt estruturado. A finalidade é apresentar uma análise textual complementar aos dados numéricos.

### Sumarização dos textos do Mobilize

O usuário seleciona uma categoria relacionada às condições das calçadas. A aplicação recupera os textos associados à categoria e solicita ao modelo a seleção de unidades de evidência numeradas. Os textos originais permanecem disponíveis para conferência.

## 6. Engenharia de Prompt

Os prompts orientam o modelo quanto à tarefa, aos dados disponíveis, às restrições e ao formato esperado da resposta. As instruções incluem utilizar somente as informações fornecidas, respeitar o contexto metodológico, não transformar critérios avaliados em problemas constatados e produzir textos curtos em português.

Foram testadas versões original e reduzida do prompt. O refinamento não eliminou todas as extrapolações. Os detalhes estão em [prompt_engineering.md](prompt_engineering.md).

## 7. Avaliação do modelo

A avaliação foi qualitativa, considerando fidelidade, relevância, clareza, ausência de informações inventadas, adequação ao formato e completude. Também foi registrado o tempo de geração.

Em 06/12/2026, foram realizadas três configurações experimentais com quatro categorias do Mobilize: Qwen 0.5B com prompt original e curto, e Qwen 1.5B com prompt curto. Foram produzidas 12 respostas, sem aplicar a saída alternativa da aplicação.

A configuração 1.5B com prompt original não foi executada nos registros disponíveis. Não houve repetição estatística nem cálculo de métricas como ROUGE.

## 8. Resultados observados

Em testes anteriores do Qwen 0.5B com até 80 novos tokens, foram registrados 9,48 segundos na primeira geração e 8,44 segundos na segunda, demonstrando viabilidade técnica de execução local.

Na comparação de 06/12/2026, foram observados os seguintes tempos médios de geração em CPU, sem incluir carregamento:

| Configuração | Tempo médio |
|---|---:|
| Qwen 0.5B — original | 10,74 s |
| Qwen 0.5B — curto | 7,58 s |
| Qwen 1.5B — curto | 77,04 s |

O modelo maior apresentou melhorias parciais em Rampas e Iluminação, mas continuou gerando afirmações não sustentadas pelas evidências, especialmente em Obstáculos e Largura. Com o prompt curto, demorou cerca de 10,17 vezes mais que o modelo menor.

Considerando a persistência de imprecisões e a diferença de desempenho, optou-se por manter o Qwen 0.5B na aplicação. A decisão é específica às condições avaliadas e não representa uma afirmação de superioridade geral.

### 8.1 Resultados da integração extrativa

Os [registros de 22h29](../05_customer_acceptance/evidencias/teste_api_20261206_222916.json) e [22h31](../05_customer_acceptance/evidencias/teste_api_20261206_223147.json) apresentam 9/9 verificações técnicas cada. Das oito solicitações do Mobilize, seis foram seleções corrigidas e duas contingências (Iluminação). Rampas apresentou seleção relevante; Obstáculos e Largura apresentaram conteúdo literal, mas parcialmente relevante. O tempo médio HTTP do último teste foi 5,82 s contra 14,07 s no teste da estratégia anterior (redução observada de 58,7%, sem controle experimental de carregamento). Esses tempos não devem ser confundidos com os tempos isolados de geração da comparação entre modelos.

## 9. Estratégia de contingência

No Mobilize, o Qwen 0.5B seleciona um ou dois IDs de unidades de evidência recuperadas da categoria. Python valida o formato, a faixa e a ausência de duplicidades e copia literalmente as unidades escolhidas. Se duas tentativas falharem, apresenta os textos originais com aviso de contingência. A seleção não garante relevância semântica ou completude. O resumo estadual permanece com geração livre e deve ser conferido com os dados.

A API 3.3.0 foi validada em duas execuções reais em 06/12/2026, registradas no commit `1cc4e37`: 9/9 verificações técnicas em cada execução. Nas oito solicitações ao Mobilize, seis retornaram seleção extrativa corrigida e duas retornaram contingência com evidências originais. A aprovação técnica não implica aprovação semântica. A instalação em clone limpo e a verificação visual da interface final ainda não estão comprovadas.

## 10. Integração com a aplicação

- `llm_local.py`: carregamento e execução do modelo de 0.5B;
- `api.py`: recuperação dos dados, construção dos prompts e tratamento das respostas;
- `pages/api_llm.py`: apresentação de indicadores e análises textuais;
- `pages/mobilize.py`: análise das informações coletadas e sumarização textual.

A comparação foi executada separadamente pelo script `03_modeling/comparar_modelos.py`, sem substituir o modelo integrado.

## 11. Relação com o ODS 11 e ESG

A modelagem procura facilitar a interpretação de informações relacionadas à acessibilidade urbana, às condições das calçadas e à mobilidade de pedestres. Esses temas estão relacionados ao ODS 11 — Cidades e Comunidades Sustentáveis — e principalmente à dimensão Social do ESG.

A aplicação pode auxiliar estudos e planejamento urbano, sem substituir avaliações técnicas especializadas.

## 12. Limitações

- Capacidade reduzida de interpretação e possibilidade de extrapolações e truncamentos.
- Quantidade limitada de textos e diferenças metodológicas entre as fontes.
- Execução em CPU e comparação experimental exploratória, sem repetição.
- Validação de IDs sem garantia de relevância semântica.
- Sumarização extrativa validada tecnicamente nas oito solicitações registradas; relevância variável e contingência em duas delas.

## 13. Conclusão

A etapa de modelagem integrou análise exploratória e Inteligência Artificial aos dados reais do projeto. Os testes demonstraram a viabilidade técnica da execução local e identificaram limitações importantes.

A avaliação comparativa fundamentou a manutenção do modelo menor. A Inteligência Artificial permanece como ferramenta complementar de interpretação, com os dados originais como principal referência para análise.
