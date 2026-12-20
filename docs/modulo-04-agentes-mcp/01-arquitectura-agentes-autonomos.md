# 01 - Arquitectura de Agentes Autónomos

**Duración estimada:** 25 minutos
**Nivel:** Intermedio

---

## 🎯 Objetivos

- Diferenciar flujos lineales (workflows) de agentes autónomos
- Comprender patrones ReAct, Plan-and-Execute y Reflection
- Entender límites de iteración y prevención de bucles infinitos
- Diseñar agentes con objetivos claros y control de ejecución

---

## 📚 Teoría: Agentes vs Workflows

### 1.1 Flujos Lineales (Workflows)

Un **workflow** es una secuencia predefinida de pasos:

```java
// Workflow lineal en Spring AI
ChatClient chatClient = ChatClient.builder(openAiChatModel)
    .defaultSystem("Eres un asistente técnico")
    .build();

// Paso 1: Analizar problema
String analysis = chatClient.prompt()
    .user("Analiza este código: " + codigo)
    .call()
    .content();

// Paso 2: Generar solución
String solucion = chatClient.prompt()
    .user("Genera una solución basada en: " + analysis)
    .call()
    .content();

// Paso 3: Validar resultado
String validacion = chatClient.prompt()
    .user("Valida esta solución: " + solucion)
    .call()
    .content();
```

**Ventajas:**
- Predecible y controlable
- Fácil de debuggear
- No requiere memoria de estado compleja

**Desventajas:**
- Rígido ante cambios
- No puede adaptarse a situaciones inesperadas
- No aprende de errores

---

### 1.2 Agentes Autónomos

Un **agente** tiene:
1. **Percepción** (lea el entorno)
2. **Decisión** (elija qué hacer)
3. **Acción** (ejecute una herramienta)
4. **Reflexión** (evalúe el resultado)

#### Patrón ReAct (Reasoning + Acting)

```java
// Ejemplo conceptual de agente ReAct
public class AgenteReAct {

    private static final int MAX_ITERACIONES = 5;

    public String ejecutar(String objetivo) {
        String estado = objetivo;
        int iteracion = 0;

        while (iteracion < MAX_ITERACIONES) {
            // 1. Pensar (Thought)
            String thought = chatClient.prompt()
                .system("Analiza el estado actual y decide qué hacer")
                .user("Estado: " + estado + "\nObjetivo: " + objetivo)
                .call()
                .content();

            // 2. Actuar (Action)
            String accion = extraerAccion(thought);

            if (accion.equals("FIN")) {
                return "Agente completó la tarea";
            }

            // Ejecutar acción
            String resultado = ejecutarAccion(accion);

            // 3. Observar (Observation)
            estado = thought + "\n" + resultado;

            iteracion++;
        }

        return "Agente alcanzó límite de iteraciones";
    }

    private String extraerAccion(String thought) {
        // Lógica para extraer la acción del pensamiento
        // Ejemplo: "ACTION: leer_archivo" -> "leer_archivo"
        return thought.split(":")[1].trim();
    }

    private String ejecutarAccion(String accion) {
        // Lógica para ejecutar la acción
        return "Resultado de " + accion;
    }
}
```

**Analogía con Java:**
- `while` = bucle de iteración del agente
- `thought` = decisión del agente (como un método `decidir()`)
- `accion` = llamada a una herramienta (como invocar un método `ejecutarAccion()`)
- `resultado` = respuesta de la herramienta (como un `return`)

---

### 1.3 Patrón Plan-and-Execute

