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

O exemplo acima pertence à geração livre anterior; o prompt extrativo atual está em `sumarizacao.py`.

## 7. Refinamento dos prompts — histórico da geração livre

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

## 8. Verificação programática — versão atual

No Mobilize, o Qwen 0.5B seleciona um ou dois IDs de unidades de evidência recuperadas da categoria. Python valida o formato, a faixa e a ausência de duplicidades e copia literalmente as unidades escolhidas. Se duas tentativas falharem, apresenta os textos originais com aviso de contingência. A seleção não garante relevância semântica ou completude. O resumo estadual permanece com geração livre e deve ser conferido com os dados.

## 9. Prompt de correção

A segunda tentativa reforça o formato e os limites dos IDs.

## 10. Saída alternativa

A contingência apresenta o material original, não um resumo fixo.

## 11. Validação

A integração da versão 3.3.0 foi preparada. Os testes com o Qwen real, a interface e a instalação limpa devem ser registrados após a execução local. A reprodução do SIDRA já consta nos arquivos de auditoria publicados no commit ce3ca97: 27 UFs, zero divergências e origem API.

## 12. Transparência e rastreabilidade

O campo `metodo_resumo` informa o método efetivamente utilizado e as fontes permanecem disponíveis.

## 13. Limitações

A seleção pode não representar todo o contexto. A geração estadual continua sujeita a extrapolações.

## 14. Relação com o ODS 11

A Engenharia de Prompt apoia a interpretação de informações sobre condições das calçadas e acessibilidade urbana, relacionadas ao ODS 11 — Cidades e Comunidades Sustentáveis. A IA é um recurso complementar e não substitui a análise técnica das fontes.

## 15. Conclusão

Os testes demonstraram que boas instruções e modelos maiores não garantem respostas corretas. A manutenção do Qwen 0.5B foi fundamentada na diferença de desempenho e na persistência de extrapolações nos dois modelos. A prioridade é melhorar a fidelidade e a rastreabilidade das respostas, preservando as evidências originais.
