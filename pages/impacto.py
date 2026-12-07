
import streamlit as st

from comum import carregar_dados_ibge


def percentual(valor):
    return f"{valor:.1f}%".replace(".", ",")


st.title("Impacto social e prioridades de acessibilidade")

st.caption(
    "Censo 2022 | Pilar Social do ESG | ODS 11 — Meta 11.7"
)


# =====================================================
# 1. CASO DE USO
# =====================================================

st.write(
    "Um gestor público com recursos limitados pode utilizar "
    "o indicador de rampas para identificar territórios que "
    "necessitam de investigação e orientar o planejamento "
    "de futuras intervenções de acessibilidade."
)


# =====================================================
# 2. SELEÇÃO DA REGIÃO
# =====================================================

df = carregar_dados_ibge()

regioes = ["Todas"] + sorted(
    df["Regiao"].dropna().unique().tolist()
)

regiao = st.selectbox(
    "Região para análise",
    regioes,
    index=regioes.index("Sul") if "Sul" in regioes else 0,
)

recorte = (
    df if regiao == "Todas"
    else df[df["Regiao"] == regiao]
)

ranking = (
    recorte
    .dropna(subset=["Rampas_pct"])
    .sort_values(["Rampas_pct", "Estado"])
)

if ranking.empty:
    st.info("Não há dados válidos de rampas neste recorte.")
    st.stop()


# =====================================================
# 3. INDICADORES E COMPARAÇÃO TERRITORIAL
# =====================================================

st.subheader("Comparação dos percentuais de rampas")

estados = ranking["Estado"].tolist()

uf = st.selectbox(
    "Unidade da Federação para o caso prático",
    estados,
    index=(
        estados.index("Santa Catarina")
        if "Santa Catarina" in estados
        else 0
    ),
)

linha = ranking.loc[
    ranking["Estado"] == uf
].iloc[0]

referencia = ranking["Rampas_pct"].max()

diferenca = referencia - linha["Rampas_pct"]

col1, col2, col3 = st.columns(3)

col1.metric(
    "Rampas em " + uf,
    percentual(linha["Rampas_pct"]),
)

col2.metric(
    "Maior percentual do recorte",
    percentual(referencia),
)

col3.metric(
    "Diferença",
    f"{diferenca:.1f}".replace(".", ",") + " p.p.",
)


# Gráfico comparativo

grafico = ranking[
    ["Estado", "Rampas_pct"]
].rename(
    columns={"Rampas_pct": "Rampas (%)"}
)

st.bar_chart(
    grafico,
    x="Estado",
    y="Rampas (%)",
    horizontal=True,
    sort="Rampas (%)",
    height=350,
)


# Tabela de dados

with st.expander("Consultar os dados da comparação"):

    tabela = ranking[
        [
            "Estado",
            "Calcada_passeio_pct",
            "Rampas_pct",
        ]
    ].rename(
        columns={
            "Calcada_passeio_pct": "Calçadas (%)",
            "Rampas_pct": "Rampas (%)",
        }
    )

    st.dataframe(
        tabela,
        hide_index=True,
        use_container_width=True,
    )


# =====================================================
# 4. APLICAÇÃO À TOMADA DE DECISÃO
# =====================================================

st.divider()

st.subheader(
    "Caso prático: planejamento de obras públicas"
)

menor = ranking["Rampas_pct"].min()

territorios = ", ".join(
    ranking.loc[
        ranking["Rampas_pct"] == menor,
        "Estado",
    ]
)

st.write(
    f"Neste recorte, o menor percentual de rampas "
    f"é {percentual(menor)}, observado em: {territorios}. "
    "Esse resultado serve como sinal inicial para "
    "aprofundar a investigação, sem estabelecer "
    "prioridade automática."
)

st.markdown(
    f"**Decisão proposta:** analisar {uf} e solicitar "
    "dados municipais e vistorias das rotas de pedestres "
    "próximas a escolas, unidades de saúde e pontos de "
    "transporte coletivo. Após avaliar barreiras, demanda, "
    "custos e condições técnicas, priorizar a implantação "
    "ou adequação de rampas."
)

st.markdown(
    "**Acompanhamento:** registrar travessias vistoriadas, "
    "rampas adequadas implantadas e rotas acessíveis "
    "entregues, utilizando dados locais comparáveis para "
    "avaliar a evolução das intervenções."
)


# =====================================================
# 5. RELAÇÃO COM ESG E ODS
# =====================================================

st.divider()

st.subheader("Contribuição para o ESG e o ODS 11")

st.write(
    "A proposta está relacionada ao pilar Social do ESG "
    "e à meta 11.7 do ODS 11, que busca ampliar o acesso "
    "universal a espaços públicos seguros, inclusivos, "
    "acessíveis e verdes."
)

st.write(
    "O impacto esperado é apoiar a redução de barreiras "
    "à mobilidade de pedestres, especialmente de pessoas "
    "idosas e pessoas com deficiência."
)


# =====================================================
# 6. LIMITAÇÕES E FONTES
# =====================================================

st.caption(
    "Os percentuais de rampas da base têm como referência "
    "os entornos com calçada. Não representam percentuais "
    "de ruas, quantidade de rampas ou uma medida oficial "
    "de cumprimento da meta 11.7. O dashboard apoia a "
    "triagem territorial e não substitui diagnósticos "
    "técnicos locais. O caso é uma proposta de uso, não "
    "uma comprovação de impacto realizado."
)

st.markdown(
    "Fontes: "
    "[IBGE/SIDRA — tabela 9584]"
    "(https://sidra.ibge.gov.br/tabela/9584)"
    " | "
    "[ONU Brasil — ODS 11]"
    "(https://brasil.un.org/pt-br/sdgs/11)."
)
