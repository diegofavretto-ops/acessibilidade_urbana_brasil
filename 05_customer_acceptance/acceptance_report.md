# Customer Acceptance Report

## 1. Objetivo

Verificar se a aplicação Acessibilidade Urbana no Brasil atende aos objetivos definidos no Project Charter, considerando a integração dos dados, as análises, as visualizações e a utilização de Inteligência Artificial.

## 2. Critérios de aceitação

A aplicação foi desenvolvida para permitir consulta aos indicadores das 27 UFs, comparação entre estados e regiões, visualização interativa, análise de dados coletados por Web Scraping, consultas pela FastAPI, geração de análises com LLM local, sumarização automatizada, consulta às evidências e tratamento de falhas.

## 3. Testes de integração

Foram realizados testes entre Streamlit, FastAPI e o modelo local. Uma incompatibilidade entre os campos retornados pela API e os esperados pelo Streamlit foi corrigida na versão 3.2.1 da API, restabelecendo a geração de resumos estaduais.

## 4. Testes da API

| Funcionalidade | Resultado observado nos testes anteriores |
|---|---|
| Inicialização da FastAPI | Funcionamento confirmado |
| Documentação automática | Funcionamento confirmado |
| GET /ia/status | Funcionamento confirmado |
| POST /ia/resumo-uf | HTTP 200 |
| POST /ia/resumo-mobilize | HTTP 200 |
| Modelo local indisponível | HTTP 503 |

O sucesso HTTP comprova o processamento técnico da solicitação, não a fidelidade semântica da resposta.

## 5. Teste de geração de resumo dos indicadores

Foi selecionado Santa Catarina. Os indicadores fornecidos foram: calçada/passeio 79,2%; calçadas sem obstáculos 34,8%; rampas 26,7%; arborização 41,3%.

Modelo: `Qwen/Qwen2.5-0.5B-Instruct`. Dispositivo: CPU. Resposta: HTTP 200.

O texto produzido foi:

> A abordagem para essa análise é baseada nos dados fornecidos sobre as condições urbanas de Santa Catarina, especificamente no Sul. A cidade tem uma calçada/passeio de 79.2%, com uma calçada sem obstáculos de 34.8% e uma rampa de 26.7%. As áreas arboriz

O teste confirmou a integração técnica. Foram identificados dois problemas: referência ao estado como cidade e interrupção da última frase. Os três percentuais apresentados correspondem aos indicadores fornecidos.

## 6. Testes de sumarização dos textos coletados

### Testes anteriores da aplicação integrada

| Categoria | Trechos | Método utilizado | Avaliação |
|---|---:|---|---|
| Rampas | 2 | Resumo de segurança | Conteúdo compatível com os textos |
| Iluminação | 1 | Resumo de segurança | Resposta genérica |
| Obstáculos | 2 | LLM | Extrapolações identificadas na revisão manual |
| Largura | 1 | Resumo de segurança | Resposta genérica |

Na categoria Obstáculos, foram observadas referências a áreas rurais, educação e quantidade de rochas que não estavam sustentadas pelas evidências. A verificação automática não identificou essas extrapolações.

### Comparação experimental em 06/12/2026

O script `03_modeling/comparar_modelos.py` foi executado separadamente da aplicação, sem utilização da saída alternativa. Foram realizadas 12 gerações, distribuídas em três configurações e quatro categorias.

| Configuração | Respostas | Tempo médio de geração |
|---|---:|---:|
| Qwen 0.5B — original | 4 | 10,74 s |
| Qwen 0.5B — curto | 4 | 7,58 s |
| Qwen 1.5B — curto | 4 | 77,04 s |

Os dois modelos produziram extrapolações. O maior apresentou melhora parcial em duas categorias, sem eliminar erros de interpretação, e foi aproximadamente 10,17 vezes mais lento que o menor com o mesmo prompt curto.

A configuração do modelo de 1.5B com prompt original não consta como executada. Os resultados são exploratórios e não representam um benchmark repetido ou uma avaliação quantitativa da qualidade.

Decisão: manter o Qwen 0.5B como único modelo integrado à aplicação. O modelo maior permanece apenas como alternativa experimental. A análise detalhada encontra-se em [Escolha do modelo](../03_modeling/escolha_modelo.md).

## 7. Teste de indisponibilidade do modelo

Em 25/11/2026, a pasta do modelo foi renomeada temporariamente e a API executada na porta 8001. A consulta à rota GET /ia/status apresentou:

```json
{
  "modelo": "Qwen/Qwen2.5-0.5B-Instruct",
  "dispositivo": "cpu",
  "arquivos_locais": false
}
```

A rota POST /ia/resumo-uf retornou HTTP 503:

```json
{
  "detail": "O modelo local não está disponível no servidor."
}
```

O teste confirmou o tratamento da indisponibilidade na versão testada.

## 8. Avaliação da experiência do usuário

A aplicação reúne funcionalidades em páginas organizadas por finalidade, com seletores, filtros, gráficos, tabelas e métricas. A interface da sumarização identifica o método utilizado e mantém as evidências originais disponíveis.

