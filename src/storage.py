import sqlite3
from config import DATABASE

def save_table(df, table):
    if table not in {'transactions','customers','churn_predictions'}: raise ValueError('Unsupported table')
    DATABASE.parent.mkdir(exist_ok=True,parents=True)
    with sqlite3.connect(DATABASE) as conn: df.to_sql(table,conn,if_exists='replace',index=False,chunksize=5000)
