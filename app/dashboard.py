import sys
from pathlib import Path

# Identifica a raiz do projeto
ROOT_DIR = Path(__file__).resolve().parents[1]

# Permite importar os módulos da pasta app
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
import pandas as pd
import plotly.express as px

from app.database.connection import engine



st.set_page_config(
    page_title="ANP | Monitor de Combustíveis",
    page_icon="⛽",
    layout="wide"
)


# ==========================================
# CABEÇALHO
# ==========================================

st.title("⛽ Monitor de Preços de Combustíveis")
st.subheader("Análise dos dados da ANP")

st.markdown(
    "Dashboard desenvolvido com Python, SQL e Streamlit "
    "para analisar os preços de combustíveis no Brasil."
)

st.divider()


# ==========================================
# INDICADORES GERAIS
# ==========================================

@st.cache_data(ttl=300)
def get_indicators():

    query = """
        SELECT
            COUNT(*) AS registros,
            COUNT(DISTINCT cnpj) AS postos,
            COUNT(DISTINCT state) AS estados,
            COUNT(DISTINCT (state, city)) AS municipios
        FROM fuel_prices;
    """

    return pd.read_sql(query, engine)


try:
    df = get_indicators()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Registros",
        f"{df['registros'][0]:,}".replace(",", ".")
    )

    col2.metric(
        "Postos identificados",
        f"{df['postos'][0]:,}".replace(",", ".")
    )

    col3.metric(
        "Estados",
        df["estados"][0]
    )

    col4.metric(
        "Municípios",
        df["municipios"][0]
    )

except Exception as error:
    st.error(f"Erro ao consultar o banco de dados: {error}")


# ==========================================
# PREÇO MÉDIO POR COMBUSTÍVEL
# ==========================================

st.divider()

st.subheader("Preço médio por combustível")


@st.cache_data(ttl=300)
def get_average_prices():

    query = """
        SELECT
            fuel_type,
            COUNT(*) AS registros,
            ROUND(AVG(price), 3) AS preco_medio
        FROM fuel_prices
        GROUP BY fuel_type
        ORDER BY preco_medio DESC;
    """

    return pd.read_sql(query, engine)


df_prices = get_average_prices()

fig = px.bar(
    df_prices,
    x="fuel_type",
    y="preco_medio",
    color="fuel_type",
    text="preco_medio",
    labels={
        "fuel_type": "Combustível",
        "preco_medio": "Preço médio (R$)"
    },
    title="Preço médio registrado por combustível"
)

fig.update_traces(
    texttemplate="R$ %{text:.3f}",
    textposition="outside"
)

fig.update_layout(
    showlegend=False,
    yaxis_title="Preço médio (R$)",
    xaxis_title="",
    uniformtext_minsize=10,
    uniformtext_mode="hide"
)

st.plotly_chart(fig, use_container_width=True)


# ==========================================
# ANÁLISE REGIONAL
# ==========================================

st.divider()

st.subheader("Análise regional")


@st.cache_data(ttl=300)
def get_regional_prices(fuel):

    query = """
        SELECT
            state,
            COUNT(*) AS registros,
            COUNT(DISTINCT cnpj) AS postos,
            ROUND(AVG(price), 3) AS preco_medio,
            ROUND(MIN(price), 3) AS menor_preco,
            ROUND(MAX(price), 3) AS maior_preco
        FROM fuel_prices
        WHERE fuel_type = %(fuel)s
        GROUP BY state
        ORDER BY preco_medio DESC;
    """

    return pd.read_sql(
        query,
        engine,
        params={"fuel": fuel}
    )


fuel_options = [
    "ETANOL",
    "GASOLINA",
    "GASOLINA ADITIVADA"
]

selected_fuel = st.selectbox(
    "Selecione o combustível",
    fuel_options
)

df_regional = get_regional_prices(selected_fuel)


# GRÁFICO REGIONAL

fig_regional = px.bar(
    df_regional,
    x="preco_medio",
    y="state",
    orientation="h",
    color="preco_medio",
    text="preco_medio",
    labels={
        "state": "Estado",
        "preco_medio": "Preço médio (R$)"
    },
    title=f"Preço médio de {selected_fuel} por estado"
)

fig_regional.update_traces(
    texttemplate="R$ %{text:.3f}",
    textposition="outside"
)

fig_regional.update_layout(
    xaxis_title="Preço médio (R$)",
    yaxis_title="Estado",
    showlegend=False,
    yaxis={
        "categoryorder": "total ascending"
    }
)

st.plotly_chart(fig_regional, use_container_width=True)


# TABELA REGIONAL

st.subheader("Detalhamento por estado")

st.caption(
    f"Indicadores de {selected_fuel.lower()} "
    "com base nos registros disponíveis na amostra."
)

