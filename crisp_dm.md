# CRISP-DM — Acessibilidade Urbana no Brasil

O projeto utiliza a estrutura de pastas TDSP e relaciona seus artefatos às seis fases do CRISP-DM. Não foi desenvolvido um modelo preditivo: a modelagem combina análise exploratória e inferência com LLM.

| Fase CRISP-DM | Trabalho realizado / artefato verificável | Critério de conclusão |
|---|---|---|
| Entendimento do negócio | [Project Charter](01_business_understanding/project_charter.md) e [caso ESG](01_business_understanding/impacto_esg_ods.md) | Problema, usuários, objetivo, ação e meta 11.7 |
| Entendimento dos dados | [Data Summary Report](02_data_acquisition_understanding/data_summary_report.md), SIDRA 9584 e Mobilize | Conhecer unidade, abrangência, limitações e qualidade |
| Preparação dos dados | Scripts `scraping_mobilize.py`, `scraping_mobilize_panorama.py`, `coleta_ibge_sidra.py` e CSVs | 27 UFs, sete indicadores, comparação com snapshot existente |
| Modelagem | [Modeling Report](03_modeling/modeling_report.md), [escolha do modelo](03_modeling/escolha_modelo.md), [engenharia de prompt](03_modeling/prompt_engineering.md), `llm_local.py`, `sumarizacao.py` | Qwen 0.5B; seleção extrativa no Mobilize; resultados comparativos exploratórios |
| Avaliação | [Acceptance Report](05_customer_acceptance/acceptance_report.md), testes automatizados e evidências | Conferir valores, relevância, erros HTTP, execução real e layout; registrar pendências |
| Implantação | [Deployment Report](04_deployment/deployment_report.md), [README](README.md), `requirements.txt`, `app.py`, `api.py` | Execução local a partir de clone limpo; avaliar acesso online |

O ciclo é iterativo: os testes dos modelos levaram à revisão da engenharia de prompt. A coleta SIDRA reproduziu 27 UFs e sete indicadores sem divergências (commit `ce3ca97`). A API 3.3.0 passou 9/9 verificações em cada uma de duas execuções (commit `1cc4e37`), com seis seleções extrativas corrigidas e duas contingências em oito solicitações Mobilize. Os resultados e a avaliação qualitativa estão no [relatório de aceitação](05_customer_acceptance/acceptance_report.md). As fases de entendimento, preparação, modelagem e avaliação técnica têm artefatos publicados. A implantação local possui instruções e evidências HTTP, mas ainda requer comprovação em clone limpo. A interface final não possui novas capturas apresentadas nesta revisão; elas foram solicitadas pelo professor. O caso ESG representa uma proposta de decisão, não impacto social já medido.

Os cinco artefatos principais TDSP permanecem nas pastas 01 a 05. Este documento faz a correspondência entre os processos, sem substituir eventuais modelos de artefato adicionais solicitados em aulas anteriores.
