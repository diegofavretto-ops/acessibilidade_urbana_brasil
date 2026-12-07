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

## 11. Evidências de funcionamento e testes pendentes

Os resultados anteriores permanecem como histórico. A versão atual deve ser testada e registrada sem atribuir aprovação antecipada.

| Teste | Resultado a registrar |
|---|---|
| Coleta SIDRA — 27 UFs e sete indicadores | Registrado na auditoria publicada: 27 UFs e zero diferenças |
| Testes unitários | Registrar saída de `python -m unittest discover -s tests -v` |
| Mobilize: Rampas, Iluminação, Obstáculos, Largura | Registrar método, relevância, literalidade e contexto |
| Resumo estadual | Conferir valores, completude e eventuais extrapolações |
| API: 404, 422, 503 | Registrar testes reais |
| Caso ESG | Conferir comparação, empates e limitações |
| Instalação limpa | Registrar ambiente e execução |
| Layout final | Capturas reais em `evidencias/`, conforme README da pasta |

A integração da versão 3.3.0 foi preparada. Os testes com o Qwen real, a interface e a instalação limpa devem ser registrados após a execução local. A reprodução do SIDRA já consta nos arquivos de auditoria publicados no commit ce3ca97: 27 UFs, zero divergências e origem API.

## 12. Conclusão

Os testes confirmaram a integração técnica entre Streamlit, FastAPI, dados do IBGE, informações coletadas por Web Scraping e o modelo local. A comparação experimental forneceu evidências para manter o Qwen 0.5B, sem incorporar o modelo de 1.5B à aplicação.

A solução apresenta características de protótipo acadêmico funcional, com limitações de qualidade nas sínteses. A revisão final da aplicação e a validação integrada da versão 3.3.0 devem complementar os testes de aceitação.
