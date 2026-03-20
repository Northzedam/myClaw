# openclaw-ollama

CLI en Python inspirada en OpenClaw que usa un modelo local de Ollama para decidir un comando por vez y pide confirmacion antes de ejecutarlo.

## Caracteristicas

- Usa la API local de Ollama en `http://localhost:11434`
- Propone exactamente un comando por ronda
- Pide aprobacion humana antes de ejecutar cada comando
- Permite editar el comando sugerido antes de correrlo
- Mantiene un historial simple de resultados para la siguiente decision del modelo

## Requisitos

- Python 3.11+
- Ollama corriendo localmente con `ollama serve`
- Un modelo descargado, por ejemplo `ollama pull llama3.1`

## Instalacion

Sin instalar el paquete:

```bash
cd openclaw-ollama
python3 run.py "Inspecciona este directorio y dime que archivos Python hay"
```

Con entorno virtual y paquete editable:

```bash
cd openclaw-ollama
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Uso

```bash
python3 run.py "Inspecciona este directorio y dime que archivos Python hay"
```

Opciones utiles:

```bash
openclaw-ollama "Revisa el estado del repo" --model llama3.1 --max-steps 6
```

Durante cada paso:

- `y` ejecuta el comando sugerido
- `e` permite reemplazarlo por otro
- `n` cancela la ejecucion actual y termina
- `q` termina la sesion

## Como funciona

El modelo recibe:

- el objetivo del usuario
- el historial de comandos aprobados
- `stdout`, `stderr` y el codigo de salida de cada comando

Luego responde en JSON con una de dos acciones:

- `command`: proponer el siguiente comando
- `final`: devolver una conclusion final

## Seguridad

La herramienta no ejecuta nada sin aprobacion explicita del usuario. Aun asi, el modelo puede sugerir comandos peligrosos, por lo que la confirmacion humana sigue siendo el control principal.

## Publicacion en GitHub

El proyecto queda listo para inicializarse como repo Git y publicarse. Si el entorno tiene acceso de red y credenciales validas, basta con crear el remoto y hacer `git push`.
