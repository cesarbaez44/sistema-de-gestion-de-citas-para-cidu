from flask import Flask, render_template, request, redirect, url_for, flash, session  # pyright: ignore[reportMissingImports]
from flask_mysqldb import MySQL # pyright: ignore[reportMissingImports]
from flask_sqlalchemy import SQLAlchemy # pyright: ignore[reportMissingImports]
from datetime import datetime # pyright: ignore[reportMissingImports]
from sqlalchemy import desc, func # pyright: ignore[reportMissingImports]

app = Flask(__name__)   
app.secret_key = 'swag767' # Clave secreta para firmar las cookies de sesión y proteger la seguridad

# Configuración de conexión a la base de datos MySQL en XAMPP
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/bd_cidu'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Crear instancia de SQLAlchemy
db = SQLAlchemy(app)    

# Clase alumno, a partir de esto podemos instanciar objetos
class Alumno(db.Model):
    __tablename__ = 'alumnos'
    idalumnos = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100))
    apellido_paterno = db.Column(db.String(100))
    apellido_materno = db.Column(db.String(100))
    matricula = db.Column(db.String(20))
    grado = db.Column(db.String(20))
    grupo = db.Column(db.String(20))
    genero = db.Column(db.String(20))
    carrera = db.Column(db.String(100))
    fecha = db.Column(db.Date)        
    hora = db.Column(db.String(20))

# Clase , a partir de esto podemos instanciar objetos
class Psicologa(db.Model):
    __tablename__ = 'psicologa'
    idpsicologa = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False)
    apellido_paterno = db.Column(db.String(50), nullable=False)
    apellido_materno = db.Column(db.String(50), nullable=False)
    no_empleado = db.Column(db.String(20), nullable=False)
    telefono = db.Column(db.String(20), nullable=False)
    genero = db.Column(db.String(10), nullable=False)
    correoinstitucional = db.Column(db.String(100), nullable=False)
    contrasena = db.Column(db.String(255), nullable=False)




#Ruta para agendar cita
@app.route('/agendarcita', methods=['GET', 'POST'])
def agendarcita():
    return render_template('agendarcita.html', nombre=session['nombre'])

# Ruta para guardar cita
@app.route('/guardar_cita', methods=['POST'])
def guardar_cita():
    fecha = datetime.strptime(request.form['fecha'], '%Y-%m-%d').date()
    hora = request.form['hora']

    # Verificar si ya existe una cita en esa fecha y hora
    existe = Alumno.query.filter_by(fecha=fecha, hora=hora).first()
    if existe:
        return "error_cita_duplicada", 400

    # Crear nueva cita
    alumno = Alumno(
        nombre=request.form['nombre'],
        apellido_paterno=request.form['apellido_paterno'],
        apellido_materno=request.form['apellido_materno'],
        matricula=request.form['matricula'],
        grado=request.form['grado'],
        grupo=request.form['grupo'],
        genero=request.form['genero'],
        carrera=request.form['carrera'],
        fecha=fecha,
        hora=hora
    )

    db.session.add(alumno)
    db.session.commit()

    return "ok", 200

# Ruta para editar alumnos / citas
@app.route('/alumnos/editar/<int:id>', methods=['GET', 'POST'])
def editar_alumno(id):
    alumno = Alumno.query.get_or_404(id)
    if request.method == 'POST':
        alumno.nombre = request.form['nombre']
        alumno.apellido_paterno = request.form['apellido_paterno']
        alumno.apellido_materno = request.form['apellido_materno']
        alumno.matricula = request.form['matricula']
        alumno.grado = request.form['grado']
        alumno.grupo = request.form['grupo']
        alumno.genero = request.form['genero']
        alumno.carrera = request.form['carrera']
        alumno.fecha=datetime.strptime(request.form['fecha'], '%Y-%m-%d').date()
        alumno.hora=request.form['hora']

        db.session.commit()
        return redirect(url_for('alumnos', id=alumno.idalumnos))

    return render_template('editar_alumno.html', alumno=alumno)


# Ruta para el reporte de alumnos (todos)
@app.route('/alumnos')
def alumnos():
    # Verificar que el usuario está autenticado
    if 'idpsicologa' not in session:
        return redirect(url_for('login'))

    # Obtener parámetro fecha desde la UR
    fecha = request.args.get('fecha')


    if fecha:
        alumnos = (
            Alumno.query
            .filter_by(fecha=fecha)
            .order_by(func.str_to_date(Alumno.hora, '%H:%i'))
            .all()
        )
    else:
        alumnos = (
            Alumno.query
            .order_by(
                Alumno.fecha,
                func.str_to_date(Alumno.hora, '%H:%i')
            )
            .all()
        )

    # Renderizar la plantilla con la lista de alumnos 
    return render_template(
        'alumnos.html',
        alumnos=alumnos,
        nombre=session['nombre'],
        citas=alumnos,
        fecha=fecha
    )

