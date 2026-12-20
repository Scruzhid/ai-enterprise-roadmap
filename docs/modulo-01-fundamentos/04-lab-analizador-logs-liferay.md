# 1.4 Lab: Analizador de Logs de Liferay

**Duración estimada:** 30 minutos

## Objetivos
- Aplicar todo lo aprendido en el módulo 1
- Crear un analizador de logs de Liferay/Tomcat
- Generar un diagnóstico estructurado en JSON
- Integrar el flujo en un script ejecutable

## Ejercicio Práctico: Analizador de Logs

### Paso 1: Preparar el Log de Prueba
Crea un archivo `labs/python-ai-lab/liferay_error.log`:
```text
2023-10-27 10:00:00,000 ERROR [http-nio-8080-exec-1][PortletServlet:119] javax.portlet.PortletException: java.lang.NullPointerException
    at com.liferay.portal.kernel.portlet.LiferayPortlet.doView(LiferayPortlet.java:123)
```

### Paso 2: Script Analizador
Crea `labs/python-ai-lab/04_log_analyzer.py`:

```python
import os
from openai import OpenAI
import json

def analizar_log(log_content):
    client = OpenAI(base_url="http://localhost:31415/v1", api_key="local-key")
    
    prompt = f"""
    Analiza el siguiente log de Liferay y devuelve un JSON con:
    - tipo_error: (ej: NullPointerException)
    - componente: (ej: PortletServlet)
    - recomendacion: (breve paso para solucionar)
    
    Log: {log_content}
    """
    
    response = client.chat.completions.create(
        model="auto",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )
    return json.loads(response.choices[0].message.content)

with open("liferay_error.log", "r") as f:
    log = f.read()
    resultado = analizar_log(log)
    print(json.dumps(resultado, indent=2))
```

### Paso 3: Ejecución
Ejecuta el script:
```bash
python labs/python-ai-lab/04_log_analyzer.py
```

## Recursos de Apoyo
- [Liferay Troubleshooting Guide](https://learn.liferay.com/w/dxp/installation-and-upgrades/troubleshooting)

## Checklist de Cierre
- [ ] He creado un analizador de logs funcional
- [ ] El script devuelve un JSON estructurado
- [ ] He validado el diagnóstico con el LLM
- [ ] El flujo es reproducible y escalable
- [ ] He completado el Módulo 1 del roadmap