#!/bin/bash

# Script de detención para CodeLens AI
# Detiene todas las aplicaciones del proyecto final

echo "🛑 Deteniendo CodeLens AI - Sistema de revisión técnica de Pull Requests con IA"
echo "============================================================================"

# Detener backend Java
if [ -f .backend_pid ]; then
    BACKEND_PID=$(cat .backend_pid)
    if ps -p $BACKEND_PID > /dev/null; then
        echo "🟨 Deteniendo backend Java (PID: $BACKEND_PID)..."
        kill $BACKEND_PID
        rm .backend_pid
    fi
fi

# Detener motor RAG Python
if [ -f .python_pid ]; then
    PYTHON_PID=$(cat .python_pid)
    if ps -p $PYTHON_PID > /dev/null; then
        echo "🐍 Deteniendo motor RAG Python (PID: $PYTHON_PID)..."
        kill $PYTHON_PID
        rm .python_pid
    fi
fi

# Limpiar procesos zombies
echo "🧹 Limpiando procesos zombies..."
pkill -f "mvn spring-boot:run" 2>/dev/null
pkill -f "python3 main.py" 2>/dev/null

echo "✅ Todas las aplicaciones han sido detenidas"