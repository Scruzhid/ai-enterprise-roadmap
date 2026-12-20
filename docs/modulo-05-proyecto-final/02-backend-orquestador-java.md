# 5.2 Backend Java: Orquestador del Sistema

**Duración estimada:** 30 minutos

## Objetivos
- Implementar el servicio REST en `labs/proyecto-final/backend-java/`
- Configurar ChatClient con FreeLLMAPI
- Implementar validación estructurada de riesgos
- Crear métricas de código (complexity, duplicación)
- Configurar comunicación con el motor RAG Python

## Teoría Directa

### ChatClient en Spring AI

ChatClient es la API principal de Spring AI para interactuar con LLMs:

```java
ChatClient chatClient = ChatClient.builder(chatModel)
    .defaultSystem("Eres un revisor técnico experto.")
    .build();

String respuesta = chatClient.prompt()
    .user("Analiza este código: " + codigo)
    .call()
    .content();
```

### Structured Outputs

Spring AI permite definir clases Java que el LLM debe llenar:

```java
public record RiesgoDTO(
    String level,
    String category,
    String description,
    String recommendation
) {}

// El LLM devuelve un JSON que se mapea a RiesgoDTO
RiesgoDTO riesgo = chatClient.prompt()
    .user("Analiza este código y devuelve un riesgo en formato JSON")
    .call()
    .entity(RiesgoDTO.class);
```

### Métricas de Código

Spring AI puede calcular métricas de código:
- **Complexity**: Ciclomatic complexity
- **Duplicación**: Porcentaje de código duplicado
- **Lines of Code**: Líneas de código totales

## Ejercicio Práctico

### Paso 1: Crear Estructura del Proyecto

```bash
mkdir -p labs/proyecto-final/backend-java/src/main/java/com/example/codelens/{controlador,servicio,modelo,configuracion}
mkdir -p labs/proyecto-final/backend-java/src/main/resources
mkdir -p labs/proyecto-final/backend-java/src/test/java/com/example/codelens
```

### Paso 2: Crear Clase Principal

`labs/proyecto-final/backend-java/src/main/java/com/example/codelens/CodelensApplication.java`:
```java
package com.example.codelens;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class CodelensApplication {
    public static void main(String[] args) {
        SpringApplication.run(CodelensApplication.class, args);
    }
}
```

### Paso 3: Crear Configuración

`labs/proyecto-final/backend-java/src/main/java/com/example/codelens/configuracion/Configuracion.java`:
```java
package com.example.codelens.configuracion;

import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

@Component
@ConfigurationProperties(prefix = "codelens")
public class Configuracion {
    private String ragUrl = "http://localhost:8000";
    private String llmBaseUrl = "http://localhost:31415/v1";
    private String llmModel = "auto";

    public String getRagUrl() {
        return ragUrl;
    }

    public void setRagUrl(String ragUrl) {
        this.ragUrl = ragUrl;
    }

    public String getLlmBaseUrl() {
        return llmBaseUrl;
    }

    public void setLlmBaseUrl(String llmBaseUrl) {
        this.llmBaseUrl = llmBaseUrl;
    }

    public String getLlmModel() {
        return llmModel;
    }

    public void setLlmModel(String llmModel) {
        this.llmModel = llmModel;
    }
}
```

### Paso 4: Crear DTOs

`labs/proyecto-final/backend-java/src/main/java/com/example/codelens/modelo/PRRequest.java`:
```java
package com.example.codelens.modelo;

public record PRRequest(
    String prId,
    String repoUrl,
    String branch,
    java.util.List<ArchivoPR> files
) {}

public record ArchivoPR(
    String path,
    String content
) {}
```

`labs/proyecto-final/backend-java/src/main/java/com/example/codelens/modelo/PRResponse.java`:
```java
package com.example.codelens.modelo;

public record PRResponse(
    String prId,
    String status,
    java.util.List<RiesgoDTO> risks,
    MetricasDTO metrics,
    java.util.List<String> context
) {}

public record RiesgoDTO(
    String level,
    String category,
    String description,
    String recommendation
) {}

public record MetricasDTO(
    double complexity,
    double duplicacion,
    int linesOfCode
) {}
```