A manutenção do modelo menor também considera a experiência de uso em CPU, diante do tempo de geração superior observado no modelo maior.

## 9. Relação com o problema de negócio

A aplicação reúne informações quantitativas e textuais sobre acessibilidade urbana, apoiando estudos e discussões de planejamento urbano e mobilidade de pedestres. Está relacionada ao ODS 11 — Cidades e Comunidades Sustentáveis — e à dimensão Social do ESG.

## 10. Limitações identificadas

- Possibilidade de extrapolações e respostas incompletas no modelo utilizado.
- Na versão anterior, verificação por expressões e respostas alternativas genéricas. Na versão 3.3.0, a validação de IDs não garante relevância semântica.
- Ausência de avaliação quantitativa da qualidade e comparação experimental limitada.
- Diferenças metodológicas entre as fontes.

A verificação automática não garante fidelidade semântica. As evidências originais permanecem como principal referência.

## 11. Evidências finais e pendências

Os registros de 06/12/2026 foram publicados no commit `1cc4e37`. O [teste de 22h25](evidencias/teste_api_20261206_222511.json) (5/9) permanece como histórico: as quatro respostas Mobilize utilizaram métodos da implementação anterior. Os dois novos registros correspondem ao fluxo extrativo.

| Verificação | [22h29](evidencias/teste_api_20261206_222916.json) | [22h31](evidencias/teste_api_20261206_223147.json) |
|---|---:|---:|
| Status do modelo | 200 — OK | 200 — OK |
| 27 UFs | 200 — OK | 200 — OK |
| Rampas | 200 — OK | 200 — OK |
| Iluminação | 200 — OK | 200 — OK |
| Obstáculos | 200 — OK | 200 — OK |
| Largura | 200 — OK | 200 — OK |
| Resumo SC | 200 — OK | 200 — OK |
| Categoria inexistente | 404 — OK | 404 — OK |
| Entrada inválida | 422 — OK | 422 — OK |
| Total | 9/9 | 9/9 |

### Avaliação da sumarização

| Categoria | Método nas duas execuções | Avaliação qualitativa | Tempo anterior (s) | 22h29 (s) | 22h31 (s) |
|---|---|---|---:|---:|---:|
| Rampas | Seleção extrativa corrigida | Relevante e literal, menciona rampas de acesso | 22,63 | 11,50 | 8,89 |
| Iluminação | Contingência | Texto original, sem síntese pelo LLM | 15,26 | 8,14 | 3,69 |
| Obstáculos | Seleção extrativa corrigida | Literal; combina lista de critérios e conservação, com relevância parcial | 9,43 | 11,87 | 6,85 |
| Largura | Seleção extrativa corrigida | Literal; inclui critério de largura, mas pouca especificidade | 8,96 | 6,75 | 3,84 |
| Média | — | — | 14,07 | 9,57 | 5,82 |

Seis de oito solicitações (75%) produziram seleção válida após correção e duas (25%) acionaram a contingência. Nenhuma seleção foi aceita na primeira tentativa nesses registros. A literalidade foi verificada pelo script; a relevância foi avaliada qualitativamente pela leitura das respostas. A redução observada de 58,7% entre a execução anterior e a última é exploratória, sem controle das condições de carregamento ou inferência estatística; os tempos incluem o processamento HTTP e possíveis novas tentativas.

Nas duas novas execuções, o resumo estadual repetiu o erro de chamar Santa Catarina de cidade e terminou truncado. Os quatro indicadores estruturados correspondem à base, mas o texto cita apenas três valores completos. O teste técnico verifica presença de texto, UF e modelo, não sua qualidade. O resumo estadual continua sendo uma funcionalidade complementar com necessidade de conferência.

### Situação da aceitação

| Item | Situação comprovada |
|---|---|
| Coleta SIDRA | 27 UFs, sete indicadores, zero divergências; origem API no commit `ce3ca97` |
| Testes HTTP 200, 404 e 422 | 18/18 verificações técnicas nas duas execuções finais |
| Sumarização extrativa | Seis seleções válidas e duas contingências; relevância variável |
| HTTP 503 | Confirmado em versão anterior, conforme seção 7; não repetido nos registros finais |
| Testes unitários locais | Saída da execução final ainda não anexada |
| Caso ESG | Implementação publicada; verificação visual final não registrada |
| Instalação limpa | Ainda não comprovada; seguir o Deployment Report |
| Capturas do layout final | Não apresentadas nesta revisão, apesar da solicitação do professor |

## 12. Conclusão

A reprodução do SIDRA e os testes HTTP finais demonstram a viabilidade técnica dos componentes testados. A escolha do Qwen 0.5B e a seleção extrativa melhoraram o controle de literalidade sem exigir um modelo maior. A relevância e a completude ainda requerem conferência humana. A aplicação é um protótipo acadêmico de apoio à triagem territorial e não substitui diagnóstico técnico. A aceitação da instalação limpa e da interface final permanece condicionada à verificação efetiva, sem antecipar resultados.
