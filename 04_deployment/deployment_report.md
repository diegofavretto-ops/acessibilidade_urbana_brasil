# Deployment Report

## 1. Objetivo

Disponibilizar a aplicação Acessibilidade Urbana no Brasil para instalação e execução local, incluindo dashboard, API, bases e modelo de linguagem.

## 2. Arquitetura de implantação

Streamlit (porta 8501) → FastAPI (porta 8000) → dados do IBGE, Mobilize e Qwen local. O dashboard também lê os CSVs diretamente. `llm_local.py` carrega o modelo e `sumarizacao.py` organiza a seleção extrativa do Mobilize na API 3.3.0.

## 3. Tecnologias utilizadas

Python, Pandas, Streamlit, Requests, BeautifulSoup, FastAPI, Uvicorn, Pydantic, PyTorch, Transformers e Hugging Face Hub.

## 4. Obtenção do projeto

```powershell
git clone https://github.com/diegofavretto-ops/acessibilidade_urbana_brasil.git
cd acessibilidade_urbana_brasil
```

## 5. Configuração do ambiente virtual

No Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Caso a ativação seja impedida, pode-se usar `.\.venv\Scripts\python.exe` no lugar de `python` nos comandos seguintes. Não é necessário alterar permanentemente a política de execução do Windows.

## 6. Download do modelo de linguagem

```powershell
python 03_modeling/baixar_modelo.py
```

O script obtém apenas Qwen/Qwen2.5-0.5B-Instruct em `models/qwen2.5-0.5b-instruct`. Os pesos não estão versionados. O download inicial requer internet; a inferência depois do download é local. Qwen 1.5B não é necessário.

## 7. Teste isolado do modelo

```powershell
python 03_modeling/testar_modelo_local.py
```

Confere o carregamento e a geração no ambiente local.

## 8. Atualização dos dados

Os CSVs necessários já estão versionados. A atualização é opcional para executar a aplicação.

```powershell
python 02_data_acquisition_understanding/coleta_ibge_sidra.py
python 02_data_acquisition_understanding/scraping_mobilize.py
python 02_data_acquisition_understanding/scraping_mobilize_panorama.py
```

O coletor SIDRA gera uma prévia e relatório de diferenças antes de substituir a base. O commit `ce3ca97` registra 27 UFs e zero divergências. Os scripts do Mobilize preservam o snapshot válido em caso de indisponibilidade. A seleção extrativa utiliza textos da base, sem respostas fixas por categoria.

## 9. Inicialização da FastAPI

```powershell
python -m uvicorn api:app
```

API: http://127.0.0.1:8000; documentação: http://127.0.0.1:8000/docs. Manter o terminal aberto.

## 10. Inicialização do Streamlit

Em segundo terminal, na raiz e com ambiente virtual ativado:

```powershell
python -m streamlit run app.py
```

Dashboard: http://localhost:8501.

## 11. Utilização da aplicação

Consultar indicadores e comparações, avaliações e textos do Mobilize, caso de impacto ESG, upload/download e API/LLM. Na página Referências Web, abrir Síntese com IA local, selecionar uma categoria, gerar e conferir evidências e método.

## 12. Tratamento de falhas

Indisponibilidade das fontes, arquivos ausentes, categoria ou UF inexistente, entrada inválida, indisponibilidade do modelo e falhas de comunicação ou timeout. Seleções inválidas geram nova tentativa e, se necessário, contingência com evidências originais. O resumo estadual mantém geração livre.

## 13. Ambiente de desenvolvimento

Ambiente registrado anteriormente: Windows, Python 3.14, PyTorch 2.15.0+cpu, Transformers 5.23.0, Intel Core i7-1260P, aproximadamente 15,6 GB de RAM, CPU. A instalação em outro equipamento ainda deve ser comprovada; versões e desempenho podem variar.

## 14. Versionamento

GitHub contém códigos, dados, relatórios, experimentos, testes e instruções. Não incluir `.venv/`, `models/`, caches, backups nem arquivos auxiliares de atualização.

## 15. Limitações da implantação

A execução local da API 3.3.0 está registrada em dois relatórios com 9/9 verificações técnicas cada. A arquitetura completa já foi executada em versão anterior; a verificação visual da interface final ainda não foi registrada. Não foi comprovada hospedagem pública da versão completa: seria necessário disponibilizar a API e recursos de inferência do Qwen, além do Streamlit. Publicar somente a interface não disponibiliza as funcionalidades de IA. A execução local é a prioridade para correção.

### 15.1 Verificação final da instalação

Os testes HTTP reais de 06/12/2026 estão em [22h29](../05_customer_acceptance/evidencias/teste_api_20261206_222916.json) e [22h31](../05_customer_acceptance/evidencias/teste_api_20261206_223147.json). Ambos passaram 9/9 verificações. Não foram realizados em clone limpo comprovado.

Para simular a correção, encerrar os serviços anteriores e abrir um terminal PowerShell novo, sem o ambiente virtual do projeto original. Clonar em uma pasta inédita, conforme a seção 4. Criar um ambiente virtual novo, instalar os requisitos, verificar as dependências e executar os testes unitários. Utilizar o Python do novo ambiente em cada terminal. Baixar o Qwen pelo script da seção 6; não copiar `models/` ou `.venv/` da instalação original. O download requer internet. As coletas são opcionais, pois os CSVs estão versionados.

```powershell
python -m pip check
python -m unittest discover -s tests -v
python 03_modeling/baixar_modelo.py
python 03_modeling/testar_modelo_local.py
```

Iniciar a API e confirmar `(Invoke-RestMethod http://127.0.0.1:8000/openapi.json).info.version` igual a `3.3.0`. Em outro terminal, iniciar o Streamlit. Em terceiro terminal, executar `python 05_customer_acceptance/testar_api_final.py`. Conferir as páginas, os indicadores, a síntese do Mobilize e o método informado. Registrar versões, commit e resultados reais. O teste de instalação limpa ainda não está comprovado. Capturas finais não foram apresentadas nesta revisão.

## 16. Conclusão

A separação das camadas permite executar e manter o projeto localmente. As instruções disponibilizam os recursos necessários para reproduzir a instalação; a validação final deve ser registrada sem antecipar resultados.
