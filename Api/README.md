# Chiio API

API para el sistema de gestión de recetas médicas Chiio, desarrollada con FastAPI.

## Características

- **Autenticación JWT** para médicos, pacientes y administradores
- **Gestión de usuarios** con roles diferenciados
- **Gestión de pacientes** por médicos
- **Sistema de recetas** con carga de PDFs y envío por correo
- **Tutoriales multilingües** (Español, Tzeltal, Tzotzil)
- **Sistema de bitácora** para auditoría
- **Documentación automática** con Swagger/OpenAPI

## Instalación

### 1. Clonar el repositorio
```bash
git clone <repository-url>
cd chiio-api
```

### 2. Crear entorno virtual
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno
Copia `env_example.txt` a `.env` y configura las variables:

```env
DATABASE_URL=mysql+pymysql://usuario:password@localhost:3306/chiio_db
SECRET_KEY=tu-clave-secreta-muy-segura-aqui
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_USER=tu-email@gmail.com
EMAIL_PASSWORD=tu-password-de-aplicacion
```

### 5. Configurar base de datos
```bash
# Crear base de datos MySQL
mysql -u root -p
CREATE DATABASE chiio_db;

# Inicializar con datos de ejemplo
python init_db.py
```

### 6. Ejecutar la aplicación
```bash
uvicorn main:app --reload
```

La API estará disponible en: http://localhost:8000

## Documentación

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Estructura del Proyecto

```
chiio-api/
├── app/
│   ├── __init__.py
│   ├── auth.py                 # Autenticación y autorización
│   ├── database.py             # Configuración de base de datos
│   ├── controllers/            # Controladores de lógica de negocio
│   │   ├── usuario_controller.py
│   │   ├── paciente_controller.py
│   │   ├── receta_controller.py
│   │   ├── tutorial_controller.py
│   │   └── bitacora_controller.py
│   ├── models/                 # Modelos SQLAlchemy
│   │   └── usuarios.py
│   ├── routers/                # Rutas de la API
│   │   ├── auth.py
│   │   ├── usuarios.py
│   │   ├── pacientes.py
│   │   ├── recetas.py
│   │   ├── tutoriales.py
│   │   └── bitacora.py
│   └── schemas/                # Esquemas Pydantic
│       └── usuario.py
├── uploads/                    # Archivos subidos
│   └── recetas/
├── main.py                     # Aplicación principal
├── init_db.py                  # Script de inicialización
├── requirements.txt            # Dependencias
└── README.md                   # Este archivo
```

## Endpoints Principales

### Autenticación
- `POST /auth/login` - Login para médicos y administradores
- `POST /auth/login-paciente` - Login para pacientes
- `GET /auth/me` - Información del usuario actual

### Usuarios (Solo Administradores)
- `POST /usuarios/` - Crear usuario
- `GET /usuarios/` - Listar usuarios
- `GET /usuarios/medicos` - Listar médicos
- `GET /usuarios/pacientes` - Listar pacientes
- `PUT /usuarios/{id}` - Actualizar usuario
- `DELETE /usuarios/{id}` - Eliminar usuario

### Gestión de Pacientes (Médicos)
- `POST /pacientes/` - Crear paciente
- `POST /pacientes/asignar` - Asignar paciente al médico
- `GET /pacientes/mis-pacientes` - Listar pacientes del médico
- `GET /pacientes/buscar-por-correo/{correo}` - Buscar paciente por correo
- `DELETE /pacientes/{id}` - Eliminar paciente de la lista

### Recetas
- `POST /recetas/cargar/{paciente_id}` - Cargar receta (Médicos)
- `GET /recetas/paciente/{paciente_id}` - Obtener recetas de paciente (Médicos)
- `GET /recetas/hoy/{paciente_id}` - Obtener receta del día (Médicos)
- `POST /recetas/enviar/{receta_id}` - Enviar receta por correo (Médicos)
- `GET /recetas/mis-recetas/hoy` - Obtener mi receta del día (Pacientes)
- `GET /recetas/mis-recetas` - Obtener mis recetas (Pacientes)

### Tutoriales
- `GET /tutoriales/` - Listar tutoriales
- `GET /tutoriales/idioma/{idioma}` - Tutoriales por idioma (Pacientes)
- `GET /tutoriales/tipo/{tipo}` - Tutorial por tipo (Pacientes)
- `POST /tutoriales/` - Crear tutorial (Administradores)
- `PUT /tutoriales/{id}` - Actualizar tutorial (Administradores)

### Bitácora (Solo Administradores)
- `GET /bitacora/` - Listar entradas de bitácora
- `GET /bitacora/recientes` - Entradas recientes
- `GET /bitacora/usuario/{user_id}` - Actividad de usuario
- `GET /bitacora/buscar` - Buscar en bitácora

## Roles y Permisos

### Administrador
- Gestión completa de usuarios
- Acceso a bitácora
- Gestión de tutoriales

### Médico
- Gestión de pacientes asignados
- Carga de recetas
- Envío de recetas por correo

### Paciente
- Consulta de sus recetas
- Acceso a tutoriales
- Búsqueda de su médico

## Base de Datos

El sistema utiliza MySQL con las siguientes tablas principales:

- `usuarios` - Médicos, pacientes y administradores
- `medico_paciente` - Relación N:M entre médicos y pacientes
- `recetas` - Recetas diarias en PDF
- `tutoriales` - Videos y textos educativos
- `bitacora` - Registro de acciones para auditoría

## Seguridad

- Autenticación JWT con tokens de 30 minutos
- Contraseñas hasheadas con bcrypt
- Validación de roles en cada endpoint
- CORS configurado para desarrollo
- Validación de archivos PDF (máximo 5MB)

## Desarrollo

### Ejecutar en modo desarrollo
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Ejecutar tests
```bash
# Próximamente
pytest
```

### Linting
```bash
# Próximamente
black .
flake8 .
```

## Despliegue

### Docker (Próximamente)
```bash
docker build -t chiio-api .
docker run -p 8000:8000 chiio-api
```

### Variables de entorno de producción
- Configurar `SECRET_KEY` segura
- Configurar `DATABASE_URL` de producción
- Configurar credenciales de correo
- Configurar CORS para dominios específicos

## Contribución

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para detalles.

## Contacto

Para preguntas o soporte, contacta al equipo de desarrollo.
