# 5.4 Integración End-to-End y Pruebas

**Duración estimada:** 30 minutos

## Objetivos
- Comunicar el backend Java con el motor RAG Python
- Manejar errores y timeouts
- Crear pruebas reales sobre un repositorio de ejemplo
- Crear script de arranque unificado

## Teoría Directa

### Comunicación entre Java y Python

**Spring Boot** y **FastAPI** se comunican vía **REST API**:

```java
// Java
RestTemplate restTemplate = new RestTemplate();
String respuesta = restTemplate.getForObject(
    "http://localhost:8000/api/revisar-pr/123/contexto",
    String.class
);
```

```python
# Python
response = requests.get(
    "http://localhost:8081/api/revisar-pr/123/contexto"
)
contexto = response.json()
```

### Manejo de Errores

**Java:**
```java
try {
    String respuesta = restTemplate.getForObject(url, String.class);
} catch (HttpClientErrorException e) {
    // Error 4xx
} catch (HttpServerErrorException e) {
    // Error 5xx
} catch (ResourceAccessException e) {
    // Timeout o conexión fallida
}
```

**Python:**
```python
try:
    response = requests.get(url)
    response.raise_for_status()  # Lanza error si status != 200
except requests.exceptions.HTTPError as e:
    # Error 4xx
except requests.exceptions.ConnectionError as e:
    # Timeout o conexión fallida
```

## Ejercicio Práctico

### Paso 1: Crear script de arranque unificado

`labs/proyecto-final/start.sh`:
```bash
#!/bin/bash

# Script de arranque unificado para CodeLens AI

echo "🚀 Iniciando CodeLens AI..."

# 1. Iniciar FreeLLMAPI (si no está corriendo)
echo "📡 Iniciando FreeLLMAPI..."
if ! curl -s http://localhost:31415/v1/models > /dev/null; then
    echo "FreeLLMAPI no está corriendo. Por favor, inicia FreeLLMAPI primero."
    exit 1
fi
echo "✅ FreeLLMAPI está corriendo"

# 2. Iniciar motor RAG Python
echo "🐍 Iniciando motor RAG Python..."
cd labs/proyecto-final/rag-python
python main.py &
RAG_PID=$!
echo "✅ Motor RAG Python iniciado (PID: $RAG_PID)"

# 3. Iniciar backend Java
echo "☕ Iniciando backend Java..."
cd ../backend-java
mvn spring-boot:run &
JAVA_PID=$!
echo "✅ Backend Java iniciado (PID: $JAVA_PID)"

# 4. Esperar a que las aplicaciones estén listas
echo "⏳ Esperando a que las aplicaciones estén listas..."
sleep 10

# 5. Probar la integración
echo "🧪 Probando integración..."

# Probar backend Java
if curl -s http://localhost:8081/api/revisar-pr/health > /dev/null; then
    echo "✅ Backend Java está funcionando"
else
    echo "❌ Backend Java no está funcionando"
    kill $RAG_PID $JAVA_PID
    exit 1
fi

# Probar motor RAG Python
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ Motor RAG Python está funcionando"
else
    echo "❌ Motor RAG Python no está funcionando"
    kill $RAG_PID $JAVA_PID
    exit 1
fi

echo ""
echo "🎉 CodeLens AI está funcionando correctamente!"
echo ""
echo "Endpoints disponibles:"
echo "  - Backend Java: http://localhost:8081/api/revisar-pr"
echo "  - Motor RAG Python: http://localhost:8000/api/revisar-pr"
echo ""
echo "Presiona Ctrl+C para detener todas las aplicaciones"

# Esperar a que el usuario presione Ctrl+C
trap "echo ''; echo '🛑 Deteniendo CodeLens AI...'; kill $RAG_PID $JAVA_PID; exit 0" SIGINT

wait
```

### Paso 2: Crear script de parada

`labs/proyecto-final/stop.sh`:
```bash
#!/bin/bash

# Script de parada para CodeLens AI

echo "🛑 Deteniendo CodeLens AI..."

# Buscar y matar procesos
pkill -f "python main.py"
pkill -f "mvn spring-boot:run"

echo "✅ CodeLens AI detenido"
```

### Paso 3: Crear prueba de integración

