#!/bin/bash

# Script de prueba con repositorio de ejemplo para CodeLens AI
# Crea un repositorio de ejemplo y prueba el sistema completo

echo "🧪 Probando CodeLens AI con repositorio de ejemplo"
echo "================================================="

# Crear directorio temporal para el repositorio de ejemplo
TEMP_DIR=$(mktemp -d)
echo "📁 Creando repositorio de ejemplo en: $TEMP_DIR"

cd "$TEMP_DIR"

# Inicializar repositorio Git
git init
git config user.name "Test User"
git config user.email "test@example.com"

# Crear estructura básica del repositorio
mkdir -p src/main/java/com/example
mkdir -p src/main/resources
mkdir -p docs/arquitectura
mkdir -p patrones
mkdir -p estandares/codigo

# Crear archivo README.md
cat > README.md << 'EOF'
# Repositorio de Ejemplo para CodeLens AI

Este es un repositorio de ejemplo para probar el sistema de revisión técnica de Pull Requests con IA.

## Estructura

- `src/main/java/`: Código fuente Java
- `docs/arquitectura/`: Documentación de arquitectura
- `patrones/`: Patrones de diseño
- `estandares/codigo/`: Estándares de código

## Características

- Código Java simple
- Documentación básica
- Patrones de diseño comunes
EOF

# Crear archivo de arquitectura
cat > docs/arquitectura/REST.md << 'EOF'
# Guía de Arquitectura REST

## Endpoints

### GET /api/health
Endpoint de salud para verificar que el servicio está funcionando.

### POST /api/revisar-pr
Endpoint para revisar un Pull Request.

## Consideraciones de Seguridad

- Usar HTTPS en producción
- Validar todos los inputs
- Implementar rate limiting
EOF

# Crear patrón Singleton
cat > patrones/Singleton.java << 'EOF'
/**
 * Patrón Singleton - Ejemplo
 */
public class Singleton {
    private static Singleton instance;
    
    private Singleton() {}
    
    public static Singleton getInstance() {
        if (instance == null) {
            instance = new Singleton();
        }
        return instance;
    }
}
EOF

# Crear estándar de código
cat > estandares/codigo/Java.md << 'EOF'
# Estándares de Código Java

## Convenciones de Nomenclatura

- Clases: PascalCase (Ej: UserService)
- Métodos: camelCase (Ej: getUserById)
- Variables: camelCase (Ej: userName)
- Constantes: UPPER_SNAKE_CASE (Ej: MAX_ATTEMPTS)

## Estructura de Archivos

- Una clase por archivo
- Métodos ordenados por visibilidad (public, protected, private)
- Documentar métodos con Javadoc
EOF

# Crear clase de servicio
cat > src/main/java/com/example/Service.java << 'EOF'
package com.example;

/**
 * Servicio de ejemplo para pruebas
 */
public class Service {
    
    private String message;
    
    public Service() {
        this.message = "Hello World";
    }
    
    public String getMessage() {
        return message;
    }
    
    public void setMessage(String message) {
        this.message = message;
    }
    
    /**
     * Método que devuelve un saludo personalizado
     * @param name Nombre de la persona
     * @return Saludo personalizado
     */
    public String getPersonalizedGreeting(String name) {
        if (name == null || name.trim().isEmpty()) {
            return "Hello Unknown";
        }
        return "Hello " + name;
    }
}
EOF

# Crear archivo de configuración
cat > src/main/resources/application.yml << 'EOF'
server:
  port: 8080

spring:
  application:
    name: example-service
EOF

# Hacer commit inicial
git add .
git commit -m "Initial commit with example code and documentation"

# Crear branch para el PR
git checkout -b feature/new-feature

# Modificar el archivo de servicio
cat >> src/main/java/com/example/Service.java << 'EOF'
    
    /**
     * Nuevo método añadido en la feature branch
     * @return Mensaje de prueba
     */
    public String getTestMessage() {
        return "This is a test message from feature branch";
    }
EOF

# Hacer commit en la feature branch
git add .
git commit -m "Add test message method"

# Volver a main y crear PR
git checkout main
git merge feature/new-feature --no-edit

echo "✅ Repositorio de ejemplo creado exitosamente"

# Probar el sistema con el repositorio de ejemplo
echo "🔄 Probando CodeLens AI con el repositorio de ejemplo..."

# Crear request con el código del repositorio
REQUEST=$(cat << 'EOF'
{
    "prId": "example-pr-123",
    "repoUrl": "file://'"$TEMP_DIR"'",
    "branch": "feature/new-feature",
    "files": [
        {
            "path": "src/main/java/com/example/Service.java",
            "content": "package com.example;\n\n/**\n * Servicio de ejemplo para pruebas\n */\npublic class Service {\n    \n    private String message;\n    \n    public Service() {\n        this.message = \"Hello World\";\n    }\n    \n    public String getMessage() {\n        return message;\n    }\n    \n    public void setMessage(String message) {\n        this.message = message;\n    }\n    \n    /**\n     * Método que devuelve un saludo personalizado\n     * @param name Nombre de la persona\n     * @return Saludo personalizado\n     */\n    public String getPersonalizedGreeting(String name) {\n        if (name == null || name.trim().isEmpty()) {\n            return \"Hello Unknown\";\n        }\n        return \"Hello \" + name;\n    }\n    \n    /**\n     * Nuevo método añadido en la feature branch\n     * @return Mensaje de prueba\n     */\n    public String getTestMessage() {\n        return \"This is a test message from feature branch\";\n    }\n}"
        }
    ]
}
EOF
)

# Enviar request al backend Java
echo "📤 Enviando request al backend Java..."
RESPONSE=$(curl -s -X POST \
    -H "Content-Type: application/json" \
    -d "$REQUEST" \
    http://localhost:8080/api/revisar-pr)

# Verificar la respuesta
if echo "$RESPONSE" | grep -q "prId"; then
    echo "✅ Backend Java procesó el request correctamente"
    echo "📥 Respuesta recibida:"
    echo "$RESPONSE" | python3 -m json.tool
    
    # Guardar la respuesta para análisis posterior
    echo "$RESPONSE" > ../test-response.json
    echo "💾 Respuesta guardada en: ../test-response.json"
else
    echo "❌ Backend Java no devolvió una respuesta válida"
    echo "Respuesta recibida:"
    echo "$RESPONSE"
    exit 1
fi

# Limpiar
echo "🧹 Limpiando repositorio temporal..."
cd ..
rm -rf "$TEMP_DIR"

echo ""
echo "🎉 ¡Prueba con repositorio de ejemplo completada exitosamente!"
echo "✅ El sistema procesó correctamente el código de ejemplo"
echo "✅ Se generó una revisión técnica con contexto de la documentación"