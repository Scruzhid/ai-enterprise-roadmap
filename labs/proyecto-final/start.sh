#!/bin/bash

# Script de arranque para CodeLens AI
# Inicia todas las aplicaciones del proyecto final

echo "🚀 Iniciando CodeLens AI - Sistema de revisión técnica de Pull Requests con IA"
echo "============================================================================"

# Verificar dependencias
echo "📋 Verificando dependencias..."

# Verificar Java
if ! command -v java &> /dev/null; then
    echo "❌ Java no encontrado. Por favor, instale Java 21+"
    exit 1
fi

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python no encontrado. Por favor, instale Python 3.12+"
    exit 1
fi

# Verificar Maven
if ! command -v mvn &> /dev/null; then
    echo "❌ Maven no encontrado. Por favor, instale Maven 3.8+"
    exit 1
fi

# Verificar FreeLLMAPI
if ! curl -s http://localhost:31415/v1/models > /dev/null; then
    echo "❌ FreeLLMAPI no encontrado en http://localhost:31415/v1"
    echo "Por favor, inicie FreeLLMAPI antes de continuar"
    exit 1
fi

echo "✅ Todas las dependencias están instaladas"

# Crear directorios necesarios
echo "📁 Creando directorios necesarios..."
mkdir -p logs
mkdir -p chroma_db

# Copiar archivo de entorno si no existe
if [ ! -f .env ]; then
    echo "📝 Creando archivo .env desde .env.example"
    cp .env.example .env
fi

# Iniciar backend Java en segundo plano
echo "🟨 Iniciando backend Java (Spring Boot)..."
cd backend-java
nohup mvn spring-boot:run > ../logs/backend-java.log 2>&1 &
BACKEND_PID=$!
cd ..

# Esperar a que el backend Java esté listo
echo "⏳ Esperando a que el backend Java esté listo..."
sleep 10

# Verificar que el backend Java está funcionando
if curl -s http://localhost:8080/api/revisar-pr/health > /dev/null; then
    echo "✅ Backend Java está funcionando en http://localhost:8080"
else
    echo "❌ Backend Java no pudo iniciar. Verificando logs..."
    tail -20 logs/backend-java.log
    exit 1
fi

# Iniciar motor RAG Python en segundo plano
echo "🐍 Iniciando motor RAG Python (FastAPI)..."
cd rag-python
nohup python3 main.py > ../logs/rag-python.log 2>&1 &
PYTHON_PID=$!
cd ..

# Esperar a que el motor RAG Python esté listo
echo "⏳ Esperando a que el motor RAG Python esté listo..."
sleep 5

# Verificar que el motor RAG Python está funcionando
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ Motor RAG Python está funcionando en http://localhost:8000"
else
    echo "❌ Motor RAG Python no pudo iniciar. Verificando logs..."
    tail -20 logs/rag-python.log
    exit 1
fi

# Guardar PIDs
echo $BACKEND_PID > .backend_pid
echo $PYTHON_PID > .python_pid

echo ""
echo "🎉 ¡Todas las aplicaciones están funcionando!"
echo "============================================"
echo "🟨 Backend Java: http://localhost:8080"
echo "🐍 Motor RAG Python: http://localhost:8000"
echo "📄 Logs disponibles en el directorio logs/"
echo ""
echo "Para detener todas las aplicaciones, ejecute: ./stop.sh"
echo "Para probar la integración, ejecute: ./test-integration.sh"