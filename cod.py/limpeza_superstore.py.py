import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine

# Carrega a configuracao local sem versionar credenciais.
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

required = ("DB_USER", "DB_PASSWORD", "DB_NAME")
missing = [name for name in required if not os.getenv(name)]
if missing:
    raise RuntimeError("Configure as variaveis de ambiente: " + ", ".join(missing))

url = URL.create(
    "mysql+pymysql",
    username=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.environ["DB_NAME"],
)
engine = create_engine(url)

#   importando dados
df = pd.read_sql('SELECT * FROM superstore', engine)
# print('\n', df.head(10))

#   limpeza de dados (datas, nulos, tipos)

#   datas
df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
df['ship_date'] = pd.to_datetime(df['ship_date'], errors='coerce')

#   tipos 
for col in ['sales', 'quantity', 'discount', 'profit']:
    df[col] = pd.to_numeric(df[col], errors='coerce')

#   colunas
df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')

#   nulos
df = df.fillna({
    'postal_code': 0,
    'region': 'Desconhecido',
    'category': 'Desconhecido',
})

#   exportando dados
df.to_sql('superstore', engine, if_exists='replace', index=False)
print('\n', df.head(10))