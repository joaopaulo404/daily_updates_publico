from sqls import *
import pandas as pd
from conexao import get_connection
import proceds 

def proceds_instaurados(date):
    print(f"{'-='*10}Atualizando procedimentos instaurados na data {proceds.generate_date(date)[0]}{'=-'*10}")
    df_sisp1 = proceds.read_sql(date, sisp1, 1)
    df_legislacao1 = proceds.read_sql(date, legislacao1, 1)
    df_sisp2 = proceds.read_sql(date, sisp2, 2)
    df_legislacao2 = proceds.read_sql(date, legislacao2, 2)
    df = pd.concat([df_sisp2, df_sisp1], ignore_index=True)
    df_legislacao = pd.concat([df_legislacao2, df_legislacao1], ignore_index=True)
    df = pd.merge(df, df_legislacao, how='left', on=['nro_procedimento'])
    print(df)
    
    conn = get_connection('base_deac')
    cursor = conn.cursor()
    cursor.execute(create_procedimentos())
    conn.commit()
    
    engine = get_connection('engine')
    df.to_sql('temp_procedimentos', engine, if_exists='append', index=False)
    
    cursor.execute(alter_procedimentos())
    conn.commit()
    cursor.close()
    conn.close()
    print(f"{'-='*10}Atualização concluida com sucesso{'=-'*10}")