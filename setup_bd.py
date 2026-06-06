"""
Script para configurar automáticamente PostgreSQL
Ejecutar: python setup_db.py
"""

import psycopg2
from psycopg2 import OperationalError
import getpass

def setup_postgresql():
    print("\n" + "="*50)
    print("CONFIGURACIÓN DE POSTGRESQL")
    print("="*50)
    
    # Datos de conexión
    host = input("Host de PostgreSQL [localhost]: ") or "localhost"
    port = input("Puerto de PostgreSQL [5432]: ") or "5432"
    user = input("Usuario de PostgreSQL [postgres]: ") or "postgres"
    password = getpass.getpass("Contraseña de PostgreSQL: ")
    db_name = input("Nombre de la base de datos a crear [estudiantes_db]: ") or "estudiantes_db"
    
    try:
        # Conectar a PostgreSQL (base de datos por defecto 'postgres')
        print("\n🔌 Conectando a PostgreSQL...")
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database='postgres'
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Verificar si la base de datos existe
        cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'")
        exists = cursor.fetchone()
        
        if not exists:
            # Crear la base de datos
            print(f"📁 Creando base de datos '{db_name}'...")
            cursor.execute(f"CREATE DATABASE {db_name}")
            print(f"✅ Base de datos '{db_name}' creada exitosamente")
        else:
            print(f"ℹ️ La base de datos '{db_name}' ya existe")
        
        # Conectar a la nueva base de datos
        cursor.close()
        conn.close()
        
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db_name
        )
        cursor = conn.cursor()
        
        # Crear la tabla
        print("📝 Creando tabla 'estudiantes'...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS estudiantes (
                id SERIAL PRIMARY KEY,
                documento VARCHAR(20) UNIQUE NOT NULL,
                nombre VARCHAR(100) NOT NULL,
                correo VARCHAR(100) NOT NULL,
                programa VARCHAR(100) NOT NULL,
                ficha VARCHAR(20) NOT NULL
            )
        """)
        conn.commit()
        print("✅ Tabla 'estudiantes' creada exitosamente")
        
        # Mostrar información de conexión para app.py
        print("\n" + "="*50)
        print("✅ CONFIGURACIÓN COMPLETADA EXITOSAMENTE")
        print("="*50)
        print("\nCOPIA ESTOS VALORES EN TU app.py:\n")
        print(f"DB_USERNAME = '{user}'")
        print(f"DB_PASSWORD = '{password}'")
        print(f"DB_HOST = '{host}'")
        print(f"DB_PORT = '{port}'")
        print(f"DB_NAME = '{db_name}'")
        print("\n" + "="*50)
        
        cursor.close()
        conn.close()
        
    except OperationalError as e:
        print(f"\n❌ Error de conexión: {e}")
        print("\nPOSIBLES SOLUCIONES:")
        print("1. Verifica que PostgreSQL esté instalado")
        print("2. Inicia el servicio de PostgreSQL")
        print("   - Windows: 'net start postgresql' o desde servicios")
        print("   - Linux: 'sudo service postgresql start'")
        print("   - Mac: 'brew services start postgresql'")
        print("3. Verifica el usuario y contraseña")
        print("4. Asegúrate que PostgreSQL escuche en el puerto correcto")
        
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")

if __name__ == '__main__':
    setup_postgresql()