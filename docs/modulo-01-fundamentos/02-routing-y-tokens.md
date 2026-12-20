# 1.2 Routing y Gestión de Tokens: Contexto y Fallbacks

**Duración estimada:** 30 minutos

## Objetivos
- Aprender a gestionar el contexto de la conversación
- Implementar estrategias de fallback para alta disponibilidad
- Gestionar límites de tokens y rate limits
- Optimizar el uso de FreeLLMAPI

## Teoría Directa

### Gestión de Contexto
Los LLMs no tienen memoria propia. Debemos enviar el historial de la conversación en cada petición.
- **Ventana de contexto**: Límite máximo de tokens que el modelo puede procesar.
- **Truncamiento**: Si el historial excede la ventana, debemos eliminar los mensajes más antiguos.

### Estrategias de Fallback
En entornos empresariales, la disponibilidad es crítica.
- **Circuit Breaker**: Si el servicio falla, detener peticiones temporalmente.
- **Retry Policy**: Reintentar peticiones con backoff exponencial.
- **Multi-model/Multi-provider**: Cambiar a un modelo secundario si el principal falla.

## Ejercicio Práctico

### Paso 1: Gestión de Historial en Python
Crea `labs/python-ai-lab/02_context_management.py`:

```python
import os
from openai import OpenAI

client = OpenAI(base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:31415/v1"), api_key="local-key")

history = [
    {"role": "system", "content": "Eres un asistente técnico de Liferay."}
]

def chat(user_input):
    history.append({"role": "user", "content": user_input})
    
    # Limitar historial a los últimos 5 mensajes para no exceder tokens
    if len(history) > 6:
        history.pop(1) # Mantiene el system prompt
        
    response = client.chat.completions.create(
        model="auto",
        messages=history
    )
    
    answer = response.choices[0].message.content
    history.append({"role": "assistant", "content": answer})
    return answer

print(chat("Hola, tengo un error en Liferay."))
print(chat("¿Qué información necesitas para diagnosticarlo?"))
```

### Paso 2: Implementación de Fallback en Java
En Spring AI, podemos configurar un `ChatClient` con políticas de reintento usando `Resilience4j`.

```java
// Ejemplo conceptual de configuración de reintento
@Bean
public ChatClient chatClient(ChatClient.Builder builder) {
    return builder
        .defaultAdvisors(new RetryAdvisor(Retry.ofDefaults("llm-retry")))
        .build();
}
```

## Recursos de Apoyo
- [Documentación OpenAI - Rate Limits](https://platform.openai.com/docs/guides/rate-limits)
- [Resilience4j Documentation](https://resilience4j.readme.io/)

## Checklist de Cierre
- [ ] Entiendo cómo gestionar el historial de conversación
- [ ] He implementado una lógica de truncamiento de historial
- [ ] Conozco las estrategias de fallback para entornos empresariales
- [ ] He configurado un ejemplo de reintento en Java
- [ ] Los ejemplos se ejecutan correctamente con FreeLLMAPI