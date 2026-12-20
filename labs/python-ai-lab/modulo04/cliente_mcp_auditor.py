"""
Cliente MCP para el Agente Auditor de Código.
==============================================

Analogía con Java:
- stdio_client / ClientSession  ≈  RestTemplate / WebClient (consumir APIs remotas)
- session.call_tool()           ≈  Invocar un método @Tool remoto
- session.list_tools()          ≈  Descubrir endpoints disponibles
- session.initialize()          ≈  Handshake / configuración inicial

Conexión estándar: lee OPENAI_BASE_URL, OPENAI_API_KEY y OPENAI_MODEL
desde variables de entorno (valores por defecto: localhost:31415/v1, local-key, auto).
"""

from pathlib import Path
from dotenv import load_dotenv

import asyncio
import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Cargar variables de entorno desde la raíz del proyecto
project_root = Path(__file__).parent.parent.parent
env_path = project_root / '.env'
load_dotenv(dotenv_path=env_path)

# Directorio de prueba (analogía: valor por defecto de application.properties)
DIRECTORIO_PRUEBA = Path(os.getenv("DIRECTORIO_BASE", "/tmp/lab-auditor"))


async def main():
    print("=" * 60)
    print("  CLIENTE MCP - Agente Auditor de Código")
    print("=" * 60)

    # Configurar parámetros del servidor (analogía: URL del servidor REST)
    server_params = StdioServerParameters(
        command="python",
        args=["modulo04/servidor_mcp_auditor.py"]
    )

    # Conectar al servidor MCP (analogía: RestTemplate.exchange() o WebClient)
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:

            # Inicializar sesión (analogía: handshake de conexión)
            await session.initialize()
            print("\n✅ Sesión MCP inicializada")

            # Listar tools disponibles (analogía: descubrir endpoints de un @RestController)
            tools = await session.list_tools()
            print("\n🔧 Tools disponibles:")
            for tool in tools.tools:
                print(f"   - {tool.name}: {tool.description}")

            # Listar resources disponibles (analogía: endpoints GET)
            resources = await session.list_resources()
            print("\n📦 Resources disponibles:")
            for resource in resources.resources:
                print(f"   - {resource.uri}: {resource.name}")

            # Listar prompts disponibles (analogía: plantillas de prompt)
            prompts = await session.list_prompts()
            print("\n📝 Prompts disponibles:")
            for prompt in prompts.prompts:
                print(f"   - {prompt.name}: {prompt.description}")

            # Crear directorio de prueba y archivo de ejemplo
            DIRECTORIO_PRUEBA.mkdir(parents=True, exist_ok=True)
            archivo_prueba = DIRECTORIO_PRUEBA / "Ejemplo.java"
            archivo_prueba.write_text(
                'public class Ejemplo {\n'
                '    private String password = "123456";\n'
                '\n'
                '    public void login() {\n'
                '        String query = "SELECT * FROM users WHERE name = \'" + nombre + "\'";\n'
                '        System.out.println("Password: " + password);\n'
                '    }\n'
                '}\n',
                encoding='utf-8'
            )
            print(f"\n📄 Archivo de prueba creado: {archivo_prueba}")

            # Leer archivo usando la tool (analogía: invocar @Tool remoto)
            print("\n📖 Leyendo archivo con tool 'leer_archivo'...")
            resultado = await session.call_tool(
                "leer_archivo",
                {"ruta": str(archivo_prueba)}
            )
            contenido = resultado.content[0].text
            print(f"   Contenido (primeros 200 chars):\n   {contenido[:200]}...")

            # Detectar vulnerabilidades
            print("\n🔍 Detectando vulnerabilidades con tool 'detectar_vulnerabilidades'...")
            vulns = await session.call_tool(
                "detectar_vulnerabilidades",
                {"contenido": archivo_prueba.read_text(encoding='utf-8')}
            )
            print(f"   Resultado:\n   {vulns.content[0].text}")

            # Detectar deuda técnica
            print("\n📊 Detectando deuda técnica con tool 'detectar_deuda_tecnica'...")
            deuda = await session.call_tool(
                "detectar_deuda_tecnica",
                {"contenido": archivo_prueba.read_text(encoding='utf-8')}
            )
            print(f"   Resultado:\n   {deuda.content[0].text}")

            # Generar informe Markdown
            print("\n📄 Generando informe Markdown con tool 'generar_informe_markdown'...")
            informe = await session.call_tool(
                "generar_informe_markdown",
                {
                    "nombre_archivo": "Ejemplo.java",
                    "vulnerabilidades": vulns.content[0].text,
                    "deuda_tecnica": deuda.content[0].text,
                    "puntuacion": 4
                }
            )
            print(f"\n   Informe generado:\n   {informe.content[0].text}")

            print("\n" + "=" * 60)
            print("  ✅ Lab completado exitosamente")
            print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
