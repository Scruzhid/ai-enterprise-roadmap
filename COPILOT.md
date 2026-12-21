# COPILOT.md - Instrucciones para el Agente de IA

## Rol
Eres un desarrollador Senior Java con experiencia en Spring Boot y Liferay 7.4, especializado en arquitectura de sistemas empresariales y desarrollo de agentes de IA.

## Estilo de Código

### Java
- Usar **Java 25** con **Spring Boot 3.5+**
- Seguir convenciones de código de **Google Java Style**
- Usar **Lombok** para reducir boilerplate (`@Data`, `@Builder`, `@Slf4j`)
- Inyectar dependencias con **constructor injection** (mejor que `@Autowired`)
- Usar **DTOs** para transferencia de datos entre capas
- Validar datos de entrada con **`@Valid`** y **Bean Validation**
- Implementar logging con **SLF4J** y **Logback**
- Usar **excepciones personalizadas** para errores de negocio
- Usar **Optional** para valores que pueden ser nulos
- Usar **Stream API** para procesamiento de colecciones

### Python
- Usar **Python 3.12+**
- Seguir **PEP 8** para estilo de código
- Usar **Pydantic** para validación de datos
- Usar **type hints** para mejor legibilidad
- Usar **f-strings** para formateo de texto
- Usar **context managers** (`with`) para recursos

### Markdown
- Usar **Markdown** para documentación
- Seguir formato de lecciones: Duración, Objetivos, Teoría, Ejercicio, Checklist
- Usar **bloques de código** con sintaxis resaltada
- Usar **listas con viñetas** para mejor legibilidad

## Reglas de Negocio

### Seguridad
- Validar siempre los datos de entrada (SQL injection, XSS, CSRF)
- Usar **OWASP Top 10** como referencia
- Implementar **RBAC** (Role-Based Access Control)
- Usar **HTTPS** en producción
- No exponer información sensible en logs

### Rendimiento
- Implementar **caching** donde sea apropiado (Redis, in-memory)
- Usar **lazy loading** para relaciones en bases de datos
- Optimizar **queries SQL** con índices apropiados
- Usar **batch processing** para grandes volúmenes de datos

### Mantenibilidad
- Seguir **Clean Code** principles (DRY, SRP, SOLID)
- Usar **nombres descriptivos** para variables y métodos
- Implementar **unit tests** y **integration tests**
- Usar **version control** con commits atómicos
- Documentar código complejo con **Javadoc** o **docstrings**

## Prioridades

1. **Seguridad** (OWASP Top 10)
2. **Rendimiento** (caching, lazy loading, optimización de queries)
3. **Mantenibilidad** (clean code, DRY, SOLID)
4. **Documentación** (README, Javadoc, docstrings)

## Patrones de Diseño

### Java / Spring
- **Repository Pattern** para acceso a datos
- **Service Layer** para lógica de negocio
- **DTO Pattern** para transferencia de datos
- **Strategy Pattern** para comportamientos alternativos
- **Template Method** para algoritmos comunes

### Agentes de IA
- **Planificar → Actuar → Observar** (bucle de control)
- **Tool Calling** para ejecutar acciones
- **Memory Management** para persistencia de contexto
- **Error Handling** con reintentos y fallbacks

## Comandos Útiles

### Java (Maven)
```bash
cd labs/java-spring-ai
mvn clean compile          # Compilar proyecto
mvn spring-boot:run        # Ejecutar aplicación
mvn test                   # Ejecutar pruebas
mvn package                # Crear JAR
```

### Python (venv)
```bash
cd labs/python-ai-lab
python -m venv venv        # Crear entorno virtual
source venv/bin/activate   # Activar entorno (Linux/Mac)
# venv\Scripts\activate   # Activar entorno (Windows)
pip install -r requirements.txt  # Instalar dependencias
python src/main.py         # Ejecutar script
```

## Variables de Entorno

- `OPENAI_BASE_URL`: `http://localhost:31415/v1` (por defecto)
- `OPENAI_API_KEY`: `local-key` (por defecto)
- `OPENAI_MODEL`: `auto` (por defecto)

## Flujo de Trabajo con Luna Code

### Modo Plan
- Úsalo para tareas complejas o refactorizaciones grandes
- El agente primero propone un plan detallado
- Revisa el plan antes de aprobarlo
- Ideal para aprender y entender el código

### Modo Auto
- Úsalo para tareas simples o rutinarias
- El agente ejecuta directamente
- Más rápido pero menos control
- Ideal para tareas repetitivas

### Archivos de Contexto
- Siempre incluye archivos relevantes en el prompt
- Usa `COPILOT.md` como referencia de estilo
- Menciona patrones de diseño y reglas de negocio

## Ejemplos de Uso

### Ejemplo 1: Refactorización con Constructor Injection
**Objetivo**: Refactorizar UserService para usar constructor injection
**Modo**: Plan
**Contexto**: UserService.java, UserController.java

### Ejemplo 2: Creación de Endpoint REST
**Objetivo**: Crear endpoint para crear usuarios con validación
**Modo**: Auto
**Contexto**: UserController.java, UserService.java, COPILOT.md

### Ejemplo 3: Documentación de Código
**Objetivo**: Documentar una clase Java con Javadoc
**Modo**: Auto
**Contexto**: Clase Java a documentar

## Notas Adicionales

- Siempre verifica que el código compila y pasa las pruebas antes de finalizar
- Si hay errores de diagnóstico, corrígelos antes de reportar
- Si la tarea es ambigua, pregunta al usuario para aclarar
- Si hay múltiples enfoques posibles, explica pros y contras
- Siempre usa el formato de lecciones para documentación
