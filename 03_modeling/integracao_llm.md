# Integração do modelo de linguagem local

## 1. Modelo utilizado

O projeto utiliza `Qwen/Qwen2.5-0.5B-Instruct`, executado localmente, sem utilização de API externa de Inteligência Artificial.

Após a comparação experimental de 06/12/2026, optou-se por manter esse modelo. O Qwen2.5-1.5B-Instruct foi avaliado separadamente e não será incorporado à aplicação. A justificativa está em [escolha_modelo.md](escolha_modelo.md).

## 2. Ambiente utilizado

- Python 3.14;
- PyTorch 2.15.0+cpu;
- Transformers 5.23.0;
- Intel Core i7-1260P;
- aproximadamente 15,6 GB de RAM;
- CPU, sem CUDA.

O modelo utilizado está armazenado em `models/qwen2.5-0.5b-instruct`. A pasta `models/` está excluída do versionamento. Não é necessário baixar o modelo de 1.5B para executar o projeto.

## 3. Arquitetura da aplicação

| Arquivo | Responsabilidade |
|---|---|
| `app.py` | Navegação entre páginas do Streamlit |
| `comum.py` | Carregamento compartilhado dos dados |
| `api.py` | Rotas, seleção de dados, prompts e tratamento de respostas |
| `llm_local.py` | Carregamento e execução do modelo |
| `pages/api_llm.py` | Consulta à API e análise dos indicadores |
| `pages/mobilize.py` | Análise dos dados do Mobilize e sumarização |
| `03_modeling/baixar_modelo.py` | Download do modelo utilizado |
| `03_modeling/testar_modelo_local.py` | Teste isolado do modelo |

O script experimental `03_modeling/comparar_modelos.py` é independente da execução normal da aplicação.

## 4. Carregamento do modelo

O arquivo `llm_local.py` concentra as funções `carregar_tokenizer()`, `carregar_modelo()`, `obter_status_modelo()` e `gerar_resposta()`. O carregamento utiliza `lru_cache` para reutilizar o modelo em memória. É realizada somente inferência, sem treinamento ou fine-tuning.

## 5. Desempenho observado

No teste anterior com até 80 novos tokens, foram registrados 9,48 e 8,44 segundos. Na comparação posterior com prompt curto e quatro categorias do Mobilize, o tempo médio de geração foi de 7,58 segundos no modelo de 0.5B e 77,04 segundos no de 1.5B.

Esses tempos não incluem o carregamento no experimento comparativo e não representam a duração completa de uma requisição da API, que pode envolver uma segunda tentativa de geração. Os resultados detalhados e suas limitações estão em `escolha_modelo.md`.

## 6. Integração com FastAPI

### GET /ia/status

Permite consultar informações sobre o modelo e dispositivo utilizado e a disponibilidade dos arquivos locais.

### POST /ia/resumo-uf

Recebe uma Unidade da Federação, por exemplo `{"estado": "Santa Catarina"}`. A API consulta a base do IBGE e fornece ao modelo indicadores de calçada/passeio, calçadas sem obstáculos, rampas e arborização. A análise textual é apresentada junto aos indicadores originais.

### POST /ia/resumo-mobilize

Recebe uma categoria, por exemplo `{"categoria": "Rampas"}`. A API seleciona os textos correspondentes em `data/mobilize_panorama_calcadas.csv` e os envia ao modelo para sumarização.

## 7. Sumarização automatizada

Na versão atual, o Streamlit envia a categoria à FastAPI, que seleciona os textos do CSV, constrói o prompt, executa o Qwen e verifica a resposta. O resultado retorna à interface, onde os textos originais permanecem disponíveis.

## 8. Engenharia de Prompt

Os prompts orientam o modelo a utilizar somente as evidências fornecidas, não acrescentar fatos externos, não transformar critérios avaliados em problemas constatados, evitar recomendações não solicitadas e produzir uma resposta curta em português.

## 9. Avaliação das respostas geradas

Em testes da categoria Rampas, o modelo apresentou a expressão `falta de rampas`, embora a fonte mencionasse a existência de rampas como critério avaliado. Isso demonstrou que instruções específicas não garantem fidelidade.

A comparação com o modelo maior revelou que esse problema também ocorre no Qwen 1.5B. Portanto, aumentar o tamanho do modelo não foi considerado uma solução suficiente para o projeto.

## 10. Verificação programática

A implementação atual em `api.py` utiliza a função `resumo_tem_extrapolacao()` para procurar expressões previamente definidas. Se uma dessas expressões é encontrada, o modelo recebe um prompt de correção.

Caso a segunda resposta também apresente as expressões verificadas, a função `gerar_resumo_seguro()` fornece uma saída alternativa. Para Rampas, existe uma síntese previamente elaborada; para outras categorias, uma mensagem conservadora que orienta a consulta aos textos originais.

Essa verificação não constitui validação semântica completa.

## 11. Transparência na apresentação dos resultados

O campo `metodo_resumo` informa se a resposta corresponde à primeira geração aceita pela verificação, à resposta corrigida ou ao resumo de segurança. A interface diferencia uma saída alternativa de uma resposta do LLM e mantém as evidências disponíveis.

## 12. Resultado observado

No teste anterior de Rampas, foram recuperados dois trechos, com execução em CPU e modelo Qwen 0.5B. O método apresentado foi `Resumo de segurança baseado nas evidências`.

O texto apresentado mencionou a necessidade de calçadas de qualidade e os critérios do levantamento. Não foi gerado diretamente pelo LLM, pois as respostas anteriores não passaram pela verificação programática.

## 13. Validação com Pydantic

A API utiliza modelos Pydantic, incluindo `StatusIAResposta`, `ResumoUFEntrada`, `IndicadoresResumo`, `ResumoUFResposta`, `ResumoMobilizeEntrada` e `ResumoMobilizeResposta`. A validação de estrutura e tipos não equivale à verificação semântica das respostas.

## 14. Tratamento de erros

- HTTP 200: solicitação processada com sucesso.
- HTTP 404: UF ou categoria não encontrada.
- HTTP 422: entrada inválida.
- HTTP 503: modelo ou dados necessários indisponíveis, incluindo determinadas falhas de execução.
- HTTP 500: erro inesperado.

## 15. Execução da aplicação

Na raiz do projeto, com o ambiente virtual ativado, executar em um terminal:

```powershell
python -m uvicorn api:app
```

Documentação: http://127.0.0.1:8000/docs

Em outro terminal:

```powershell
python -m streamlit run app.py
```

Dashboard: http://localhost:8501

Ambos os processos devem permanecer em execução para as funcionalidades de IA.

## 16. Limitações e possibilidades de melhoria

O modelo pode apresentar dificuldades de interpretação, extrapolações e truncamentos. A verificação por expressões não substitui avaliação humana. A síntese alternativa de Rampas depende dos textos conhecidos na época de desenvolvimento.

A comparação experimental entre os modelos já foi realizada de forma exploratória. A próxima melhoria proposta consiste em selecionar evidências relevantes, testar a sumarização extrativa orientada pelo modelo menor e eliminar respostas fixas por categoria. Essas alterações ainda requerem integração e teste real, não fazendo parte da versão de código descrita neste documento.

## 17. Conclusão

A aplicação integra dados reais, Web Scraping, Python, Pandas, FastAPI, Streamlit e um modelo executado localmente. A decisão de manter o Qwen 0.5B preserva a arquitetura e a viabilidade computacional. Os dados e textos originais permanecem como principais referências para interpretação dos resultados.
