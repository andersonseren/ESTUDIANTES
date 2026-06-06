from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import SQLAlchemyError, OperationalError
import re
import os
from urllib.parse import quote_plus

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET', 'clave_secreta_para_sesiones')

# Configuración de base de datos
# Puede provenir de la variable de entorno DATABASE_URL (por ejemplo en Heroku)
env_database_url = os.environ.get('DATABASE_URL')

# Valores por defecto para PostgreSQL (solo si no hay DATABASE_URL)
DB_USERNAME = os.environ.get('DB_USERNAME', 'postgres')
DB_PASSWORD = os.environ.get('DB_PASSWORD', 'tu_contraseña')
DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_PORT = os.environ.get('DB_PORT', '5432')
DB_NAME = os.environ.get('DB_NAME', 'estudiantes_db')

# Construir URL de PostgreSQL si no se pasa DATABASE_URL
if env_database_url:
    DATABASE_URL = env_database_url
else:
    encoded_password = quote_plus(DB_PASSWORD)
    # Si no se ha cambiado la contraseña por defecto, no asumas Postgres; usar SQLite
    if DB_PASSWORD == 'tu_contraseña' and DB_USERNAME == 'postgres' and DB_HOST == 'localhost':
        DATABASE_URL = None
    else:
        DATABASE_URL = f'postgresql://{DB_USERNAME}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}'

# Fallback a SQLite si no hay configuración de PostgreSQL
if not DATABASE_URL:
    # Asegurar carpeta instance
    try:
        os.makedirs(os.path.join(app.root_path, 'instance'), exist_ok=True)
    except Exception:
        pass
    DATABASE_URL = f'sqlite:///{os.path.join(app.root_path, "instance", "app.db")}'

app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_pre_ping': True,
}

db = SQLAlchemy(app)