```java
public class AgentePlanAndExecute {

    public String ejecutar(String objetivo) {
        // 1. Planificar
        String plan = chatClient.prompt()
            .system("Crea un plan paso a paso para: " + objetivo)
            .call()
            .content();

        List<String> pasos = parsearPlan(plan);

        // 2. Ejecutar paso a paso
        String resultado = "";
        for (String paso : pasos) {
            resultado = chatClient.prompt()
                .user("Ejecuta este paso: " + paso + "\nResultado anterior: " + resultado)
                .call()
                .content();
        }

        return resultado;
    }

    private List<String> parsearPlan(String plan) {
        // Parsear el plan en pasos individuales
        // Ejemplo: "1. Leer archivo\n2. Analizar código\n3. Generar informe"
        return Arrays.asList(plan.split("\n"));
    }
}
```

**Diferencia con ReAct:**
- **ReAct:** Decide en cada paso qué hacer (reactivo)
- **Plan-and-Execute:** Planifica todo al principio (proactivo)

---

### 1.4 Patrón Reflection

```java
public class AgenteConReflexion {

    public String ejecutar(String objetivo) {
        String resultado = "";

        while (true) {
            // 1. Ejecutar tarea
            resultado = chatClient.prompt()
                .user("Ejecuta: " + objetivo)
                .call()
                .content();

            // 2. Reflexionar sobre el resultado
            String reflexion = chatClient.prompt()
                .system("Evalúa si el resultado cumple el objetivo")
                .user("Resultado: " + resultado + "\nObjetivo: " + objetivo)
                .call()
                .content();

            // 3. Corregir si es necesario
            if (reflexion.toLowerCase().contains("necesita corrección")) {
                objetivo = "Corrige: " + resultado + "\n" + reflexion;
            } else {
                return resultado;
            }
        }
    }
}
```

**Ventajas:**
- Autocorrección continua
- Mejora iterativamente el resultado

**Desventajas:**
- Más costoso en tokens
- Puede entrar en bucles si el LLM no aprende

---

## 🛠️ Ejercicio Práctico: Agente de Auditoría de Código

### Objetivo
Crear un agente que:
1. Lea archivos de código
2. Detecte problemas potenciales
3. Genere un informe estructurado

### Paso 1: Crear la clase AgenteAuditor

```java
package com.example.agentes;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.model.ChatModel;
import org.springframework.stereotype.Component;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

@Component
public class AgenteAuditor {

    private final ChatClient chatClient;
    private static final int MAX_ITERACIONES = 3;

    public AgenteAuditor(ChatModel chatModel) {
        this.chatClient = ChatClient.builder(chatModel)
            .defaultSystem("""
                Eres un auditor de código Java experto.
                Tu objetivo es analizar código y detectar:
                - Problemas de seguridad
                - Deuda técnica
                - Violaciones de mejores prácticas
                """)
            .build();
    }

    public String auditarProyecto(Path directorioProyecto) throws Exception {
        List<String> archivos = encontrarArchivosJava(directorioProyecto);
        String resultado = "";

        for (String archivo : archivos) {
            String contenido = Files.readString(Path.of(archivo));
            resultado += auditarArchivo(archivo, contenido);
        }

        return resultado;
    }

    private String auditarArchivo(String ruta, String contenido) {
        String prompt = """
            Analiza este archivo Java y genera un informe en formato Markdown:

            **Archivo:** %s

            ## Problemas Detectados
            (lista de problemas con severidad: CRÍTICO, ALTO, MEDIO, BAJO)

            ## Recomendaciones
            (lista de mejoras)

            ## Deuda Técnica
            (indica si hay deuda técnica y qué tipo)
            """.formatted(ruta);

        return chatClient.prompt()
            .user(prompt)
            .call()
            .content();
    }

    private List<String> encontrarArchivosJava(Path directorio) throws Exception {
        List<String> archivos = new ArrayList<>();
        Files.walk(directorio)
            .filter(p -> p.toString().endsWith(".java"))
            .forEach(p -> archivos.add(p.toString()));
        return archivos;
    }
}
```

### Paso 2: Crear servicio para ejecutar el agente

