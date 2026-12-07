# Escolha do modelo local

## 1. Modelo selecionado

O modelo escolhido para o projeto foi `Qwen/Qwen2.5-0.5B-Instruct`. Ele é executado localmente com Hugging Face Transformers, sem necessidade de uma API externa de Inteligência Artificial.

A escolha considerou o tamanho do modelo, a execução no computador disponível, a capacidade de seguir instruções, o suporte ao português, a licença e a integração com Python.

## 2. Características do Qwen2.5-0.5B-Instruct

Segundo o model card oficial, o modelo possui aproximadamente 0,49 bilhão de parâmetros. É um modelo causal de linguagem ajustado para seguir instruções, com suporte multilíngue, incluindo português, e licença Apache 2.0.

## 3. Por que utilizar um modelo pequeno

O ambiente utilizado possui processador Intel Core i7-1260P, aproximadamente 15,6 GB de RAM e execução em CPU, sem CUDA disponível.

A aplicação utiliza o modelo para produzir análises curtas de indicadores e sumarizar textos coletados por Web Scraping. Não pretende resolver tarefas gerais complexas. Por isso, a escolha considera tanto a qualidade das respostas quanto o tempo de processamento e a viabilidade da execução local.

## 4. Teste local

Em um teste anterior com geração de até 80 novos tokens, foram registrados 9,48 segundos na primeira geração e 8,44 segundos na segunda. O módulo `llm_local.py` utiliza `lru_cache` para reutilizar o modelo carregado em memória. Esses resultados demonstraram a viabilidade técnica da execução em CPU.

## 5. Comparação experimental com Qwen2.5-1.5B-Instruct

Em atendimento ao feedback recebido, no dia 06/12/2026 foi executada uma comparação exploratória entre o modelo original e o `Qwen/Qwen2.5-1.5B-Instruct`, que possui aproximadamente 1,54 bilhão de parâmetros e pertence à mesma família de modelos.

O script `03_modeling/comparar_modelos.py` foi utilizado localmente com textos reais do Mobilize Brasil, sem aplicar a saída alternativa da aplicação. Foram avaliadas quatro categorias: Rampas, Iluminação, Obstáculos e Largura. Os modelos foram executados separadamente em CPU, com limite de 120 novos tokens nas configurações comparadas.

### Tempos registrados

| Categoria | Qwen 0.5B — original | Qwen 0.5B — curto | Qwen 1.5B — curto |
|---|---:|---:|---:|
| Rampas | 22,54 s | 8,71 s | 81,55 s |
| Iluminação | 6,37 s | 4,21 s | 73,12 s |
| Obstáculos | 9,75 s | 9,10 s | 81,80 s |
| Largura | 4,31 s | 8,28 s | 71,70 s |
| Média de geração | 10,74 s | 7,58 s | 77,04 s |
| Carregamento | 14,26 s | 4,59 s | 16,77 s |

Os tempos de geração não incluem o carregamento. Com o mesmo prompt curto, o modelo de 1.5B demorou aproximadamente 10,17 vezes mais. O modelo menor apresentou tempo médio cerca de 90,2% inferior nessa comparação.

### Avaliação qualitativa

| Categoria | 0.5B original | 0.5B curto | 1.5B curto |
|---|---|---|---|
| Rampas | Inadequado | Incompleto | Parcialmente adequado |
| Iluminação | Inadequado | Inadequado | Parcialmente adequado |
| Obstáculos | Inadequado | Inadequado | Inadequado |
| Largura | Inadequado | Inadequado | Inadequado |

A avaliação foi manual, considerando fidelidade, relevância e completude. O modelo maior apresentou melhorias parciais em Rampas e Iluminação, mas continuou transformando critérios avaliados em deficiências constatadas. Em Obstáculos, também produziu uma resposta incompleta.

O modelo menor apresentou extrapolações, respostas incompletas e informações que não estavam sustentadas pelos trechos selecionados. Portanto, a escolha pelo modelo menor não significa que suas respostas sejam mais corretas.

### Limites do experimento

Foram realizadas três das quatro configurações planejadas, totalizando 12 respostas. Não foi executada a configuração de 1.5B com o prompt original nos registros disponíveis. Foi realizada uma execução por categoria e configuração, sem repetição estatística, ROUGE ou métrica formal de fidelidade. A comparação direta de desempenho entre os dois modelos considera somente o prompt curto.