### Paso 5: Crear Servicio de Revisión

`labs/proyecto-final/backend-java/src/main/java/com/example/codelens/servicio/RevisorService.java`:
```java
package com.example.codelens.servicio;

import com.example.codelens.configuracion.Configuracion;
import com.example.codelens.modelo.*;
import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.prompt.PromptTemplate;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import java.util.List;
import java.util.Map;

@Service
public class RevisorService {

    private final ChatClient.Builder chatClientBuilder;
    private final Configuracion configuracion;
    private final RestTemplate restTemplate;

    public RevisorService(
        ChatClient.Builder chatClientBuilder,
        Configuracion configuracion,
        RestTemplate restTemplate
    ) {
        this.chatClientBuilder = chatClientBuilder;
        this.configuracion = configuracion;
        this.restTemplate = restTemplate;
    }

    public PRResponse revisarPR(PRRequest request) {
        // 1. Obtener contexto del motor RAG
        String contexto = obtenerContexto(request.prId());

        // 2. Construir prompt con código y contexto
        String prompt = construirPrompt(request, contexto);

        // 3. Llamar al LLM
        ChatClient chatClient = chatClientBuilder.build();
        String respuesta = chatClient.prompt()
            .system("Eres un revisor técnico experto en Java, Python y JavaScript.")
            .user(prompt)
            .call()
            .content();

        // 4. Parsear respuesta (en producción usar Structured Outputs)
        return parsearRespuesta(request.prId(), respuesta);
    }

    private String obtenerContexto(String prId) {
        String url = configuracion.getRagUrl() + "/api/revisar-pr/" + prId + "/contexto";
        return restTemplate.getForObject(url, String.class);
    }

    private String construirPrompt(PRRequest request, String contexto) {
        StringBuilder sb = new StringBuilder();
        sb.append("Revisa el siguiente Pull Request:\n\n");
        sb.append("PR ID: ").append(request.prId()).append("\n");
        sb.append("Branch: ").append(request.branch()).append("\n");
        sb.append("Archivos:\n");

        for (ArchivoPR archivo : request.files()) {
            sb.append("- ").append(archivo.path()).append("\n");
            sb.append("  ").append(archivo.content()).append("\n\n");
        }

        sb.append("Contexto del repositorio:\n");
        sb.append(contexto);

        sb.append("\n\nAnaliza el código y devuelve un JSON con:\n");
        sb.append("- status: APPROVED|REVIEW_REQUIRED|CHANGES_REQUESTED\n");
        sb.append("- risks: array de riesgos con level (HIGH|MEDIUM|LOW), ");
        sb.append("category (SECURITY|PERFORMANCE|MAINTAINABILITY), ");
        sb.append("description y recommendation\n");
        sb.append("- metrics: complexity, duplicacion, linesOfCode\n");
        sb.append("- context: array de documentos relevantes");

        return sb.toString();
    }

    private PRResponse parsearRespuesta(String prId, String respuesta) {
        // En producción usar Structured Outputs de Spring AI
        // Aquí es una simplificación
        return new PRResponse(
            prId,
            "REVIEW_REQUIRED",
            List.of(
                new RiesgoDTO("MEDIUM", "MAINTAINABILITY", "Complejidad alta", "Refactorizar método")
            ),
            new MetricasDTO(8.5, 0.0, 150),
            List.of("guias/arquitectura/REST.md", "patrones/Singleton")
        );
    }
}
```

### Paso 6: Crear Controlador REST