# Modelo de Estudiante
class Estudiante(db.Model):
    __tablename__ = 'estudiantes'
    
    id = db.Column(db.Integer, primary_key=True)
    documento = db.Column(db.String(20), unique=True, nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    correo = db.Column(db.String(100), nullable=False)
    programa = db.Column(db.String(100), nullable=False)
    ficha = db.Column(db.String(20), nullable=False)
    
    def __repr__(self):
        return f'<Estudiante {self.nombre}>'

# Funciones de validación
def validar_documento(doc):
    return len(doc) >= 6 and doc.isdigit()

def validar_nombre(nombre):
    return len(nombre) >= 3 and all(c.isalpha() or c.isspace() for c in nombre)

def validar_correo(correo):
    patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(patron, correo) is not None

def validar_programa(programa):
    return len(programa) >= 3

def validar_ficha(ficha):
    return len(ficha) >= 4 and ficha.isdigit()

# Ruta principal
@app.route('/')
def index():
    return render_template('index.html')

# Ruta para registrar estudiantes
@app.route('/registrar', methods=['GET', 'POST'])
def registrar():
    if request.method == 'POST':
        try:
            # Obtener datos del formulario
            documento = request.form['documento'].strip()
            nombre = request.form['nombre'].strip().title()
            correo = request.form['correo'].strip().lower()
            programa = request.form['programa'].strip().title()
            ficha = request.form['ficha'].strip()
            
            # Validaciones
            errores = []
            
            if not validar_documento(documento):
                errores.append("El documento debe tener al menos 6 dígitos numéricos.")
            
            if not validar_nombre(nombre):
                errores.append("El nombre debe tener al menos 3 caracteres y solo contener letras.")
            
            if not validar_correo(correo):
                errores.append("El correo electrónico no tiene un formato válido.")
            
            if not validar_programa(programa):
                errores.append("El programa de formación debe tener al menos 3 caracteres.")
            
            if not validar_ficha(ficha):
                errores.append("La ficha debe tener al menos 4 dígitos numéricos.")
            
            # Verificar si ya existe un estudiante con el mismo documento
            if not errores:
                try:
                    existe = Estudiante.query.filter_by(documento=documento).first()
                    if existe:
                        errores.append(f"Ya existe un estudiante con el documento {documento}")
                except OperationalError as e:
                    flash("Error de conexión con la base de datos. Por favor, verifique que PostgreSQL esté ejecutándose.", 'error')
                    return render_template('registro.html')
            
            # Si hay errores, mostrarlos
            if errores:
                for error in errores:
                    flash(error, 'error')
                return render_template('registro.html')
            
            # Crear nuevo estudiante
            nuevo_estudiante = Estudiante(
                documento=documento,
                nombre=nombre,
                correo=correo,
                programa=programa,
                ficha=ficha
            )
            
            db.session.add(nuevo_estudiante)
            db.session.commit()
            
            flash(f"¡Estudiante {nombre} registrado exitosamente!", 'success')
            return redirect(url_for('lista'))
            
        except OperationalError as e:
            db.session.rollback()
            flash("Error de conexión con PostgreSQL. Verifique que el servidor esté en ejecución y los datos de conexión sean correctos.", 'error')
            return render_template('registro.html')
        except SQLAlchemyError as e:
            db.session.rollback()
            flash(f"Error en la base de datos: {str(e)}", 'error')
            return render_template('registro.html')
        except Exception as e:
            db.session.rollback()
            flash(f"Error inesperado: {str(e)}", 'error')
            return render_template('registro.html')
    
    return render_template('registro.html')

# Ruta para consultar todos los estudiantes
@app.route('/lista')
def lista():
    try:
        # Intentar hacer una consulta simple para verificar conexión
        estudiantes = Estudiante.query.all()
        return render_template('lista.html', estudiantes=estudiantes)
    except OperationalError as e:
        flash("❌ Error de conexión con PostgreSQL. Por favor, verifique:", 'error')
        flash("1. Que PostgreSQL esté instalado y ejecutándose", 'error')
        flash("2. Que los datos de conexión sean correctos", 'error')
        flash("3. Que la base de datos 'estudiantes_db' exista", 'error')
        return render_template('lista.html', estudiantes=[])
    except SQLAlchemyError as e:
        flash(f"Error al consultar la base de datos: {str(e)}", 'error')
        return render_template('lista.html', estudiantes=[])
    except Exception as e:
        flash(f"Error inesperado: {str(e)}", 'error')
        return render_template('lista.html', estudiantes=[])

# Manejo de errores del servidor
@app.errorhandler(500)
def error_interno(error):
    flash("❌ Error interno del servidor (500).", 'error')
    flash("Posibles causas: Problemas de conexión con PostgreSQL o error en la aplicación.", 'error')
    return render_template('index.html'), 500

@app.errorhandler(404)
def no_encontrado(error):
    flash("Página no encontrada (404).", 'error')
    return render_template('index.html'), 404

# Ruta para probar la conexión
@app.route('/test-db')
def test_db():
    try:
        # Intentar ejecutar una consulta simple según el motor
        uri = app.config.get('SQLALCHEMY_DATABASE_URI', '')
        if uri.startswith('sqlite'):
            result = db.session.execute("select sqlite_version()").fetchone()
            flash(f"✅ Conexión exitosa a SQLite. Versión: {result[0]}", 'success')
        else:
            result = db.session.execute('SELECT version()').fetchone()
            flash(f"✅ Conexión exitosa a la base de datos. Versión: {str(result[0])[:50]}...", 'success')
        return redirect(url_for('index'))
    except OperationalError as e:
        flash(f"❌ Error de conexión: {str(e)}", 'error')
        return redirect(url_for('index'))
    except Exception as e:
        flash(f"❌ Error: {str(e)}", 'error')
        return redirect(url_for('index'))

# Ruta para crear la base de datos y tablas
@app.route('/setup-db')
def setup_db():
    try:
        # Verificar conexión primero
        db.session.execute('SELECT 1')
        
        # Crear todas las tablas
        db.create_all()
        flash("✅ Tablas creadas exitosamente en PostgreSQL", 'success')
        return redirect(url_for('index'))
    except OperationalError as e:
        flash("❌ No se pudo conectar a PostgreSQL.", 'error')
        flash(f"Detalle: {str(e)}", 'error')
        flash("Asegúrate de:", 'error')
        flash("1. PostgreSQL está instalado y ejecutándose", 'error')
        flash(f"2. La base de datos '{DB_NAME}' existe", 'error')
        flash("3. El usuario y contraseña son correctos", 'error')
        return redirect(url_for('index'))
    except Exception as e:
        flash(f"❌ Error al crear tablas: {str(e)}", 'error')
        return redirect(url_for('index'))

if __name__ == '__main__':
    # Mostrar información de conexión
    print("\n" + "="*50)
    print("CONFIGURACIÓN DE BASE DE DATOS")
    print("="*50)
    print(f"SQLALCHEMY_DATABASE_URI: {app.config.get('SQLALCHEMY_DATABASE_URI')}")
    print("="*50 + "\n")

    # Intentar verificar conexión al iniciar y crear tablas
    with app.app_context():
        try:
            uri = app.config.get('SQLALCHEMY_DATABASE_URI', '')
            if uri.startswith('sqlite'):
                # Forzar creación de archivo DB y tablas
                db.create_all()
                print("✅ SQLite lista y tablas creadas/verificadas")
            else:
                db.session.execute('SELECT 1')
                db.create_all()
                print("✅ Conexión a la base de datos establecida y tablas creadas/verificadas")
        except OperationalError as e:
            print("\n❌ ERROR: No se pudo conectar a la base de datos")
            print(f"Detalle: {e}")
        except Exception as e:
            print(f"❌ Error inesperado: {e}")

    # Ejecutar la aplicación
    app.run(debug=True, host='127.0.0.1', port=5000)