Os arquivos CSV informados pelo script foram:

- `03_modeling/resultados_comparacao/0.5b_original_20261206_210416.csv`;
- `03_modeling/resultados_comparacao/0.5b_curto_20261206_210539.csv`;
- `03_modeling/resultados_comparacao/1.5b_curto_20261206_210754.csv`.

Os registros devem ser preservados junto à documentação experimental. Os pesos dos modelos permanecem fora do GitHub.

## 6. Comparação com FLAN-T5-base

Outra alternativa analisada documentalmente foi `google/flan-t5-base`, modelo encoder-decoder voltado a tarefas de texto para texto. Seu model card informa suporte ao português e licença Apache 2.0.

Sua adoção exigiria adaptar a integração atualmente baseada em `AutoModelForCausalLM` para uma classe de modelo Seq2Seq. Não foi realizado teste experimental local com FLAN-T5-base.

## 7. Comparação resumida

| Característica | Qwen 0.5B | Qwen 1.5B | FLAN-T5-base |
|---|---|---|---|
| Arquitetura | Causal | Causal | Encoder-decoder |
| Licença | Apache 2.0 | Apache 2.0 | Apache 2.0 |
| Teste local | Sim | Sim | Não |
| Utilização | Modelo da aplicação | Apenas experimental | Alternativa documental |

Os pesos em FP32 exigiriam teoricamente cerca de 1,96 GB e 6,16 GB, respectivamente, para os dois modelos Qwen. Esses valores são estimativas dos pesos, não medições de consumo real de RAM.

## 8. Limitações observadas no modelo escolhido

O modelo pode transformar um critério como `existência de rampas de acessibilidade` em uma afirmação sobre `falta de rampas`, sem que a fonte sustente essa conclusão. Também pode inventar valores, omitir informações ou terminar uma resposta de forma incompleta.

## 9. Estratégia adotada para reduzir extrapolações

No Mobilize, o Qwen 0.5B seleciona um ou dois IDs de unidades de evidência recuperadas da categoria. Python valida o formato, a faixa e a ausência de duplicidades e copia literalmente as unidades escolhidas. Se duas tentativas falharem, apresenta os textos originais com aviso de contingência. A seleção não garante relevância semântica ou completude. O resumo estadual permanece com geração livre e deve ser conferido com os dados.

A integração da versão 3.3.0 foi preparada. Os testes com o Qwen real, a interface e a instalação limpa devem ser registrados após a execução local. A reprodução do SIDRA já consta nos arquivos de auditoria publicados no commit ce3ca97: 27 UFs, zero divergências e origem API.

## 10. Engenharia de Prompt

Foram utilizados prompts com restrições para limitar a geração às informações fornecidas, evitar conclusões externas, diferenciar critérios de resultados e produzir textos curtos em português. O teste com prompt reduzido mostrou que simplificar instruções, isoladamente, não garante fidelidade.

## 11. Licença

Os model cards consultados informam licença Apache 2.0 para os três modelos considerados.

## 12. Decisão final

Optou-se pela manutenção do Qwen2.5-0.5B-Instruct como único modelo de inferência da aplicação. Embora o modelo maior tenha melhorado parcialmente algumas respostas, não resolveu os problemas de fidelidade e apresentou tempo de processamento significativamente superior no computador utilizado.

A decisão considera os resultados experimentais, a arquitetura existente, a viabilidade de execução local e a experiência do usuário. O Qwen de 1.5B permanece apenas como modelo avaliado, sem integração à FastAPI ou ao Streamlit e sem necessidade de instalação para executar o projeto.

Não será realizado fine-tuning nesta etapa. A prioridade é aprimorar a Engenharia de Prompt, a seleção de evidências e a verificação das respostas. A decisão não implica superioridade geral do modelo menor, mas sua adequação às condições específicas do projeto.

## 13. Fontes consultadas

- [Qwen2.5-0.5B-Instruct — model card](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct)
- [Qwen2.5-1.5B-Instruct — model card](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct)
- [FLAN-T5-base — model card](https://huggingface.co/google/flan-t5-base)
- Registros de execução local do script de comparação em 06/12/2026.
- Textos originais em `data/mobilize_panorama_calcadas.csv`.
