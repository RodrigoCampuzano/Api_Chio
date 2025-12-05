#!/usr/bin/env python3
"""
Script para crear usuarios manualmente sin necesidad de API/Swagger.
Uso: python create_user.py
"""
from app.database import SessionLocal
from app.models.usuarios import Usuario, TipoUsuario
from app.auth import get_password_hash

def create_user():
    """Crear un usuario de forma interactiva"""
    db = SessionLocal()
    try:
        print("=== Crear Nuevo Usuario ===\n")
        
        # Solicitar datos del usuario
        nombre = input("Nombre completo: ").strip()
        correo = input("Correo electrónico: ").strip()
        contrasena = input("Contraseña: ").strip()
        
        print("\nTipos de usuario disponibles:")
        print("1. Administrador")
        print("2. Médico")
        print("3. Paciente")
        tipo_opcion = input("Selecciona el tipo (1-3): ").strip()
        
        # Mapear la opción al tipo
        tipo_map = {
            "1": TipoUsuario.administrador,
            "2": TipoUsuario.medico,
            "3": TipoUsuario.paciente
        }
        
        if tipo_opcion not in tipo_map:
            print("❌ Opción inválida")
            return
        
        tipo_usuario = tipo_map[tipo_opcion]
        
        # Verificar si el correo ya existe
        existing_user = db.query(Usuario).filter(Usuario.correo == correo).first()
        if existing_user:
            print(f"❌ Error: Ya existe un usuario con el correo {correo}")
            return
        
        # Crear el usuario
        new_user = Usuario(
            nombre=nombre,
            correo=correo,
            contrasena=get_password_hash(contrasena),
            tipo=tipo_usuario
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        print("\n✅ Usuario creado exitosamente:")
        print(f"   ID: {new_user.id}")
        print(f"   Nombre: {new_user.nombre}")
        print(f"   Correo: {new_user.correo}")
        print(f"   Tipo: {new_user.tipo.value}")
        print("\n🔐 Ahora puedes usar estas credenciales para hacer login en Swagger.")
        
    except Exception as e:
        print(f"❌ Error creando usuario: {e}")
        db.rollback()
    finally:
        db.close()

def list_users():
    """Listar todos los usuarios existentes"""
    db = SessionLocal()
    try:
        usuarios = db.query(Usuario).all()
        
        if not usuarios:
            print("📭 No hay usuarios en la base de datos.\n")
            return
        
        print("\n=== Usuarios Existentes ===")
        print(f"{'ID':<5} {'Nombre':<25} {'Correo':<30} {'Tipo':<15}")
        print("-" * 75)
        
        for user in usuarios:
            print(f"{user.id:<5} {user.nombre:<25} {user.correo:<30} {user.tipo.value:<15}")
        
        print()
        
    except Exception as e:
        print(f"❌ Error listando usuarios: {e}")
    finally:
        db.close()

def main():
    """Menú principal"""
    while True:
        print("\n=== Gestión de Usuarios - Chiio API ===")
        print("1. Crear nuevo usuario")
        print("2. Listar usuarios existentes")
        print("3. Salir")
        
        opcion = input("\nSelecciona una opción (1-3): ").strip()
        
        if opcion == "1":
            create_user()
        elif opcion == "2":
            list_users()
        elif opcion == "3":
            print("👋 ¡Hasta luego!")
            break
        else:
            print("❌ Opción inválida. Intenta de nuevo.")

if __name__ == "__main__":
    main()
