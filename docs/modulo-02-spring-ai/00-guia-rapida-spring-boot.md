# 0.0 Guía Rápida de Spring Boot para Desarrolladores Java

**Duración estimada:** 25 minutos

## Objetivos
- Comprender qué es Spring Boot frente a Java tradicional/servlets
- Entender la estructura de carpetas de un proyecto Spring Boot
- Aprender inyección de dependencias (@Service, @RestController, constructor injection)
- Configurar la aplicación en application.yml
- Crear endpoints REST con @GetMapping, @PostMapping
- Arrancar la aplicación con `mvn spring-boot:run`

## Teoría Directa

### ¿Qué es Spring Boot?

**Spring Boot** es un framework que simplifica la creación de aplicaciones Spring independientes. A diferencia de Java tradicional (Servlets + XML), Spring Boot:
- No requiere configuración XML compleja
- Configura automáticamente los beans necesarios
- Incluye un servidor embebido (Tomcat, Jetty, Undertow)
- Ofrece "opinión" sobre cómo estructurar una aplicación

**Analogía con Java tradicional:**
- Java tradicional: Configuración manual en `web.xml` + múltiples archivos XML
- Spring Boot: Configuración mínima en `application.yml` + anotaciones

### Estructura de Carpetas

```
src/
├── main/
│   ├── java/
│   │   └── com/
│   │       └── example/
│   │           └── miapp/
│   │               ├── MiAplicacion.java          # Clase principal
│   │               ├── controlador/               # Controladores REST
│   │               │   └── MiControlador.java
│   │               ├── servicio/                  # Lógica de negocio
│   │               │   └── MiServicio.java
│   │               └── modelo/                    # DTOs y entidades
│   │                   └── MiModelo.java
│   └── resources/
│       ├── application.yml                        # Configuración
│       └── static/                                # Archivos estáticos
└── test/
    └── java/
        └── com/example/miapp/
            └── MiAplicacionTest.java
```

### Inyección de Dependencias

Spring usa **constructor injection** (recomendado):

```java
@Service
public class MiServicio {
    private final OtroServicio otroServicio;

    // Constructor injection - Spring inyecta OtroServicio automáticamente
    public MiServicio(OtroServicio otroServicio) {
        this.otroServicio = otroServicio;
    }

    public String hacerAlgo() {
        return otroServicio.metodo();
    }
}
```

**Analogía con Java tradicional:**
- Java tradicional: `new MiServicio()` en cada lugar
- Spring: Spring crea los objetos y los inyecta donde se necesitan

### Anotaciones Clave

| Anotación | Propósito |
|-----------|-----------|
| `@SpringBootApplication` | Marca la clase principal de la aplicación |
| `@Service` | Marca clases de lógica de negocio |
| `@RestController` | Marca clases que exponen endpoints REST |
| `@GetMapping` | Mapea GET a un método |
| `@PostMapping` | Mapea POST a un método |
| `@Autowired` | Inyección de dependencias (reemplazado por constructor injection) |
| `@Value` | Inyección de valores desde application.yml |

### Configuración en application.yml

```yaml
spring:
  application:
    name: mi-aplicacion
  ai:
    openai:
      base-url: http://localhost:31415/v1
      api-key: local-key
      chat:
        options:
          model: auto

server:
  port: 8080
```

### Endpoints REST

```java
@RestController
@RequestMapping("/api/miapp")
public class MiControlador {

    private final MiServicio miServicio;

    public MiControlador(MiServicio miServicio) {
        this.miServicio = miServicio;
    }

    // GET /api/miapp/hola
    @GetMapping("/hola")
    public String hola() {
        return miServicio.saludar();
    }

    // GET /api/miapp/usuario?nombre=Juan
    @GetMapping("/usuario")
    public String obtenerUsuario(@RequestParam String nombre) {
        return miServicio.obtenerUsuario(nombre);
    }

    // POST /api/miapp/usuario
    @PostMapping("/usuario")
    public String crearUsuario(@RequestBody Usuario usuario) {
        return miServicio.crearUsuario(usuario);
    }
}
```

