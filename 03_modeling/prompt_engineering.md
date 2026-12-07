# Engenharia de Prompt

## 1. Objetivo

A Engenharia de Prompt foi utilizada no projeto Acessibilidade Urbana no Brasil para orientar o modelo de linguagem na geração de análises e sínteses relacionadas aos dados reais da aplicação, reduzindo o risco de informações não sustentadas pelas fontes.

## 2. Modelo utilizado

O modelo utilizado permanece sendo `Qwen/Qwen2.5-0.5B-Instruct`, executado localmente com Hugging Face Transformers e PyTorch. Não foi realizado treinamento ou fine-tuning.

O Qwen2.5-1.5B-Instruct foi avaliado separadamente em 06/12/2026 e não será incorporado à aplicação. A comparação e a justificativa estão em [escolha_modelo.md](escolha_modelo.md).

## 3. Estrutura dos prompts

Os prompts incluem a tarefa, o contexto, os dados, as instruções e restrições e o formato esperado da resposta.

## 4. Prompt para análise dos indicadores do IBGE

A API seleciona os indicadores de calçada/passeio, calçadas sem obstáculos, rampas e arborização da UF escolhida. O prompt orienta o modelo a utilizar somente esses dados, não inventar valores, não classificar a UF como acessível ou inacessível, não interpretar os percentuais como percentuais de todas as ruas e não criar um índice geral de acessibilidade.

A funcionalidade é disponibilizada pela rota `POST /ia/resumo-uf`.

## 5. Prompt para sumarização dos textos do Mobilize

O usuário seleciona uma categoria no Streamlit. A FastAPI localiza os trechos correspondentes em `data/mobilize_panorama_calcadas.csv` e os insere dinamicamente no prompt. A funcionalidade é disponibilizada pela rota `POST /ia/resumo-mobilize`.

## 6. Construção dinâmica do prompt

A categoria e as evidências são inseridas utilizando f-strings. Exemplo simplificado:

```python
prompt = f"""
TAREFA:
Produza uma síntese fiel aos textos fornecidos.

CATEGORIA:
{categoria}

EVIDÊNCIAS:
{textos_numerados}

REGRAS:
Utilize somente as informações fornecidas.
Não acrescente fatos externos.
Produza uma resposta curta em português.

RESPOSTA:
"""
```

O prompt completo da versão atual está em `api.py`.

## 7. Refinamento dos prompts

### Primeiro teste

A resposta sobre Rampas foi extensa, apresentou uma introdução desnecessária e terminou sem concluir adequadamente a última frase.

### Segundo teste

Foram acrescentadas instruções para limitar a resposta a duas frases e evitar introduções, títulos e listas. O resultado ficou mais curto, mas apresentou uma conclusão não sustentada pelos textos.

### Terceiro teste

Foram acrescentadas restrições para diferenciar critérios avaliados de problemas efetivamente constatados. Mesmo assim, o modelo utilizou a expressão `falta de rampas de acesso`, embora o texto original mencionasse a existência de rampas como critério de avaliação.

### Quarto teste

Foi implementada uma segunda tentativa de geração quando determinadas expressões fossem identificadas. Durante o teste, a segunda resposta ainda apresentou interpretação inadequada.

### Solução implementada

Foi acrescentada uma saída alternativa identificada na interface como resumo de segurança.

### Comparação de modelos e redução do prompt

Em 06/12/2026, foram avaliadas três configurações experimentais com as categorias Rampas, Iluminação, Obstáculos e Largura, sem a aplicação do resumo de segurança:

| Modelo e prompt | Respostas | Tempo médio de geração |
|---|---:|---:|
| Qwen 0.5B — original | 4 | 10,74 s |
| Qwen 0.5B — curto | 4 | 7,58 s |
| Qwen 1.5B — curto | 4 | 77,04 s |

A simplificação do prompt reduziu o tempo médio no modelo menor, mas não eliminou respostas incompletas e extrapolações. O modelo maior apresentou melhorias parciais em Rampas e Iluminação, porém também confundiu critérios de avaliação com problemas constatados.

A configuração de 1.5B com prompt original não foi executada nos registros disponíveis. A avaliação é exploratória, qualitativa e sem repetição estatística. Os tempos excluem o carregamento dos modelos.

A decisão foi manter o modelo de 0.5B e concentrar os próximos refinamentos na seleção das evidências e na redução do contexto, em vez de aumentar o tamanho do LLM.

## 8. Verificação programática

A função `resumo_tem_extrapolacao()` procura expressões como falta de rampas, ausência de rampas, problemas de calçadas, irregularidades na infraestrutura e deficiências encontradas.

O fluxo atual combina construção do prompt, geração pelo Qwen, verificação de expressões, segunda tentativa quando necessária e apresentação da resposta ou saída alternativa.

A verificação não constitui avaliação semântica completa e não identifica todas as afirmações incorretas.

## 9. Prompt de correção

Quando a primeira resposta apresenta uma expressão verificada, a API envia os textos originais, a resposta anterior, uma solicitação de correção e regras adicionais para evitar as interpretações identificadas.

## 10. Saída alternativa

A função `gerar_resumo_seguro()` retorna uma síntese previamente elaborada para Rampas ou uma mensagem conservadora para as demais categorias. A saída não é uma nova geração do LLM. A interface informa quando ela é utilizada.

## 11. Resultado observado

No teste anterior de Rampas, o sistema recuperou dois trechos, executou o Qwen 0.5B em CPU e apresentou o método `Resumo de segurança baseado nas evidências`. O resultado confirmou o funcionamento da contingência, mas não comprovou que o LLM produziu uma síntese fiel.

## 12. Transparência e rastreabilidade

O campo `metodo_resumo` identifica a primeira resposta aceita pela verificação, a resposta corrigida ou o resumo de segurança. Os textos originais permanecem disponíveis para conferência.

## 13. Limitações e próxima melhoria

Os experimentos demonstraram que tanto o modelo menor quanto o maior podem produzir afirmações não sustentadas. A verificação por expressões não garante fidelidade, e a saída fixa de Rampas depende dos textos existentes no momento do desenvolvimento.

Como evolução, propõe-se selecionar unidades de evidência relevantes, solicitar ao Qwen 0.5B uma seleção extrativa e recuperar a redação diretamente da fonte. Se a seleção falhar, a aplicação poderá apresentar as evidências originais, sem uma síntese inventada ou fixa por categoria.

Essa proposta ainda requer integração e validação com o modelo real. Não é apresentada como funcionalidade já implementada ou aprovada. A geração de resumos estaduais permanece sujeita às limitações anteriores.

## 14. Relação com o ODS 11

A Engenharia de Prompt apoia a interpretação de informações sobre condições das calçadas e acessibilidade urbana, relacionadas ao ODS 11 — Cidades e Comunidades Sustentáveis. A IA é um recurso complementar e não substitui a análise técnica das fontes.

## 15. Conclusão

Os testes demonstraram que boas instruções e modelos maiores não garantem respostas corretas. A manutenção do Qwen 0.5B foi fundamentada na diferença de desempenho e na persistência de extrapolações nos dois modelos. A prioridade é melhorar a fidelidade e a rastreabilidade das respostas, preservando as evidências originais.
