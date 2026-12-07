"""Caso de uso ESG: proposta acadêmica de planejamento público para SC."""
import math

import streamlit as st

from comum import carregar_dados_ibge


# Metas ilustrativas de planejamento, não dados do IBGE nem metas oficiais.
# Cada sequência corresponde a 12, 24 e 36 meses de programa.
INDICADORES = [
    {
        "campo": "Calcada_passeio_pct",
        "nome": "Calçadas ou passeios",
        "grupo": "Acessibilidade dos pedestres",
        "metas": (81.0, 84.0, 87.0),
        "prioridade": "Estruturar rotas contínuas",
        "acao": "Implantar e recuperar passeios, conectando moradias, equipamentos públicos e travessias.",
        "medicao": "Metros de passeio implantados ou recuperados e rotas contínuas entregues.",
    },
    {
        "campo": "Calcadas_sem_obstaculos_pct",
        "nome": "Calçadas sem obstáculos",
        "grupo": "Acessibilidade dos pedestres",
        "metas": (38.0, 42.0, 46.0),
        "prioridade": "Remover barreiras",
        "acao": "Desobstruir faixas livres, corrigir pisos, desníveis, degraus e interferências de postes e mobiliário; verificar largura e inclinação.",
        "medicao": "Obstáculos corrigidos e proporção de trechos vistoriados com faixa livre adequada.",
    },
    {
        "campo": "Rampas_pct",
        "nome": "Rampas de acessibilidade",
        "grupo": "Acessibilidade dos pedestres",
        "metas": (30.0, 35.0, 40.0),
        "prioridade": "Qualificar travessias",
        "acao": "Implantar ou adequar rebaixamentos em travessias prioritárias, garantindo conexão com passeios e sinalização acessível.",
        "medicao": "Travessias vistoriadas e rampas implantadas ou adequadas, com verificação técnica.",
    },
    {
        "campo": "Iluminacao_publica_pct",
        "nome": "Iluminação pública",
        "grupo": "Segurança e conforto urbano",
        "metas": (98.5, 99.0, 99.0),
        "prioridade": "Manter e qualificar",
        "acao": "Corrigir falhas e pontos escuros em travessias, passeios e acessos a equipamentos públicos.",
        "medicao": "Pontos de iluminação corrigidos e trechos prioritários vistoriados à noite.",
    },
    {
        "campo": "Arborizacao_com_arvores_pct",
        "nome": "Arborização",
        "grupo": "Segurança e conforto urbano",
        "metas": (44.0, 48.0, 52.0),
        "prioridade": "Ampliar conforto térmico",
        "acao": "Plantar e manter árvores adequadas ao espaço urbano, preservando a faixa livre e evitando conflitos com infraestrutura.",
        "medicao": "Árvores plantadas, sobrevivência das mudas e extensão de rotas qualificadas.",
    },
    {
        "campo": "Ponto_onibus_van_pct",
        "nome": "Pontos de ônibus ou van",
        "grupo": "Mobilidade integrada",
        "metas": (13.0, 15.0, 17.0),
        "prioridade": "Integrar transporte coletivo",
        "acao": "Avaliar demanda e localização de paradas; adequar acessos, áreas de espera e conexões com a rede de passeios.",
        "medicao": "Paradas avaliadas, adequadas e conectadas a rotas acessíveis.",
    },
    {
        "campo": "Via_bicicleta_pct",
        "nome": "Vias para bicicleta",
        "grupo": "Mobilidade integrada",
        "metas": (7.0, 9.0, 12.0),
        "prioridade": "Conectar a mobilidade ativa",
        "acao": "Planejar conexões cicloviárias seguras conforme demanda, evitando conflitos com pedestres e integrando ao transporte coletivo.",
        "medicao": "Quilômetros de infraestrutura cicloviária implantada ou qualificada e conexões entregues.",
    },
]

GRUPOS = [
    "Acessibilidade dos pedestres",
    "Segurança e conforto urbano",
    "Mobilidade integrada",
]
PRAZOS = (12, 24, 36)


def percentual(valor):
    return f"{valor:.1f}%".replace(".", ",")


def pontos_percentuais(valor):
    return f"{valor:+.1f}".replace(".", ",") + " p.p."


def barra(valor, cor):
    # O percentual é validado antes de chegar aqui. As cores são constantes.
    # O número é exibido fora da barra, sem depender da cor para interpretação.
    largura = max(0.0, min(100.0, float(valor)))
    st.markdown(
        f'<div style="height:12px;border-radius:6px;background:rgba(128,128,128,.18);overflow:hidden;">'
        f'<div style="height:100%;width:{largura:.3f}%;background:{cor};border-radius:6px;"></div>'
        '</div>',
        unsafe_allow_html=True,
    )


def denominador(indicador):
    if indicador["campo"] in ("Rampas_pct", "Calcadas_sem_obstaculos_pct"):
        return "Referência: entornos com calçada"
    return "Referência: base de domicílios"


