# 1.3 Structured Outputs: JSON Estricto

**Duración estimada:** 30 minutos

## Objetivos
- Obtener respuestas estructuradas (JSON) de los LLMs
- Usar Pydantic en Python para validación de esquemas
- Usar BeanOutputConverter en Spring AI para mapeo a objetos Java
- Garantizar la integridad de los datos en sistemas agénticos

## Teoría Directa

### ¿Por qué Structured Outputs?
Para integrar LLMs en sistemas empresariales, necesitamos que la salida sea procesable automáticamente (JSON), no texto libre.

### Pydantic (Python)
Permite definir modelos de datos que el LLM debe seguir.

### BeanOutputConverter (Spring AI)
Convierte automáticamente la respuesta del LLM en un POJO de Java.

## Ejercicio Práctico

### Paso 1: Definición de Esquema en Python
Crea `labs/python-ai-lab/03_structured_output.py`:

```python
from pydantic import BaseModel, Field
from openai import OpenAI
import json

class DiagnosticoError(BaseModel):
    codigo_error: str = Field(description="Código de error detectado")
    severidad: str = Field(description="Alta, Media o Baja")
    descripcion: str = Field(description="Breve explicación del error")

client = OpenAI(base_url="http://localhost:31415/v1", api_key="local-key")

response = client.chat.completions.create(
    model="auto",
    messages=[
        {"role": "system", "content": "Eres un experto en logs. Responde siempre en formato JSON."},
        {"role": "user", "content": "Analiza este log: 'java.lang.NullPointerException en Liferay'"}
    ],
    response_format={"type": "json_object"}
)

data = json.loads(response.choices[0].message.content)
diagnostico = DiagnosticoError(**data)
print(f"Error: {diagnostico.codigo_error}, Severidad: {diagnostico.severidad}")
```

### Paso 2: Implementación en Java
Usa `BeanOutputConverter` en Spring AI:

```java
public record DiagnosticoError(String codigoError, String severidad, String descripcion) {}

BeanOutputConverter<DiagnosticoError> converter = 
    new BeanOutputConverter<>(DiagnosticoError.class);

String prompt = "Analiza este log: 'java.lang.NullPointerException en Liferay'. " 
                + converter.getFormat();

String response = chatClient.prompt(prompt).call().content();
DiagnosticoError resultado = converter.convert(response);
```

## Recursos de Apoyo
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Spring AI - Output Converters](https://docs.spring.io/spring-ai/reference/api/chat/output-parser.html)

## Checklist de Cierre
- [ ] Entiendo la importancia de los Structured Outputs
- [ ] He implementado un modelo Pydantic para validación
- [ ] He usado BeanOutputConverter en Java
- [ ] He verificado que el LLM devuelve JSON válido
- [ ] Los ejemplos se ejecutan correctamente con FreeLLMAPI