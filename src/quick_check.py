import pandas as pd
df = pd.read_csv("data/raw/creditos_clientes.csv")

print(df.head())
print(df.info())
print(df.isnull().sum())