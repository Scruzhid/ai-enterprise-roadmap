# 1.5 Harness y Agentes de IA: Arquitectura de Ejecución

**Duración estimada:** 25 minutos

## Objetivos
- Comprender qué es un AI Harness (arnés de ejecución)
- Entender la diferencia entre un chat tradicional y un Agente de IA
- Aprender a usar Harness y Agentes en desarrollo de software real
- Optimizar el flujo de trabajo con Luna Code y FreeLLMAPI

## Teoría Directa

### ¿Qué es un AI Harness?

Un **AI Harness** (o arnés de ejecución) es la capa de infraestructura que rodea al LLM y gestiona toda la complejidad operativa:

```yaml
AI Harness = LLM + Gestión de Contexto + Memoria + Herramientas + Permisos + Reintentos + Validación
```

**Componentes clave:**
- **Gestión de contexto**: Inyección de system prompts, conversaciones previas, documentos externos
- **Memoria**: Persistencia de conversaciones (Redis, base de datos, archivos)
- **Herramientas**: Conexión a APIs, bases de datos, servicios externos
- **Permisos**: Control de acceso y seguridad (RBAC, scopes)
- **Reintentos**: Manejo de errores transitorios (rate limits, timeouts)
- **Validación**: Schema validation (JSON, Pydantic, JSON Schema)

**Por qué importa más que el modelo aislado:**
- Un modelo GPT-4 sin harness es inútil en producción
- El harness proporciona la "inteligencia operativa" que hace que el modelo sea útil
- Permite escalar, monitorizar y mantener sistemas en producción

### ¿Qué es un Agente de IA?

Un **Agente de IA** es un sistema que sigue un bucle de control:

```
Planificar → Actuar → Observar → Planificar → Actuar → ...
```

**Diferencia con un chat tradicional:**
- **Chat tradicional**: Responde a la última pregunta (reactivo)
- **Agente**: Toma decisiones, usa herramientas, recuerda contexto, ejecuta acciones (proactivo)

**Ejemplo de bucle de un Agente:**
1. **Planificar**: El LLM decide qué hacer ("Necesito buscar información en la base de datos")
2. **Actuar**: El harness ejecuta la búsqueda y devuelve resultados
3. **Observar**: El LLM analiza los resultados y decide el siguiente paso
4. **Iterar**: Repite hasta cumplir el objetivo

### Uso en Desarrollo de Software Real

**Casos de uso:**
- **Automatización de CI/CD**: Agentes que detectan errores, generan PRs, ejecutan tests
- **Auditoría de código**: Agentes que analizan commits, detectan vulnerabilidades
- **Generación de documentación**: Agentes que leen código y generan READMEs
- **Debugging**: Agentes que analizan logs y proponen soluciones

**Cómo sacar partido en el IDE (Luna Code):**

1. **División de tareas**: Usa el modo Plan para descomponer problemas grandes
2. **Archivos de reglas**: Crea `COPILOT.md` con instrucciones específicas para el agente
3. **Modo Plan vs Auto**:
   - **Plan**: El agente propone un plan detallado antes de ejecutar
   - **Auto**: El agente ejecuta directamente (más rápido, menos control)
4. **Gestión de contexto**: Incluye archivos relevantes en el prompt
5. **Verificación automatizada**: Usa tests y linters para validar cambios

**Ejemplo de archivo COPILOT.md:**
```markdown
# COPILOT.md - Instrucciones para el Agente de IA

## Rol
Eres un desarrollador Senior Java con experiencia en Spring Boot y Liferay 7.4.

## Estilo de Código
- Usar Java 25 con Spring Boot 3.5+
- Seguir convenciones de código de Google Java Style
- Usar Lombok para reducir boilerplate
- Inyectar dependencias con @Autowired o constructor injection

## Reglas de Negocio
- Validar siempre los datos de entrada con @Valid
- Usar excepciones personalizadas para errores de negocio
- Implementar logging con SLF4J
- Usar DTOs para transferencia de datos

## Prioridades
1. Seguridad (OWASP Top 10)
2. Rendimiento (caching, lazy loading)
3. Mantenibilidad (clean code, DRY)
```

## Ejercicio Práctico

### Objetivo
Optimizar el flujo de trabajo con Luna Code para refactorizar una clase Java usando un Agente de IA.

### Paso 1: Preparar el entorno
Asegúrate de tener FreeLLMAPI corriendo en `http://localhost:31415/v1`

### Paso 2: Crear un archivo de reglas
Crea `COPILOT.md` en la raíz del proyecto con las siguientes instrucciones:

```markdown
# COPILOT.md - Instrucciones para el Agente de IA

## Rol
Eres un desarrollador Senior Java con experiencia en Spring Boot y Liferay 7.4.

## Estilo de Código
- Usar Java 25 con Spring Boot 3.5+
- Seguir convenciones de código de Google Java Style
- Usar Lombok para reducir boilerplate
- Inyectar dependencias con constructor injection

## Reglas de Negocio
- Validar siempre los datos de entrada con @Valid
- Usar excepciones personalizadas para errores de negocio
- Implementar logging con SLF4J
- Usar DTOs para transferencia de datos

## Prioridades
1. Seguridad (OWASP Top 10)
2. Rendimiento (caching, lazy loading)
3. Mantenibilidad (clean code, DRY)
```

### Paso 3: Usar Luna Code en modo Plan
En VS Code, abre el panel de Luna Code y:

1. **Define el objetivo**: "Refactorizar la clase UserService para usar constructor injection en lugar de @Autowired"
2. **Activa el modo Plan**: El agente primero propone un plan detallado
3. **Revisa el plan**: Asegúrate de que el plan sigue las reglas de COPILOT.md
4. **Aprueba y ejecuta**: El agente aplica los cambios

### Paso 4: Verificar los cambios
```bash
# Compilar el proyecto
cd labs/java-spring-ai
mvn clean compile

# Ejecutar pruebas
mvn test
```

### Paso 5: Optimizar con contexto
Ahora, usa el modo Auto para una tarea más compleja:

1. **Define el objetivo**: "Crear un endpoint REST para crear usuarios con validación y logging"
2. **Incluye contexto**: Selecciona el archivo `UserController.java` y `UserService.java`
3. **Activa el modo Auto**: El agente ejecuta directamente
4. **Verifica**: Revisa los cambios y ejecuta las pruebas

## Recursos de Apoyo
- [LangChain - Harness Patterns](https://python.langchain.com/docs/concepts/#chains)
- [Spring AI - Tool Calling](https://docs.spring.io/spring-ai/reference/api/chatclient.html#_tool_calling)
- [MCP (Model Context Protocol)](https://modelcontextprotocol.io/)

## Checklist de Cierre
- [ ] Entiendo qué es un AI Harness y sus componentes
- [ ] Comprendo la diferencia entre chat tradicional y Agente de IA
- [ ] He creado un archivo COPILOT.md con instrucciones específicas
- [ ] He usado Luna Code en modo Plan para una tarea de refactorización
- [ ] He usado Luna Code en modo Auto para una tarea más compleja
- [ ] He verificado que los cambios compilan y pasan las pruebas
- [ ] He optimizado el flujo de trabajo con contexto y archivos de reglas
