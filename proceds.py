from sqls import *
import datetime
import pandas as pd
from zoneinfo import ZoneInfo
from conexao import get_connection

def generate_date(date):
    if date is None:
        DAY = datetime.timedelta(days=1)
        local_tz = ZoneInfo('America/Belem')
        now = datetime.datetime.now(local_tz)
        data_inicio = data_fim = (now - DAY).strftime('%d/%m/%Y')
    else:
        data_inicio, data_fim = date, date
    return data_inicio, data_fim

def read_sql(date, sql, sisp):
    conn = get_connection(sisp)
    data_inicio, data_fim = generate_date(date)
    df = pd.read_sql(sql(data_inicio, data_fim), con=conn)
    df = pd.DataFrame(df)
    conn.close()
    return df

def proceds_instaurados(date):
    print(f"{'-='*10}Atualizando procedimentos instaurados na data {generate_date(date)[0]}{'=-'*10}")
    df_sisp1 = read_sql(date, sisp1, 1)
    df_legislacao1 = read_sql(date, legislacao1, 1)
    df_sisp2 = read_sql(date, sisp2, 2)
    df_legislacao2 = read_sql(date, legislacao2, 2)
    df = pd.concat([df_sisp2, df_sisp1], ignore_index=True)
    df_legislacao = pd.concat([df_legislacao2, df_legislacao1], ignore_index=True)
    df = pd.merge(df, df_legislacao, how='left', on=['nro_procedimento'])
    print(df)
    
    engine = get_connection('engine')
    df.to_sql('procedimentos', engine, if_exists='append', index=False)
    print(f"{'-='*10}Atualização concluida com sucesso{'=-'*10}")
        
def proceds_concluidos(date):
    print(f"{'-='*10}Atualizando os procedimentos concluidos na data {generate_date(date)[0]}{'=-'*10}")
    df_sisp1 = read_sql(date, concl1, 1)
    df_legislacao1 = read_sql(date, legislacao_concl1, 1)
    df_sisp2 = read_sql(date, concl2, 2)
    df_legislacao2 = read_sql(date, legislacao_concl2, 2)
    print(df_sisp1, df_legislacao1, df_sisp2, df_legislacao2)
    
    df = pd.concat([df_sisp2, df_sisp1], ignore_index=True)
    df_legislacao = pd.concat([df_legislacao2, df_legislacao1], ignore_index=True)
    df = pd.merge(df, df_legislacao, how='left', on=['nro_procedimento'])
    df['capitulacao'] = df['capitulacao'].str.replace("'", "")
    print(df)
    
    dicio = df[['nro_procedimento', 'capitulacao', 'data_concl_proc']].to_dict('records')
    conn = get_connection('base_deac')
    curs = conn.cursor()
    for i in dicio:
        curs.execute(f"update procedimentos set data_concl_proc = '{i['data_concl_proc']}', sit_proc = 'CONCLUIDO', capitulacao = '{i['capitulacao']}' where nro_procedimento = '{i['nro_procedimento']}'")
        conn.commit()
    curs.close()
    conn.close()
    print(f"{'-='*10}Base de procedimentos atualizada com sucesso{'=-'*10}")