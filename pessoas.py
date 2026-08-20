from tqdm import tqdm
import pandas as pd
import sqls
import proceds
from conexao import get_connection

def popula_pessoas(sisp1, sisp2, tabela, date):
    df_sisp1 = proceds.read_sql(date, sisp1, 1)
    df_sisp2 = proceds.read_sql(date, sisp2, 2)
    df = pd.concat([df_sisp2, df_sisp1], ignore_index=True)
    
    engine = get_connection('engine')
    df.to_sql(tabela, engine, if_exists='append', index=False)

def update_pessoas(sisp1, sisp2, tabela, date):
    print(f"{'-='*10}Atualizando base de pessoas da data {proceds.generate_date(date)[0]}{'=-'*10}")
    df_sisp1 = proceds.read_sql(date, sisp1, 1)
    df_sisp2 = proceds.read_sql(date, sisp2, 2)
    df = pd.concat([df_sisp2, df_sisp1], ignore_index=True)
    df.replace({pd.NA: None}, inplace=True)
    dicio = df.to_dict('records')
    
    print(f'Atualizando a tabela {tabela}')
    for i in tqdm(dicio, desc='inserindo'):
        conn = get_connection('base_deac')
        curs = conn.cursor()
        try:
            curs.execute(sqls.insert_pessoa(row=i, tabela=tabela))
        except:
            conn.rollback()
            curs.execute(sqls.update_pessoa(row=i, tabela=tabela))
        conn.commit()
        curs.close()
        conn.close()
    print(f"{'-='*10}Atualização concluida{'=-'*10}")