df_table = df_regional.rename(
    columns={
        "state": "Estado",
        "registros": "Registros",
        "postos": "Postos",
        "preco_medio": "Preço médio",
        "menor_preco": "Menor preço",
        "maior_preco": "Maior preço"
    }
)

st.dataframe(
    df_table,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Estado": st.column_config.TextColumn("Estado"),
        "Registros": st.column_config.NumberColumn(
            "Registros", format="%d"
        ),
        "Postos": st.column_config.NumberColumn(
            "Postos", format="%d"
        ),
        "Preço médio": st.column_config.NumberColumn(
            "Preço médio", format="R$ %.3f"
        ),
        "Menor preço": st.column_config.NumberColumn(
            "Menor preço", format="R$ %.3f"
        ),
        "Maior preço": st.column_config.NumberColumn(
            "Maior preço", format="R$ %.3f"
        )
    }
)


# ==========================================
# ETANOL X GASOLINA
# ==========================================

st.divider()

st.subheader("Etanol x Gasolina")

st.markdown(
    """
    Comparamos o preço médio do etanol com o preço médio
    da gasolina comum em cada estado.

    **Referência tradicional:** índices abaixo de 70%
    podem indicar vantagem econômica para o etanol.
    """
)


@st.cache_data(ttl=300)
def get_ethanol_comparison():

    query = """
        SELECT
            state,

            ROUND(
                AVG(price) FILTER (
                    WHERE fuel_type = 'ETANOL'
                ),
                3
            ) AS preco_etanol,

            ROUND(
                AVG(price) FILTER (
                    WHERE fuel_type = 'GASOLINA'
                ),
                3
            ) AS preco_gasolina,

            COUNT(*) FILTER (
                WHERE fuel_type = 'ETANOL'
            ) AS registros_etanol,

            COUNT(*) FILTER (
                WHERE fuel_type = 'GASOLINA'
            ) AS registros_gasolina

        FROM fuel_prices

        WHERE fuel_type IN ('ETANOL', 'GASOLINA')

        GROUP BY state

        HAVING
            COUNT(*) FILTER (
                WHERE fuel_type = 'ETANOL'
            ) > 0
            AND
            COUNT(*) FILTER (
                WHERE fuel_type = 'GASOLINA'
            ) > 0

        ORDER BY state;
    """

    df = pd.read_sql(query, engine)

    df["indice_etanol"] = (
        df["preco_etanol"] /
        df["preco_gasolina"]
    ) * 100

    df["indice_etanol"] = df["indice_etanol"].round(2)

    df["situacao"] = df["indice_etanol"].apply(
        lambda x: (
            "Possível vantagem para o etanol"
            if x < 70
            else "Gasolina pode ser mais vantajosa"
        )
    )

    return df


df_comparison = get_ethanol_comparison()


# INDICADORES DA COMPARAÇÃO

col1, col2 = st.columns(2)

estados_etanol = (
    df_comparison["indice_etanol"] < 70
).sum()

estados_analisados = len(df_comparison)

col1.metric(
    "Estados com índice abaixo de 70%",
    int(estados_etanol)
)

col2.metric(
    "Estados analisados",
    estados_analisados
)


# GRÁFICO DA COMPARAÇÃO

fig_comparison = px.bar(
    df_comparison.sort_values("indice_etanol"),
    x="indice_etanol",
    y="state",
    orientation="h",
    color="situacao",
    text="indice_etanol",
    labels={
        "state": "Estado",
        "indice_etanol": "Índice do etanol (%)",
        "situacao": "Interpretação"
    },
    title="Relação entre preço do etanol e gasolina por estado",
    color_discrete_map={
        "Possível vantagem para o etanol": "#16A34A",
        "Gasolina pode ser mais vantajosa": "#DC6B35"
    }
)

fig_comparison.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside"
)

fig_comparison.add_vline(
    x=70,
    line_dash="dash",
    line_width=2,
    annotation_text="Referência de 70%",
    annotation_position="top"
)

fig_comparison.update_layout(
    xaxis_title="Índice do etanol (%)",
    yaxis_title="Estado",
    legend_title="Interpretação",
    uniformtext_minsize=10,
    uniformtext_mode="hide"
)

st.plotly_chart(fig_comparison, use_container_width=True)


# TABELA DA COMPARAÇÃO

st.subheader("Detalhamento: etanol x gasolina")

df_comparison_table = df_comparison.rename(
    columns={
        "state": "Estado",
        "preco_etanol": "Preço médio etanol",
        "preco_gasolina": "Preço médio gasolina",
        "indice_etanol": "Índice (%)",
        "registros_etanol": "Registros etanol",
        "registros_gasolina": "Registros gasolina",
        "situacao": "Interpretação"
    }
)