`labs/proyecto-final/test-integration.sh`:
```bash
#!/bin/bash

# Script de prueba de integración

echo "🧪 Probando integración de CodeLens AI..."

# 1. Probar backend Java
echo "1. Probando backend Java..."
RESPONSE=$(curl -s http://localhost:8081/api/revisar-pr/health)
if echo "$RESPONSE" | grep -q "healthy"; then
    echo "✅ Backend Java está funcionando"
else
    echo "❌ Backend Java no está funcionando"
    exit 1
fi

# 2. Probar motor RAG Python
echo "2. Probando motor RAG Python..."
RESPONSE=$(curl -s http://localhost:8000/health)
if echo "$RESPONSE" | grep -q "healthy"; then
    echo "✅ Motor RAG Python está funcionando"
else
    echo "❌ Motor RAG Python no está funcionando"
    exit 1
fi

# 3. Probar integración completa
echo "3. Probando integración completa..."
PR_ID="test-$(date +%s)"

# Indexar documento
echo "   Indexando documento..."
curl -X POST http://localhost:8000/api/revisar-pr/$PR_ID/indexar \
  -H "Content-Type: application/json" \
  -d '{
    "id": "test-doc-1",
    "contenido": "Este es un documento de prueba para CodeLens AI. Define el patrón Singleton en Java.",
    "metadata": {
      "tipo": "patron",
      "lenguaje": "java"
    }
  }'

# Obtener contexto
echo "   Obteniendo contexto..."
CONTEXT_RESPONSE=$(curl -s -X POST http://localhost:8000/api/revisar-pr/$PR_ID/contexto \
  -H "Content-Type: application/json" \
  -d '{"texto": "patrón singleton java", "top_k": 3}')

if echo "$CONTEXT_RESPONSE" | grep -q "documentos"; then
    echo "✅ Motor RAG Python está funcionando correctamente"
else
    echo "❌ Motor RAG Python no está funcionando correctamente"
    exit 1
fi

# Probar revisión de PR
echo "4. Probando revisión de PR..."
PR_RESPONSE=$(curl -s -X POST http://localhost:8081/api/revisar-pr \
  -H "Content-Type: application/json" \
  -d '{
    "prId": "'$PR_ID'",
    "repoUrl": "https://github.com/empresa/repo",
    "branch": "feature/test",
    "files": [
      {
        "path": "src/main/java/com/empresa/Singleton.java",
        "content": "public class Singleton {\n  private static Singleton instance;\n  private Singleton() {}\n  public static Singleton getInstance() {\n    if (instance == null) {\n      instance = new Singleton();\n    }\n    return instance;\n  }\n}"
      }
    ]
  }')

if echo "$PR_RESPONSE" | grep -q "risks"; then
    echo "✅ Backend Java está funcionando correctamente"
else
    echo "❌ Backend Java no está funcionando correctamente"
    exit 1
fi

echo ""
echo "🎉 Todas las pruebas pasaron correctamente!"
```

### Paso 4: Crear prueba con repositorio de ejemplo

`labs/proyecto-final/test-repo-ejemplo.sh`:
```bash
#!/bin/bash

# Script de prueba con repositorio de ejemplo

echo "🧪 Probando con repositorio de ejemplo..."

# Crear directorio de ejemplo
mkdir -p /tmp/test-repo/src/main/java/com/example

# Crear archivos de ejemplo
cat > /tmp/test-repo/src/main/java/com/example/Service.java << 'EOF'
package com.example;

public class Service {
    private String apiKey;

    public Service(String apiKey) {
        this.apiKey = apiKey;  // ❌ Exposición de credenciales
    }

    public void metodo() {
        // Código complejo
        for (int i = 0; i < 100; i++) {
            System.out.println(i);
        }
    }
}
EOF

cat > /tmp/test-repo/src/main/java/com/example/Singleton.java << 'EOF'
package com.example;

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

echo "✅ Repositorio de ejemplo creado"

# Indexar documentación
echo "📦 Indexando documentación..."
curl -X POST http://localhost:8000/api/revisar-pr/ejemplo/indexar \
  -H "Content-Type: application/json" \
  -d '{
    "id": "doc-1",
    "contenido": "Guía de arquitectura REST. Usa endpoints RESTful con HTTP verbs correctos.",
    "metadata": {"tipo": "arquitectura", "lenguaje": "java"}
  }'

curl -X POST http://localhost:8000/api/revisar-pr/ejemplo/indexar \
  -H "Content-Type: application/json" \
  -d '{
    "id": "doc-2",
    "contenido": "Patrón Singleton. Garantiza que una clase tenga una única instancia.",
    "metadata": {"tipo": "patron", "lenguaje": "java"}
  }'

curl -X POST http://localhost:8000/api/revisar-pr/ejemplo/indexar \
  -H "Content-Type: application/json" \
  -d '{
    "id": "doc-3",
    "contenido": "Seguridad. Nunca expongas credenciales en el código. Usa variables de entorno.",
    "metadata": {"tipo": "seguridad", "lenguaje": "java"}
  }'

echo "✅ Documentación indexada"

# Probar revisión
echo "🔍 Probando revisión..."
PR_ID="repo-ejemplo-$(date +%s)"

PR_RESPONSE=$(curl -s -X POST http://localhost:8081/api/revisar-pr \
  -H "Content-Type: application/json" \
  -d '{
    "prId": "'$PR_ID'",
    "repoUrl": "file:///tmp/test-repo",
    "branch": "feature/test",
    "files": [
      {
        "path": "src/main/java/com/example/Service.java",
        "content": "package com.example;\n\npublic class Service {\n  private String apiKey;\n\n  public Service(String apiKey) {\n    this.apiKey = apiKey;  // ❌ Exposición de credenciales\n  }\n\n  public void metodo() {\n    for (int i = 0; i < 100; i++) {\n      System.out.println(i);\n    }\n  }\n}"
      }
    ]
  }')

echo "Respuesta:"
echo "$PR_RESPONSE" | jq '.'

# Verificar que se detectaron riesgos
if echo "$PR_RESPONSE" | jq -e '.risks[] | select(.level == "HIGH")' > /dev/null; then
    echo "✅ Se detectaron riesgos de seguridad"
else
    echo "❌ No se detectaron riesgos de seguridad"
fi

echo ""
echo "🎉 Prueba completada con éxito!"
```