def cartao_diagnostico(indicador, valor):
    with st.container(border=True):
        st.metric(indicador["nome"], percentual(valor))
        barra(valor, "#378C82")
        st.caption(denominador(indicador))


def cartao_meta(indicador, valor, prazo):
    meta = indicador["metas"][PRAZOS.index(prazo)]
    with st.container(border=True):
        st.markdown(f"**{indicador['nome']}**")
        c1, c2 = st.columns(2)
        c1.caption("Referência 2022")
        c1.markdown(f"### {percentual(valor)}")
        c2.caption(f"Meta · {prazo} meses")
        c2.markdown(f"### {percentual(meta)}")
        barra(valor, "#8895A5")
        barra(meta, "#378C82")
        st.caption(f"Variação pretendida: {pontos_percentuais(meta - valor)}")
        st.caption("  ·  ".join(f"{p}m: {percentual(m)}" for p, m in zip(PRAZOS, indicador["metas"])))
        st.markdown(f"**{indicador['prioridade']}**")
        st.write(indicador["acao"])
        with st.expander("Como acompanhar"):
            st.write(indicador["medicao"])
            st.caption(denominador(indicador))


st.title("Santa Catarina | Acessibilidade urbana")
st.caption("Plano de ação proposto · ESG Social · ODS 11 · Meta 11.7")
st.write(
    "Do diagnóstico ao investimento público: identificar barreiras, definir metas, "
    "priorizar rotas e acompanhar as intervenções de acessibilidade e mobilidade urbana."
)

# Utiliza a mesma base versionada das demais páginas do projeto.
df = carregar_dados_ibge()
campos = {"Estado", "Domicilios_base", *(i["campo"] for i in INDICADORES)}
if not campos.issubset(df.columns):
    st.error("A base do IBGE não possui todos os campos necessários ao plano.")
    st.stop()
sc = df.loc[df["Estado"] == "Santa Catarina"]
if len(sc) != 1:
    st.error("A base deve conter exatamente um registro de Santa Catarina.")
    st.stop()
linha = sc.iloc[0]
try:
    valores = {i["campo"]: float(linha[i["campo"]]) for i in INDICADORES}
    domicilios = int(linha["Domicilios_base"])
    if domicilios <= 0 or any(not math.isfinite(v) or not 0 <= v <= 100 for v in valores.values()):
        raise ValueError("Dados fora da faixa válida")
except (ValueError, TypeError, OverflowError):
    st.error("Os dados de Santa Catarina estão incompletos ou inválidos.")
    st.stop()

st.header("1. Diagnóstico de referência")
a, b, c = st.columns(3)
a.metric("Domicílios de referência", f"{domicilios:,}".replace(",", "."))
b.metric("Ano da base", "2022")
c.metric("Indicadores", len(INDICADORES))
st.caption("Fonte: Censo Demográfico 2022. Não representa uma medição atualizada do estado.")

for grupo in GRUPOS:
    st.subheader(grupo)
    itens = [i for i in INDICADORES if i["grupo"] == grupo]
    for coluna, indicador in zip(st.columns(len(itens)), itens):
        with coluna:
            cartao_diagnostico(indicador, valores[indicador["campo"]])

st.divider()
st.header("2. Decisão de investimento")
st.write(
    "Um gestor estadual, em cooperação com os municípios catarinenses, pode utilizar "
    "esses indicadores para estruturar um programa de qualificação de rotas acessíveis "
    "com recursos limitados."
)
with st.container(border=True):
    st.markdown("**Primeira frente — acessibilidade dos pedestres**")
    st.write(
        f"Na referência de 2022, o indicador de rampas era {percentual(valores['Rampas_pct'])} "
        f"e o de calçadas sem obstáculos era {percentual(valores['Calcadas_sem_obstaculos_pct'])}. "
        "A proposta é iniciar os diagnósticos pelas rotas com acesso a escolas, unidades de saúde, "
        "transporte coletivo e serviços públicos, priorizando barreiras que dificultam "
        "o deslocamento de idosos e pessoas com deficiência."
    )
    st.markdown("**Critérios para selecionar as obras**")
    st.write(
        "Demanda de pedestres e usuários vulneráveis; gravidade da barreira; continuidade da rota; "
        "viabilidade técnica, custo e orçamento disponível. A seleção de municípios e trechos "
        "depende de dados locais e vistorias, não somente da média estadual."
    )

st.divider()
st.header("3. Metas e intervenções por indicador")
st.write(
    "Selecione um prazo para visualizar a evolução pretendida, as ações necessárias "
    "e a forma de acompanhamento."
)
prazo = st.radio("Horizonte do programa", PRAZOS, index=2, horizontal=True,
                 format_func=lambda p: f"{p} meses", key="impacto_sc_prazo")
st.caption(
    "Cinza: referência de 2022 | Verde: meta proposta. As barras representam percentuais de 0 a 100, "
    "não avanço de obras executadas. Os prazos começam no início hipotético do programa."
)
for grupo in GRUPOS:
    st.subheader(grupo)
    itens = [i for i in INDICADORES if i["grupo"] == grupo]
    # Duas colunas para que as ações e metas tenham espaço para leitura.
    for inicio in range(0, len(itens), 2):
        bloco = itens[inicio:inicio + 2]
        for coluna, indicador in zip(st.columns(2), bloco):
            with coluna:
                cartao_meta(indicador, valores[indicador["campo"]], prazo)