st.dataframe(
    df_comparison_table[
        [
            "Estado",
            "Preço médio etanol",
            "Preço médio gasolina",
            "Índice (%)",
            "Registros etanol",
            "Registros gasolina",
            "Interpretação"
        ]
    ],
    use_container_width=True,
    hide_index=True,
    column_config={
        "Preço médio etanol": st.column_config.NumberColumn(
            "Preço médio etanol",
            format="R$ %.3f"
        ),
        "Preço médio gasolina": st.column_config.NumberColumn(
            "Preço médio gasolina",
            format="R$ %.3f"
        ),
        "Índice (%)": st.column_config.NumberColumn(
            "Índice (%)",
            format="%.2f%%"
        )
    }
)


# ==========================================
# EVOLUÇÃO TEMPORAL DOS PREÇOS
# ==========================================

st.divider()

st.subheader("Evolução temporal dos preços")

st.markdown(
    """
    Acompanhe a evolução dos preços médios ao longo das
    datas de coleta da ANP, filtrando por combustível e estado.
    """
)


# ESTADOS DISPONÍVEIS

@st.cache_data(ttl=300)
def get_available_states():

    query = """
        SELECT DISTINCT state
        FROM fuel_prices
        ORDER BY state;
    """

    df = pd.read_sql(query, engine)

    return df["state"].tolist()


# DADOS HISTÓRICOS

@st.cache_data(ttl=300)
def get_price_history(fuel, state):

    query = """
        SELECT
            collection_date,
            ROUND(AVG(price), 3) AS preco_medio,
            COUNT(*) AS registros,
            COUNT(DISTINCT cnpj) AS postos
        FROM fuel_prices
        WHERE
            fuel_type = %(fuel)s
            AND state = %(state)s
        GROUP BY collection_date
        ORDER BY collection_date;
    """

    df = pd.read_sql(
        query,
        engine,
        params={
            "fuel": fuel,
            "state": state
        }
    )

    df["collection_date"] = pd.to_datetime(
        df["collection_date"]
    )

    return df


# FILTROS

col1, col2 = st.columns(2)

with col1:
    selected_history_fuel = st.selectbox(
        "Combustível para evolução temporal",
        fuel_options,
        key="history_fuel"
    )

with col2:
    available_states = get_available_states()

    selected_state = st.selectbox(
        "Estado para evolução temporal",
        available_states,
        key="history_state"
    )


# CONSULTA DOS DADOS

df_history = get_price_history(
    selected_history_fuel,
    selected_state
)


if not df_history.empty:

    # INDICADORES DE EVOLUÇÃO

    first_price = df_history.iloc[0]["preco_medio"]
    last_price = df_history.iloc[-1]["preco_medio"]

    price_change = last_price - first_price

    if first_price != 0:
        percentage_change = (
            price_change / first_price
        ) * 100
    else:
        percentage_change = 0

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Primeiro preço médio",
        f"R$ {first_price:.3f}"
    )

    col2.metric(
        "Último preço médio",
        f"R$ {last_price:.3f}"
    )

    col3.metric(
        "Variação no período",
        f"{percentage_change:+.2f}%",
        delta=f"R$ {price_change:+.3f}"
    )


    # GRÁFICO DE EVOLUÇÃO

    fig_history = px.line(
        df_history,
        x="collection_date",
        y="preco_medio",
        markers=True,
        labels={
            "collection_date": "Data da coleta",
            "preco_medio": "Preço médio (R$)"
        },
        title=(
            f"Evolução do preço de {selected_history_fuel} "
            f"em {selected_state}"
        )
    )

    fig_history.update_traces(
        hovertemplate=(
            "Data: %{x|%d/%m/%Y}<br>"
            "Preço médio: R$ %{y:.3f}"
            "<extra></extra>"
        )
    )

    fig_history.update_layout(
        xaxis_title="Data da coleta",
        yaxis_title="Preço médio (R$)",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig_history,
        use_container_width=True
    )


    # TABELA HISTÓRICA

    st.subheader("Dados históricos por data")

    df_history_table = df_history.rename(
        columns={
            "collection_date": "Data",
            "preco_medio": "Preço médio",
            "registros": "Registros",
            "postos": "Postos"
        }
    )

    st.dataframe(
        df_history_table,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Data": st.column_config.DateColumn(
                "Data",
                format="DD/MM/YYYY"
            ),
            "Preço médio": st.column_config.NumberColumn(
                "Preço médio",
                format="R$ %.3f"
            ),
            "Registros": st.column_config.NumberColumn(
                "Registros",
                format="%d"
            ),
            "Postos": st.column_config.NumberColumn(
                "Postos",
                format="%d"
            )
        }
    )

else:

    st.warning(
        "Não foram encontrados dados históricos "
        "para os filtros selecionados."
    )

# ==========================================
# DISPERSÃO E ANOMALIAS
# ==========================================