```java
package com.example.agentes;

import org.springframework.stereotype.Service;
import java.nio.file.Path;

@Service
public class ServicioAuditoria {

    private final AgenteAuditor agenteAuditor;

    public ServicioAuditoria(AgenteAuditor agenteAuditor) {
        this.agenteAuditor = agenteAuditor;
    }

    public String ejecutarAuditoria(Path directorio) {
        try {
            return agenteAuditor.auditarProyecto(directorio);
        } catch (Exception e) {
            return "Error en la auditoría: " + e.getMessage();
        }
    }
}
```

### Paso 3: Crear controlador REST

```java
package com.example.agentes;

import org.springframework.web.bind.annotation.*;
import java.nio.file.Path;

@RestController
@RequestMapping("/api/auditor")
public class ControladorAuditor {

    private final ServicioAuditoria servicioAuditoria;

    public ControladorAuditor(ServicioAuditoria servicioAuditoria) {
        this.servicioAuditoria = servicioAuditoria;
    }

    @PostMapping("/auditar")
    public String auditar(@RequestParam String directorio) {
        return servicioAuditoria.ejecutarAuditoria(Path.of(directorio));
    }
}
```

---

## 📊 Comparación de Patrones

| Patrón | Reactividad | Planificación | Costo | Uso recomendado |
|--------|-------------|---------------|-------|-----------------|
| **Workflow** | No | Todo al inicio | Bajo | Flujos simples |
| **ReAct** | Alta | En cada paso | Medio | Agentes adaptativos |
| **Plan-and-Execute** | Baja | Todo al inicio | Medio | Agentes predecibles |
| **Reflection** | Alta | Continua | Alto | Agentes que aprenden |

---

## 🔒 Prevención de Bucles Infinitos

### Estrategia 1: Límite de iteraciones

```java
private static final int MAX_ITERACIONES = 5;

while (iteracion < MAX_ITERACIONES) {
    // Lógica del agente
    iteracion++;
}
```

### Estrategia 2: Detección de bucles

```java
private Set<String> historialEstados = new HashSet<>();

public String ejecutar(String objetivo) {
    String estado = objetivo;

    while (true) {
        // Detectar bucle
        if (historialEstados.contains(estado)) {
            return "El agente entró en un bucle infinito";
        }

        historialEstados.add(estado);

        // Lógica del agente
        String nuevoEstado = procesarEstado(estado);

        if (nuevoEstado.equals(estado)) {
            return "El agente no pudo avanzar";
        }

        estado = nuevoEstado;
    }
}
```

### Estrategia 3: Timeout

```java
public String ejecutar(String objetivo) throws InterruptedException {
    ExecutorService executor = Executors.newSingleThreadExecutor();
    Future<String> future = executor.submit(() -> {
        // Lógica del agente
        return ejecutarAgente(objetivo);
    });

    try {
        return future.get(30, TimeUnit.SECONDS); // 30 segundos máximo
    } catch (TimeoutException e) {
        future.cancel(true);
        return "El agente excedió el tiempo límite";
    } finally {
        executor.shutdown();
    }
}
```

---

## 📝 Checklist de Cierre

- [ ] Entendido la diferencia entre workflows y agentes
- [ ] Comprendido los patrones ReAct, Plan-and-Execute y Reflection
- [ ] Creado la clase `AgenteAuditor` con límite de iteraciones
- [ ] Ejecutado el agente sobre un proyecto Java de prueba
- [ ] Verificado que el agente genera informes estructurados
- [ ] Implementado prevención de bucles infinitos

---

## 📚 Recursos de Apoyo

- **HolaMundo:** Tutorial sobre agentes autónomos
- **MoureDev:** Curso de agentes con LangChain
- **Spring AI Docs:** [Function Calling](https://docs.spring.io/spring-ai/reference/api/chatclient.html#function-calling)

---

## 🎓 Próxima Lección

**02 - Tool Calling Avanzado en Java** - Diseño de herramientas seguras y tipadas con Spring AI
