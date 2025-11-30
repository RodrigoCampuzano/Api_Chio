#!/usr/bin/env python3
"""
Script para inicializar la base de datos con datos de ejemplo.
Versión mejorada para usar el Enum en las consultas.
"""
import sys
from app.database import SessionLocal
from app.models.usuarios import Usuario, TipoUsuario
from app.auth import get_password_hash

def create_admin_user():
    """Crear usuario administrador por defecto"""
    db = SessionLocal()
    try:
        # --- MEJORA ---
        # Usamos el Enum para la consulta, es más seguro que un string.
        admin = db.query(Usuario).filter(Usuario.tipo == TipoUsuario.administrador).first()
        if admin:
            print("✅ Usuario administrador ya existe.")
            return

        print("🔧 Creando nuevo usuario administrador...")
        # Crear administrador por defecto
        admin_user = Usuario(
            nombre="Administrador",
            correo="admin@chiio.com",
            contrasena=get_password_hash("admin123"),
            tipo=TipoUsuario.administrador
        )
        
        db.add(admin_user)
        db.commit()
        print("✅ Usuario administrador creado exitosamente:")
        print("   Email: admin@chiio.com")
        print("   Password: admin123")
        
    except Exception as e:
        # Imprimimos el error completo para tener más detalles
        import traceback
        print(f"❌ Error creando administrador: {e}")
        traceback.print_exc() # Esto dará más información sobre el fallo
        db.rollback()
    finally:
        db.close()

def main():
    """Función principal"""
    print("🚀 Inicializando base de datos de Chiio...")
    
    try:
        create_admin_user()
        print("\n🎉 Inicialización completada.")
        print("\n📋 Próximos pasos:")
        print("1. Ejecuta: uvicorn main:app --reload")
        print("2. Visita: http://localhost:8000/docs")
        
    except Exception as e:
        print(f"❌ Error fatal durante la inicialización: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
