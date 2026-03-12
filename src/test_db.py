from db import get_engine
import pandas as pd

engine = get_engine()

df = pd.read_sql("SELECT 1 as test", engine)

print(df)