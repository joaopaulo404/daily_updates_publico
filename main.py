# -*- coding: utf-8 -*-
import argparse
import datetime
import proceds
import pessoas
import psycopg2 as psql
import shlex
from subprocess import PIPE,Popen
from sqls import *

parser = argparse.ArgumentParser(description="Coleta os dados de procedimento do sisp e envia para a base da deac")

parser.add_argument("--diario", action="store_true",help="Automação para backup diário dos dados da tabela sicadfull e atualização da base dbsiac na segup.")
parser.add_argument("--semanal", action="store_true",help="Automação para backup semanal dos dados da base_deac.")
parser.add_argument("--codec-publico", action="store_true",help="Automação para atualização mensal dos dados do CODEC público.")
parser.add_argument("--proceds", action="store_true",help="Automação para coleta dos dados referentes a procedimentos instaurados e concluidos no SISP e gravação na base da DEAC.")
parser.add_argument("--pessoas", action="store_true",help="Automação para coleta dos dados referentes a pessoas no SISP e gravação na base da DEAC.")
parser.add_argument("--proceds-date",help="Automação para coleta dos dados referentes a procedimentos instaurados e concluidos no SISP e gravação na base da DEAC para o dia informado (data no formato: DD/MM/YYYY).")
parser.add_argument("--pessoas-date",help="Automação para coleta dos dados referentes a pessoas no SISP e gravação na base da DEAC para o dia informado (data no formato: DD/MM/YYYY).")

args = parser.parse_args()

def execute_sql(host,port, user, password,db_name,sql):
  try:
      con = psql.connect(host=host, port=port,user=user,password=password,dbname=db_name)
      cur = con.cursor()
      cur.execute(sql)
      con.commit()
      con.close()
  except Exception as e:  
      print(f"Erro ao executar SQL: {sql}")
      print(f"Detalhes do erro: {e}")
      pass
    
def dump(host_name,database_name,user_name,table_name):
    command = f'pg_dump -h {host_name} -d {database_name} -U {user_name} -p 5432 -t public.{table_name} -w -Fc -f /mnt/hd/backup/{table_name}/{table_name}-{datetime.datetime.now():%d-%m-%Y}.dump'
    p = Popen(command,shell=True,stdin=PIPE,stdout=PIPE,stderr=PIPE, encoding='utf8')
    return p.communicate()
    
def dump_acro(host_name,database_name,user_name):
    command = f'pg_dump -h {host_name} -d {database_name} -U {user_name} -p 5432 -t public.table -t public.table2 -t public."^table*" -w -Fc -f /mnt/hd/backup/acrobot/acrobot-{datetime.datetime.now():%d-%m-%Y}.dump'
    p = Popen(command,shell=True,stdin=PIPE,stdout=PIPE,stderr=PIPE, encoding='utf8')
    return p.communicate()

def base_deac(host_name,database_name,user_name):
    command = f'pg_dump -h {host_name} -d {database_name} -U {user_name} -p 5432  -w -Fc -f /mnt/hd/backup/{database_name}-{datetime.datetime.now():%d-%m-%Y}.dump'
    p = Popen(command,shell=True,stdin=PIPE,stdout=PIPE,stderr=PIPE, encoding='utf8')
    return p.communicate()

def restore_codec(host_name,database_name,user_name,table_name):
    filename = f'/mnt/hd/backup/{table_name}/{table_name}-{datetime.datetime.now():%d-%m-%Y}.dump'
    command = f'pg_restore -h {host_name} -d {database_name} -U {user_name} -w {filename}'
    p = Popen(shlex.split(command), stdout=PIPE, stderr=PIPE, encoding='utf8')
    stdout, stderr = p.communicate()
    if stderr:
        print(f"LOG DE ERRO EM {table_name}: {stderr}")
    return stdout, stderr
    

def dump_procedimentos_unificado(host_name, database_name, user_name):
    filename = f'/mnt/hd/backup/procedimentos/full-{datetime.datetime.now():%d-%m-%Y}.dump'
    command = f'pg_dump -h {host_name} -d {database_name} -U {user_name} -p 5432 -t public.table -t public.table2 -t public.table3 -w -Fc -f {filename}'
    p = Popen(command, shell=True, stdin=PIPE, stdout=PIPE, stderr=PIPE, encoding='utf8')
    return p.communicate()
    