st.info(
    "As metas são uma proposta acadêmica ilustrativa, não compromissos oficiais, "
    "previsões ou estimativas de viabilidade. Devem ser recalibradas após atualizar "
    "a linha de base e avaliar demanda, capacidade de execução e orçamento."
)

st.divider()
st.header("4. Roteiro de implantação")
ETAPAS = [
    ("0–12 meses", "Diagnosticar e iniciar", "Mapear rotas e barreiras, consultar usuários, "
     "realizar vistorias e iniciar correções urgentes de obstáculos, pisos, rampas e iluminação.",
     "Inventário georreferenciado, carteira de intervenções e orçamento preliminar."),
    ("13–24 meses", "Executar e conectar", "Requalificar passeios e travessias, integrar paradas de ônibus, "
     "implantar arborização e conexões cicloviárias onde os estudos indicarem necessidade.",
     "Primeiras rotas acessíveis entregues e intervenções verificadas tecnicamente."),
    ("25–36 meses", "Ampliar e avaliar", "Expandir as rotas, corrigir pendências, revisar prioridades "
     "e incorporar manutenção e monitoramento ao planejamento municipal.",
     "Balanço de execução, avaliação de resultados e proposta de continuidade."),
]
for coluna, (periodo, titulo, acao, entrega) in zip(st.columns(3), ETAPAS):
    with coluna:
        with st.container(border=True):
            st.caption(periodo)
            st.markdown(f"### {titulo}")
            st.write(acao)
            st.markdown("**Entrega esperada**")
            st.write(entrega)

st.divider()
st.header("5. Monitoramento e responsabilidade")
with st.container(border=True):
    st.markdown("**Gestão e periodicidade**")
    st.write("Estado: coordenação, apoio técnico e acompanhamento. Municípios: diagnóstico local, projetos, "
             "execução, fiscalização e manutenção. Obras, mobilidade, planejamento e assistência social "
             "devem atuar em conjunto, com participação dos usuários.")
    st.write("Acompanhamento trimestral das entregas físicas e revisão anual das prioridades e metas. "
             "Percentuais estaduais somente devem ser atualizados com levantamento de cobertura e "
             "metodologia comparáveis ao IBGE; vistorias municipais não equivalem a nova medição estadual.")
    st.markdown("**Critérios complementares do Mobilize**")
    st.write("As avaliações e os textos do Mobilize ajudam a orientar o checklist local: largura livre, "
             "irregularidades do piso, inclinação, degraus, obstáculos, rampas, iluminação, sinalização "
             "e paisagismo. A fonte não é usada para estimar percentuais estaduais nem como substituto "
             "das normas técnicas aplicáveis.")
    st.markdown("**Indicador transversal de resultado**")
    st.write("Proporção de rotas prioritárias vistoriadas que atendem aos critérios técnicos definidos "
             "pelo município, registrada antes e depois das intervenções. O plano não afirma que obras "
             "foram executadas ou que houve impacto efetivo.")

st.divider()
st.header("6. Impacto social esperado")
c1, c2 = st.columns(2)
with c1:
    with st.container(border=True):
        st.markdown("### ESG · Social")
        st.write("Reduzir barreiras físicas, ampliar autonomia e favorecer o acesso seguro a serviços públicos, "
                 "especialmente para pessoas com deficiência, idosos e outros usuários vulneráveis.")
with c2:
    with st.container(border=True):
        st.markdown("### ODS 11 · Meta 11.7")
        st.write("Contribuir para o acesso universal a espaços públicos seguros, inclusivos, acessíveis e verdes. "
                 "A melhoria das conexões com o transporte coletivo também se relaciona à meta 11.2.")

with st.expander("Metodologia, fontes e limitações"):
    st.write(
        "Dados: Censo 2022, tabela SIDRA 9584, CSV versionado do projeto. Rampas e calçadas sem "
        "obstáculos usam como denominador os entornos com calçada; os outros cinco indicadores usam "
        "a base de domicílios. Não são percentuais de ruas, extensão de rede, quantidade de obras, "
        "certificação de conformidade ou medida oficial de cumprimento da meta 11.7. "
        "Indicadores de transporte são sinais para investigação, não medidas de acesso efetivo, "
        "qualidade ou demanda. Metas com denominadores diferentes não devem ser somadas ou "
        "transformadas em uma nota geral. O caso é uma proposta de uso do dashboard, não impacto realizado."
    )
    st.markdown(
        "[IBGE/SIDRA — tabela 9584](https://sidra.ibge.gov.br/tabela/9584) · "
        "[ONU Brasil — ODS 11](https://brasil.un.org/pt-br/sdgs/11) · "
        "Mobilize Brasil — fontes complementares disponíveis na página Referências Web."
    )
