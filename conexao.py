import oracledb
import psycopg2
from sqlalchemy import create_engine

def get_connection(target):
    PG_CONFIG = {
        "host": "host",
        "port": "5432",
        "database": "database",
        "user": "user",
        "password": "password"
    }

    if target in ('base_deac', 'postgres'):
        return psycopg2.connect(**PG_CONFIG)
    
    elif target == 'engine':
        return create_engine(f"postgresql://{PG_CONFIG['user']}:{PG_CONFIG['password']}@{PG_CONFIG['host']}:{PG_CONFIG['port']}/{PG_CONFIG['database']}")
    
    else:
        # Configuração Oracle (SISP 1 ou 2)
        ORACLE_LIB = "/home/deac/.oracle/instantclient_21_12"
        ORACLE_LIB_WINDOWS = "instantclient_23_0"
        try:
            oracledb.init_oracle_client(lib_dir=ORACLE_LIB)
        except:
            try:
                oracledb.init_oracle_client(lib_dir=ORACLE_LIB_WINDOWS)
            except:
                pass

        if target == 1:
            user, password, dsn = 'user', 'password', 'host:port/service'
        else:
            user, password, dsn = 'user', 'password', 'host:port/service'

        conn = oracledb.connect(user=user, password=password, dsn=dsn)
        try:
            cur = conn.cursor()
            cur.execute("ALTER SESSION SET CURRENT_SCHEMA = SEGUP")
            cur.close()
        except:
            pass
        return conn