## Ejercicio Práctico

### Paso 1: Crear Proyecto Spring Boot

```bash
# Usar Spring Initializr (https://start.spring.io/)
# O con Maven:
mvn archetype:generate \
  -DgroupId=com.example \
  -DartifactId=mi-aplicacion \
  -DarchetypeArtifactId=maven-archetype-quickstart \
  -DinteractiveMode=false
```

### Paso 2: Estructurar el Proyecto

Crea la estructura de carpetas:
```bash
mkdir -p src/main/java/com/example/miapp/{controlador,servicio,modelo}
mkdir -p src/main/resources
```

### Paso 3: Crear Clase Principal

`src/main/java/com/example/miapp/MiAplicacion.java`:
```java
package com.example.miapp;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class MiAplicacion {
    public static void main(String[] args) {
        SpringApplication.run(MiAplicacion.class, args);
    }
}
```

### Paso 4: Crear Modelo

`src/main/java/com/example/miapp/modelo/Usuario.java`:
```java
package com.example.miapp.modelo;

public record Usuario(String nombre, String email) {
}
```

### Paso 5: Crear Servicio

`src/main/java/com/example/miapp/servicio/MiServicio.java`:
```java
package com.example.miapp.servicio;

import org.springframework.stereotype.Service;

@Service
public class MiServicio {

    public String saludar() {
        return "¡Hola desde Spring Boot!";
    }

    public String obtenerUsuario(String nombre) {
        return String.format("Usuario: %s", nombre);
    }

    public String crearUsuario(Usuario usuario) {
        return String.format("Usuario creado: %s (%s)", usuario.nombre(), usuario.email());
    }
}
```

### Paso 6: Crear Controlador

`src/main/java/com/example/miapp/controlador/MiControlador.java`:
```java
package com.example.miapp.controlador;

import com.example.miapp.modelo.Usuario;
import com.example.miapp.servicio.MiServicio;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/miapp")
public class MiControlador {

    private final MiServicio miServicio;

    public MiControlador(MiServicio miServicio) {
        this.miServicio = miServicio;
    }

    @GetMapping("/hola")
    public String hola() {
        return miServicio.saludar();
    }

    @GetMapping("/usuario")
    public String obtenerUsuario(@RequestParam String nombre) {
        return miServicio.obtenerUsuario(nombre);
    }

    @PostMapping("/usuario")
    public String crearUsuario(@RequestBody Usuario usuario) {
        return miServicio.crearUsuario(usuario);
    }
}
```

### Paso 7: Configurar application.yml

`src/main/resources/application.yml`:
```yaml
server:
  port: 8080
```

### Paso 8: Ejecutar la Aplicación

```bash
cd mi-aplicacion
mvn spring-boot:run
```

### Paso 9: Probar los Endpoints

```bash
# GET /api/miapp/hola
curl http://localhost:8080/api/miapp/hola

# GET /api/miapp/usuario?nombre=Juan
curl "http://localhost:8080/api/miapp/usuario?nombre=Juan"

# POST /api/miapp/usuario
curl -X POST http://localhost:8080/api/miapp/usuario \
  -H "Content-Type: application/json" \
  -d '{"nombre":"Juan","email":"juan@example.com"}'
```

## Recursos de Apoyo

- [Spring Boot Documentation](https://spring.io/projects/spring-boot)
- [MoureDev - Spring Boot 3.4](https://mouredev.com/spring-boot-3.4)
- [Spring Initializr](https://start.spring.io/)

## Checklist de Cierre
- [ ] Entiendo la diferencia entre Spring Boot y Java tradicional
- [ ] He creado una estructura de carpetas correcta
- [ ] He usado constructor injection para inyección de dependencias
- [ ] He configurado application.yml
- [ ] He creado endpoints REST con @GetMapping y @PostMapping
- [ ] He ejecutado la aplicación con mvn spring-boot:run
- [ ] He probado los endpoints con curl