st.divider()

st.subheader("Dispersão de preços e possíveis anomalias")

st.markdown(
    """
    Esta análise utiliza o método IQR (Intervalo Interquartil)
    para identificar preços que se afastam significativamente
    da distribuição observada.
    
    Valores identificados são possíveis anomalias estatísticas,
    não necessariamente erros nos dados.
    """
)


# CONSULTA DOS PREÇOS

@st.cache_data(ttl=300)
def get_price_distribution(fuel):

    query = """
        SELECT
            state,
            city,
            station_name,
            cnpj,
            collection_date,
            price
        FROM fuel_prices
        WHERE fuel_type = %(fuel)s
        ORDER BY price;
    """

    return pd.read_sql(
        query,
        engine,
        params={"fuel": fuel}
    )


# FILTRO DE COMBUSTÍVEL

selected_anomaly_fuel = st.selectbox(
    "Selecione o combustível para análise de anomalias",
    fuel_options,
    key="anomaly_fuel"
)


df_distribution = get_price_distribution(
    selected_anomaly_fuel
)


if not df_distribution.empty:

    # ======================================
    # CÁLCULO DO IQR
    # ======================================

    q1 = df_distribution["price"].quantile(0.25)
    q3 = df_distribution["price"].quantile(0.75)

    iqr = q3 - q1

    lower_limit = q1 - (1.5 * iqr)
    upper_limit = q3 + (1.5 * iqr)

    df_distribution["possivel_outlier"] = (
        (df_distribution["price"] < lower_limit) |
        (df_distribution["price"] > upper_limit)
    )

    df_outliers = df_distribution[
        df_distribution["possivel_outlier"]
    ].copy()

    total_records = len(df_distribution)
    total_outliers = len(df_outliers)

    outlier_percentage = (
        total_outliers / total_records
    ) * 100


    # ======================================
    # INDICADORES ESTATÍSTICOS
    # ======================================

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Registros analisados",
        f"{total_records:,}".replace(",", ".")
    )

    col2.metric(
        "Possíveis outliers",
        f"{total_outliers:,}".replace(",", ".")
    )

    col3.metric(
        "Percentual de outliers",
        f"{outlier_percentage:.2f}%"
    )

    col4.metric(
        "Intervalo interquartil",
        f"R$ {iqr:.3f}"
    )


    # ======================================
    # LIMITES ESTATÍSTICOS
    # ======================================

    st.markdown("**Limites identificados pelo método IQR**")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Primeiro quartil (Q1)",
        f"R$ {q1:.3f}"
    )

    col2.metric(
        "Limite inferior",
        f"R$ {lower_limit:.3f}"
    )

    col3.metric(
        "Limite superior",
        f"R$ {upper_limit:.3f}"
    )


    # ======================================
    # BOXPLOT
    # ======================================

    fig_box = px.box(
        df_distribution,
        y="price",
        points="outliers",
        labels={
            "price": "Preço por litro (R$)"
        },
        title=f"Distribuição dos preços de {selected_anomaly_fuel}"
    )

    fig_box.update_layout(
        yaxis_title="Preço por litro (R$)",
        xaxis_title="",
        showlegend=False
    )

    st.plotly_chart(
        fig_box,
        use_container_width=True
    )


    # ======================================
    # TABELA DE POSSÍVEIS OUTLIERS
    # ======================================

    st.subheader("Registros identificados para investigação")

    if not df_outliers.empty:

        df_outliers = df_outliers.sort_values(
            by="price",
            ascending=False
        )

        df_outliers_table = df_outliers.rename(
            columns={
                "state": "Estado",
                "city": "Município",
                "station_name": "Posto",
                "cnpj": "CNPJ",
                "collection_date": "Data da coleta",
                "price": "Preço"
            }
        )

        st.caption(
            f"Foram encontrados {total_outliers} possíveis outliers. "
            "A tabela exibe os 100 registros de maior preço entre eles."
        )

        st.dataframe(
            df_outliers_table[
                [
                    "Estado",
                    "Município",
                    "Posto",
                    "CNPJ",
                    "Data da coleta",
                    "Preço"
                ]
            ].head(100),
            use_container_width=True,
            hide_index=True,
            column_config={
                "Preço": st.column_config.NumberColumn(
                    "Preço",
                    format="R$ %.3f"
                ),
                "Data da coleta": st.column_config.DateColumn(
                    "Data da coleta",
                    format="DD/MM/YYYY"
                )
            }
        )

    else:

        st.success(
            "Nenhum possível outlier foi identificado "
            "pelo método IQR."
        )

else:

    st.warning(
        "Não foram encontrados registros para esse combustível."
    )


# ==========================================
# RODAPÉ
# ==========================================

st.divider()

st.caption(
    "Fonte: ANP | Banco de dados PostgreSQL"
)