def restore_proceds_unificado(host_name, database_name, user_name):
    path = f'/mnt/hd/backup/procedimentos/full-{datetime.datetime.now():%d-%m-%Y}.dump'
    command = f'pg_restore -h {host_name} -d {database_name} -U {user_name} --clean --if-exists --no-owner --no-privileges --disable-triggers -w {path}'
    p = Popen(shlex.split(command), shell=False, stdin=PIPE, stdout=PIPE, stderr=PIPE, encoding='utf8')
    stdout, stderr = p.communicate()
    if stderr:
        print(f"Status do Restore:\n{stderr}")
    return stdout, stderr
    
if args.diario:
    print(f"{'-='*10}Fazendo backup do sicadfull do dia {datetime.datetime.now():%d-%m-%Y}{'=-'*10}")
    dump('host','database','user','table')
    dump('host','database','user','table')
    print(f"{'-='*10}Iniciando atualização do CODEC-LOCAL{'=-'*10}")
    execute_sql('host','port','user','password','database',derrubar_conexoes())
    execute_sql('host','port','user','password','database',drop_sicadfull())
    restore_codec('host','database','user','database')
    restore_codec('host','database','user','database')
    execute_sql('host','port','user','password','database',att_desap_ajuste())
    execute_sql('host','port','user','password','database',drop_sicadfull())
    restore_codec('host','user','user','database')
    execute_sql('host','port','user','password','database',permission_drco())
    dump_acro('host','database','user')
    execute_sql('host','port','user','password','database',drop_acro())
    restore_codec('host','database','user','database')
    restore_codec('host','database','user','database')
    print(f"{'-='*10}Dados atualizados com sucesso{'=-'*10}")
    
if args.semanal:
    print(f"{'-='*10}Fazendo backup da base_deac do dia {datetime.datetime.now():%d-%m-%Y}{'=-'*10}")
    base_deac('host','database','user')
    print(f"{'-='*10}Backup Finalizado{'=-'*10}")

if args.proceds:
    proceds.proceds_instaurados(None)
    proceds.proceds_concluidos(None)
    print(f"Iniciando Backup Unificado de Procedimentos...")
    dump_procedimentos_unificado('host', 'database', 'user')
    print(f"Limpando tabelas no destino...")
    execute_sql('host', 'port', 'postgres', 'password', 'database', drop_proceds())
    print(f"Restaurando dados unificados...")
    restore_proceds_unificado('host', 'database', 'user')
    print(f"Processo finalizado.")

if args.proceds_date:
    proceds.proceds_instaurados(args.proceds_date)
    proceds.proceds_concluidos(args.proceds_date)
    
if args.codec_publico:
    print(f"{'-='*10}Iniciando atualização do CODEC publico{'=-'*10}")
    execute_sql('host','port','user','password','database',drop_sicadfull())
    restore_codec('host','database','user','table')
    execute_sql('host','port','user','password','database',drop_column_codec())
    execute_sql('host','port','user','password','database',del_consolidado_codec())
    print(f"{'-='*10}Atualização finalizada{'=-'*10}")

if args.pessoas:
    pessoas.update_pessoas(sisp1_pessoas,sisp2_pessoas,'pessoa',None)
    pessoas.update_pessoas(bop_pessoas1,bop_pessoas2,'pessoa_bop',None)
    pessoas.update_pessoas(procedimento_peossoas1,procedimento_peossoas2,'pessoa_procedimento',None)
    pessoas.update_pessoas(documento_pessoas1,documento_pessoas2,'pessoa_documento',None)
    pessoas.update_pessoas(pessoa_endereco1,pessoa_endereco2,'pessoa_endereco',None)
    pessoas.update_pessoas(pessoa_contato1,pessoa_contato2,'pessoa_contato',None)

if args.pessoas_date:
    pessoas.update_pessoas(sisp1_pessoas,sisp2_pessoas,'pessoa',args.pessoas_date)
    pessoas.update_pessoas(bop_pessoas1,bop_pessoas2,'pessoa_bop',args.pessoas_date)
    pessoas.update_pessoas(procedimento_peossoas1,procedimento_peossoas2,'pessoa_procedimento',args.pessoas_date)
    pessoas.update_pessoas(documento_pessoas1,documento_pessoas2,'pessoa_documento',args.pessoas_date)
    pessoas.update_pessoas(pessoa_endereco1,pessoa_endereco2,'pessoa_endereco',args.pessoas_date)
    pessoas.update_pessoas(pessoa_contato1,pessoa_contato2,'pessoa_contato',args.pessoas_date)