# Ruta para consultar citas por dia
@app.route('/consultarcitas')
def consultar_citas():
    if 'idpsicologa' not in session:
        return redirect(url_for('login'))

    # Obtener parámetro fecha desde la URL (si existe)
    fecha = request.args.get('fecha')

    if fecha:
        alumnos = (
            Alumno.query
            .filter_by(fecha=fecha)
            .order_by(func.str_to_date(Alumno.hora, '%H:%i'))
            .all()
        )
    else:
        alumnos = (
            Alumno.query
            .order_by(
                Alumno.fecha,
                func.str_to_date(Alumno.hora, '%H:%i')
            )
            .all()
        )


    # Renderizar la plantilla con la lista de citas
    return render_template(
        'consultarcitas.html',
        alumnos=alumnos,
        nombre=session['nombre'],
        citas=alumnos,
        fecha=fecha
    )

# Ruta para registrar psicóloga
@app.route('/registropsicologa', methods=['POST'])
def registrar():
    nombre = request.form['nombre']
    apellido_paterno = request.form['apellido_paterno']
    apellido_materno = request.form['apellido_materno']
    no_empleado = request.form['no_empleado']
    telefono = request.form['telefono']
    genero = request.form['genero']
    correoinstitucional = request.form['correo']
    contrasena = request.form['contrasena']

    # Crear una nueva instancia de Psicologa
    nueva_psicologa = Psicologa(
        nombre=nombre,
        apellido_paterno=apellido_paterno,
        apellido_materno=apellido_materno,
        no_empleado=no_empleado,
        telefono=telefono,
        genero=genero,
        correoinstitucional=correoinstitucional,
        contrasena=contrasena
    )

    db.session.add(nueva_psicologa)
    db.session.commit()

    flash('¡Registro exitoso! Ahora puedes iniciar sesión.') # Mostrar mensaje de éxito al registrar la psicóloga
    return redirect(url_for('login'))


# Ruta para mostrar el formulario de registro de psicóloga, será la raíz
@app.route('/')
def registro_psicologa_formulario():
    mensaje = request.args.get('mensaje')
    return render_template('registropsicologa.html', mensaje=mensaje)


# Ruta para iniciar sesión
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        correoinstitucional = request.form.get('correo')
        contrasena = request.form['contrasena']

        # Verificar credenciales
        psicologa = Psicologa.query.filter_by(
            correoinstitucional=correoinstitucional,
            contrasena=contrasena
        ).first()

        # Verificar si la psicóloga existe
        if psicologa:
            session['idpsicologa'] = psicologa.idpsicologa
            session['nombre'] = psicologa.nombre
            return redirect(url_for('menu'))
        else:
            flash('Correo o contraseña incorrectos')
    
    return render_template('login.html')


# Ruta para el menú
@app.route('/menu')
def menu():
    if 'idpsicologa' in session:
        return render_template('menu.html', nombre=session['nombre'])
    else:
        return redirect(url_for('login'))

# Ruta para el calendario
@app.route('/calendario')
def calendario():
    if 'idpsicologa' not in session:
        return redirect(url_for('login'))

    # Contar citas por fecha
    citas = (
        db.session.query(Alumno.fecha, func.count(Alumno.idalumnos))
        .group_by(Alumno.fecha)
        .all()
    )

    # Convertir a diccionario { "YYYY-MM-DD": cantidad }
    citas_dict = {c[0].strftime("%Y-%m-%d"): c[1] for c in citas}

    return render_template('calendario.html', nombre=session['nombre'], citas=citas_dict)


# Ruta para ver notificaciones
@app.route('/notificaciones')
def ver_notificaciones():
    if 'idpsicologa' not in session:
        return redirect(url_for('login'))

    hoy = datetime.now().date()
    ahora = datetime.now()

    # Consultar citas de hoy, ordenadas por hora
    citas_hoy = (
        Alumno.query
        .filter_by(fecha=hoy)
        .order_by(func.str_to_date(Alumno.hora, '%H:%i'))
        .all()
    )

    notificaciones = []
    for cita in citas_hoy:
        # Separar hora de inicio y fin si existe
        partes_hora = cita.hora.split("-")
        hora_inicio = partes_hora[0].strip()
        hora_fin = partes_hora[1].strip() if len(partes_hora) > 1 else None

        # Intentar convertir la hora de inicio a datetime
        try:
            hora_cita_dt = datetime.strptime(f"{hoy} {hora_inicio}", "%Y-%m-%d %H:%M:%S")
        except ValueError:
            hora_cita_dt = datetime.strptime(f"{hoy} {hora_inicio}", "%Y-%m-%d %H:%M")

        # Calcular minutos restantes
        minutos_faltan = (hora_cita_dt - ahora).total_seconds() / 60
        nombre_completo = f"{cita.nombre} {cita.apellido_paterno} {cita.apellido_materno}"

        # Formar mensaje
        if hora_fin:
            hora_texto = f"{hora_inicio} - {hora_fin}"
        else:
            hora_texto = hora_inicio

        if 0 <= minutos_faltan <= 15:
            tipo = "pronto"
            mensaje = f"⚠️ Tu cita con {nombre_completo} es en {int(minutos_faltan)} minutos ({hora_texto})"
        else:
            tipo = "normal"
            mensaje = f"Tienes una cita con {nombre_completo} a las {hora_texto}"

        notificaciones.append({"mensaje": mensaje, "tipo": tipo})

    return render_template(
        'notificaciones.html',
        nombre=session['nombre'],
        notificaciones=notificaciones
    )


if __name__ == '__main__':
    app.run(debug=True)
