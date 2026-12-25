# ⛽ Monitor de Preços de Combustíveis — ANP

Dashboard interativo para análise dos preços de combustíveis no Brasil, desenvolvido a partir de dados públicos da Agência Nacional do Petróleo, Gás Natural e Biocombustíveis (ANP).

O projeto utiliza Python, Pandas, SQL e PostgreSQL para realizar um processo de ETL, armazenar os dados e disponibilizar análises por meio de um dashboard interativo.

## Principais achados

- Estado com gasolina mais cara e mais barata: [UF] (R$ X) e [UF] (R$ Y), diferença de Z%.
- Em [N] estados o etanol compensa (preço abaixo de 70% do da gasolina).
- [O que os outliers revelam: postos fora do padrão, erros de digitação ou regiões remotas?]

## 🚀 Dashboard online

**[Acessar o Monitor de Preços de Combustíveis](https://fuel-price-api-jwwestdryybjaiucuynz43.streamlit.app/)**

## 🎯 Objetivo do projeto

Explorar dados públicos de preços de combustíveis para identificar diferenças regionais, acompanhar indicadores e analisar o comportamento dos preços.

O projeto foi desenvolvido como parte do meu portfólio prático na área de Dados, com foco em análise, tratamento, armazenamento e visualização de informações.

## 🛠️ Tecnologias utilizadas

- **Python:** linguagem principal do projeto.
- **Pandas:** manipulação e transformação dos dados.
- **SQL:** consultas e análise dos dados.
- **PostgreSQL:** armazenamento relacional.
- **SQLAlchemy:** conexão entre Python e banco de dados.
- **Streamlit:** desenvolvimento do dashboard.
- **Plotly:** visualizações interativas.
- **Docker:** ambiente local do banco de dados.
- **Neon:** hospedagem do PostgreSQL na nuvem.

## 🔄 Pipeline ETL

O projeto implementa um fluxo de ETL (*Extract, Transform, Load*):

1. **Extract:** leitura dos dados públicos disponibilizados pela ANP.
2. **Transform:** limpeza, padronização e validação dos registros utilizando Pandas.
3. **Load:** armazenamento dos dados tratados em um banco PostgreSQL.

### Validação dos dados

A base utilizada possui:

- 51.856 registros de preços.
- 5.618 CNPJs distintos.
- 27 unidades federativas.
- Período analisado: 03/08/2026 a 31/08/2026.

Durante a validação, foram verificados campos obrigatórios, preços inválidos e registros duplicados.

## 📊 Análises disponíveis

O dashboard apresenta:

- Indicadores gerais da base de dados.
- Preço médio por tipo de combustível.
- Comparação regional entre estados.
- Comparação entre etanol e gasolina.
- Evolução dos preços ao longo do período.
- Distribuição dos preços.
- Identificação de possíveis valores atípicos utilizando o método IQR.

## 🗂️ Estrutura do projeto

```text
fuel-price-api/
│
├── app/
│   ├── core/
│   ├── database/
│   ├── models/
│   ├── dashboard.py
│   └── main.py
│
├── etl/
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   └── run.py
│
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## ⚙️ Como executar localmente

### 1. Clone o repositório

```bash
git clone https://github.com/caiogabilan/fuel-price-api.git
```

### 2. Entre na pasta

```bash
cd fuel-price-api
```

### 3. Crie e ative o ambiente virtual

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Instale as dependências

```bash
pip install -r requirements.txt
```

### 5. Configure as variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
DATABASE_URL=sua_string_de_conexao_postgresql
```

Não compartilhe suas credenciais ou envie o arquivo `.env` para o GitHub.

### 6. Inicie o banco de dados

```bash
docker compose up -d
```

### 7. Execute o dashboard

```bash
python -m streamlit run app/dashboard.py
```

## 📚 Fonte dos dados

Os dados utilizados neste projeto são provenientes da **ANP — Agência Nacional do Petróleo, Gás Natural e Biocombustíveis**.

Portal oficial: https://www.gov.br/anp/

## 👨‍💻 Desenvolvido por

**Caio Gabilan Medina**

Estudante de Ciência da Computação, em transição para a área de Dados.

Interesses: Análise de Dados, Business Intelligence, Engenharia de Dados e Inteligência Artificial.

[GitHub](https://github.com/caiogabilan)

---

*Projeto desenvolvido para fins educacionais e de portfólio.*
