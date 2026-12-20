#!/bin/bash

# Script de prueba de integración para CodeLens AI
# Prueba la comunicación entre backend Java y motor RAG Python

echo "🧪 Probando integración de CodeLens AI"
echo "====================================="

# Verificar que las aplicaciones estén corriendo
echo "📋 Verificando estado de las aplicaciones..."

if ! curl -s http://localhost:8080/api/revisar-pr/health > /dev/null; then
    echo "❌ Backend Java no está funcionando"
    echo "Por favor, inicie las aplicaciones con: ./start.sh"
    exit 1
fi

if ! curl -s http://localhost:8000/health > /dev/null; then
    echo "❌ Motor RAG Python no está funcionando"
    echo "Por favor, inicie las aplicaciones con: ./start.sh"
    exit 1
fi

echo "✅ Ambas aplicaciones están funcionando"

# Probar comunicación entre Java y Python
echo "🔄 Probando comunicación entre backend Java y motor RAG Python..."

# Crear un request de prueba
REQUEST='{
    "prId": "test-123",
    "repoUrl": "https://github.com/test/repo",
    "branch": "feature/test",
    "files": [
        {
            "path": "src/main/java/com/test/Service.java",
            "content": "public class Service {\n    public String hello() {\n        return \"Hello World\";\n    }\n}"
        }
    ]
}'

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
else
    echo "❌ Backend Java no devolvió una respuesta válida"
    echo "Respuesta recibida:"
    echo "$RESPONSE"
    exit 1
fi

# Probar motor RAG Python directamente
echo "🔄 Probando motor RAG Python directamente..."
CONTEXT_RESPONSE=$(curl -s -X POST \
    -H "Content-Type: application/json" \
    -d '{"pr_id": "test-123", "query": "arquitectura"}' \
    http://localhost:8000/api/revisar-pr/test-123/contexto)

if echo "$CONTEXT_RESPONSE" | grep -q "context"; then
    echo "✅ Motor RAG Python funcionó correctamente"
    echo "📥 Contexto recibido:"
    echo "$CONTEXT_RESPONSE" | python3 -m json.tool
else
    echo "❌ Motor RAG Python no devolvió una respuesta válida"
    echo "Respuesta recibida:"
    echo "$CONTEXT_RESPONSE"
    exit 1
fi

echo ""
echo "🎉 ¡Prueba de integración completada exitosamente!"
echo "✅ Backend Java y motor RAG Python se comunican correctamente"
echo "✅ Ambos servicios están funcionando como se espera"