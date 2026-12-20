# Java Spring AI Lab

Laboratorio de Spring Boot 3.4+ con Spring AI integrado a FreeLLMAPI local.

## Stack
- **Java 21**
- **Spring Boot 3.4.1**
- **Spring AI 1.0.0-M5**
- **FreeLLMAPI** (`http://localhost:31415/v1`)

## Configuración
Las variables de entorno se pueden sobrescribir:
- `OPENAI_BASE_URL`: URL del endpoint local (default: `http://localhost:31415/v1`)
- `OPENAI_API_KEY`: API key (default: `local-key`)
- `OPENAI_MODEL`: Modelo a usar (default: `auto`)

## Ejecución
```bash
# Compilar y ejecutar
mvn spring-boot:run

# O ejecutar el JAR
mvn clean package
java -jar target/java-spring-ai-lab-1.0.0.jar
```

## Endpoints
- `GET /api/chat/simple?message={mensaje}`: Chat simple con Spring AI
- `GET /api/test/chat-client`: Prueba del ChatClient

## Prueba
```bash
curl "http://localhost:8080/api/test/chat-client"
```

**Esperado:** Respuesta del LLM sobre Spring AI
