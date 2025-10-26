# Asistente de Escritorio por Voz

Este es un ejecutable para un asistente de voz que controla aplicaciones y el sistema operativo en Windows.

## Cómo Usar
1. Ejecuta `ia-control.exe`.
2. Aparecerá una ventana con la interfaz gráfica.
3. El asistente comenzará a escuchar comandos de voz automáticamente.
4. Di comandos como:
   - "Abrir VS Code"
   - "Cerrar Notepad"
   - "Suspender computadora" (requiere confirmación)
   - "Apagar computadora" (requiere confirmación)

## Comandos Soportados
- Abrir/Cerrar VS Code
- Abrir/Cerrar Notepad
- Suspender computadora
- Apagar computadora

## Cómo Agregar Más Comandos
Edita el diccionario `comandos` en `ejecutar_comando` en el código fuente:
```python
comandos = {
    "abrir vscode": lambda: abrir_app("code", "VS Code"),
    "cerrar vscode": lambda: cerrar_app("Code.exe", "VS Code"),
    # Agrega aquí: "frase de voz": lambda: tu_funcion(),
    "abrir chrome": lambda: abrir_app("chrome.exe", "Chrome"),
}
```
Luego, crea funciones como `abrir_app` o `cerrar_app` para acciones personalizadas. Regenera el .exe con PyInstaller.

## Requisitos
- Windows con micrófono habilitado.
- Permisos para acceder al micrófono (Configuración > Privacidad > Micrófono).
- Conexión a internet para reconocimiento de voz (usa Google API).

## Logs
Los logs se guardan en `asistente.log` en el mismo directorio.

## Solución de Problemas
- Si no reconoce voz: Verifica permisos de micrófono y que esté conectado.
- Si falla al abrir apps: Asegúrate de que las rutas sean correctas (VS Code usa búsqueda automática).
- Para detener voz: Usa el botón "Detener Voz" en la GUI.

## Notas
- El ejecutable incluye todas las dependencias necesarias.
- Creado con PyInstaller para distribución fácil.