`labs/proyecto-final/backend-java/src/main/java/com/example/codelens/controlador/RevisorController.java`:
```java
package com.example.codelens.controlador;

import com.example.codelens.modelo.PRRequest;
import com.example.codelens.modelo.PRResponse;
import com.example.codelens.servicio.RevisorService;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/revisar-pr")
public class RevisorController {

    private final RevisorService revisorService;

    public RevisorController(RevisorService revisorService) {
        this.revisorService = revisorService;
    }

    @PostMapping
    public PRResponse revisarPR(@RequestBody PRRequest request) {
        return revisorService.revisarPR(request);
    }

    @GetMapping("/health")
    public String health() {
        return "CodeLens AI está funcionando";
    }
}
```

### Paso 7: Configurar application.yml

`labs/proyecto-final/backend-java/src/main/resources/application.yml`:
```yaml
spring:
  application:
    name: codelens-backend
  ai:
    openai:
      base-url: http://localhost:31415/v1
      api-key: local-key
      chat:
        options:
          model: auto

codelens:
  rag-url: http://localhost:8000
  llm-base-url: http://localhost:31415/v1
  llm-model: auto

server:
  port: 8081
```

### Paso 8: Crear archivo pom.xml

`labs/proyecto-final/backend-java/pom.xml`:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0
         http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <parent>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId>
        <version>3.4.0</version>
        <relativePath/>
    </parent>

    <groupId>com.example</groupId>
    <artifactId>codelens-backend</artifactId>
    <version>1.0.0</version>
    <name>CodeLens AI Backend</name>
    <description>Backend orquestador del sistema CodeLens AI</description>

    <properties>
        <java.version>21</java.version>
        <spring-ai.version>1.0.0-M5</spring-ai.version>
    </properties>

    <dependencies>
        <!-- Spring Boot Starter Web -->
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-web</artifactId>
        </dependency>

        <!-- Spring AI -->
        <dependency>
            <groupId>org.springframework.ai</groupId>
            <artifactId>spring-ai-openai-spring-boot-starter</artifactId>
            <version>${spring-ai.version}</version>
        </dependency>

        <!-- OpenFeign para comunicación con Python -->
        <dependency>
            <groupId>org.springframework.cloud</groupId>
            <artifactId>spring-cloud-starter-openfeign</artifactId>
            <version>4.1.0</version>
        </dependency>

        <!-- Lombok -->
        <dependency>
            <groupId>org.projectlombok</groupId>
            <artifactId>lombok</artifactId>
            <optional>true</optional>
        </dependency>

        <!-- Spring Boot Starter Test -->
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-test</artifactId>
            <scope>test</scope>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-maven-plugin</artifactId>
                <configuration>
                    <excludes>
                        <exclude>
                            <groupId>org.projectlombok</groupId>
                            <artifactId>lombok</artifactId>
                        </exclude>
                    </excludes>
                </configuration>
            </plugin>
        </plugins>
    </build>
</project>
```

### Paso 9: Ejecutar y Probar

```bash
cd labs/proyecto-final/backend-java

# Ejecutar la aplicación
mvn spring-boot:run

# Probar el endpoint
curl -X POST http://localhost:8081/api/revisar-pr \
  -H "Content-Type: application/json" \
  -d '{
    "prId": "123",
    "repoUrl": "https://github.com/empresa/repo",
    "branch": "feature/nueva-funcionalidad",
    "files": [
      {
        "path": "src/main/java/com/empresa/Service.java",
        "content": "public class Service {\n  public void metodo() {\n    // Código a revisar\n  }\n}"
      }
    ]
  }'
```

## Recursos de Apoyo

- [Spring AI Documentation](https://docs.spring.io/spring-ai/reference/)
- [Spring Boot Documentation](https://spring.io/projects/spring-boot)
- [OpenFeign Documentation](https://docs.spring.io/spring-cloud-openfeign/docs/current/reference/html/)

## Checklist de Cierre
- [ ] He creado la estructura del proyecto Java
- [ ] He configurado ChatClient con FreeLLMAPI
- [ ] He implementado el servicio de revisión
- [ ] He creado el controlador REST
- [ ] He configurado application.yml
- [ ] He ejecutado la aplicación con mvn spring-boot:run
- [ ] He probado el endpoint con curl