### Paso 5: Crear archivo .env.example

`labs/proyecto-final/.env.example`:
```bash
# Configuración de FreeLLMAPI
OPENAI_BASE_URL=http://localhost:31415/v1
OPENAI_API_KEY=local-key
OPENAI_MODEL=auto

# Configuración del backend Java
SPRING_PROFILES_ACTIVE=dev

# Configuración del motor RAG Python
RAG_HOST=0.0.0.0
RAG_PORT=8000

# Configuración del backend Java
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8081
```

### Paso 6: Crear README del proyecto

`labs/proyecto-final/README.md`:
```markdown
# CodeLens AI - Proyecto Final

Sistema de revisión técnica de Pull Requests con IA.

## 🚀 Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                     Repositorio Git                          │
│  (GitHub/GitLab con PRs)                                     │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ Webhook (PR abierto)
                       ▼
┌─────────────────────────────────────────────────────────────┐
│         Backend Java (Spring Boot + Spring AI)              │
│  - Orquestador principal                                     │
│  - Validación estructurada de riesgos                        │
│  - Métricas de código                                        │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ REST API (POST /api/revisar-pr)
                       ▼
┌─────────────────────────────────────────────────────────────┐
│         Motor RAG Python (FastAPI + Pydantic)               │
│  - Indexación de documentación                               │
│  - Búsqueda semántica (Embeddings)                           │
│  - Generación de contexto                                    │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ REST API (GET /api/revisar-pr/{prId}/contexto)
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              FreeLLMAPI (Motor LLM Local)                    │
│  http://localhost:31415/v1                                    │
│  Modelo: auto                                               │
└─────────────────────────────────────────────────────────────┘
```

## 📦 Instalación

### Requisitos Previos

- Java 21+
- Python 3.12+
- Maven 3.8+
- FreeLLMAPI corriendo en `http://localhost:31415/v1`

### Instalación

1. **Clonar el repositorio:**
   ```bash
   git clone <repositorio-url>
   cd ai-enterprise-roadmap/labs/proyecto-final
   ```

2. **Configurar variables de entorno:**
   ```bash
   cp .env.example .env
   # Editar .env según tu configuración
   ```

3. **Iniciar FreeLLMAPI:**
   ```bash
   # Consultar documentación de FreeLLMAPI para instalación
   # Asegurar que está disponible en http://localhost:31415/v1
   ```

## 🚀 Ejecución

### Arranque Unificado

```bash
# Dar permisos de ejecución
chmod +x start.sh stop.sh test-integration.sh test-repo-ejemplo.sh

# Iniciar todas las aplicaciones
./start.sh
```

### Arranque Individual

**Backend Java:**
```bash
cd backend-java
mvn spring-boot:run
```

**Motor RAG Python:**
```bash
cd rag-python
python main.py
```

## 🧪 Pruebas

### Prueba de Integración

```bash
./test-integration.sh
```

### Prueba con Repositorio de Ejemplo

```bash
./test-repo-ejemplo.sh
```

## 📚 Documentación

- [Arquitectura](../docs/modulo-05-proyecto-final/01-arquitectura-proyecto-final.md)
- [Backend Java](../docs/modulo-05-proyecto-final/02-backend-orquestador-java.md)
- [Motor RAG Python](../docs/modulo-05-proyecto-final/03-motor-rag-documentacion-python.md)
- [Integración y Pruebas](../docs/modulo-05-proyecto-final/04-integracion-end-to-end-y-pruebas.md)

## 🛑 Detener

```bash
./stop.sh
```

## 📊 Endpoints

### Backend Java

- `GET /api/revisar-pr/health` - Health check
- `POST /api/revisar-pr` - Revisar PR

### Motor RAG Python

- `GET /` - Raíz
- `GET /health` - Health check
- `POST /api/revisar-pr/{prId}/contexto` - Obtener contexto
- `POST /api/revisar-pr/{prId}/indexar` - Indexar documento
- `GET /api/revisar-pr/{prId}/documentos` - Obtener documentos

## 📝 Licencia

MIT
```

### Paso 7: Hacer scripts ejecutables

```bash
chmod +x labs/proyecto-final/start.sh
chmod +x labs/proyecto-final/stop.sh
chmod +x labs/proyecto-final/test-integration.sh
chmod +x labs/proyecto-final/test-repo-ejemplo.sh
```

## Recursos de Apoyo

- [Spring Boot Documentation](https://spring.io/projects/spring-boot)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Maven Documentation](https://maven.apache.org/guides/)

## Checklist de Cierre
- [ ] He creado el script de arranque unificado
- [ ] He creado el script de parada
- [ ] He creado la prueba de integración
- [ ] He creado la prueba con repositorio de ejemplo
- [ ] He creado el archivo .env.example
- [ ] He creado el README del proyecto
- [ ] He hecho los scripts ejecutables
