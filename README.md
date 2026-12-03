# propuesta-obra

Skill para preparar una propuesta preliminar de obra desde fotografías, croquis y ortofotos. Produce el análisis anotado, fotomontajes rotulados, lámina A3 en PDF y PowerPoint, plano vectorial y memoria para Ingeniería. Los materiales de terreno y la configuración de cada faena se guardan localmente.

## Instalar en Windows

Desde PowerShell, con Python 3.11 o posterior y Git:

```powershell
$skill = Join-Path $env:USERPROFILE '.agents/skills/propuesta-obra'
git clone https://github.com/pabloguish-hub/propuesta-obra.git $skill
Set-Location -LiteralPath $skill
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/verificar_entorno.py
```

Inicia sesión en Codex CLI con `codex login` y selecciona ChatGPT. Abre una sesión nueva de Codex y busca `$propuesta-obra`. En Claude Code comprueba primero si aparece `/propuesta-obra`. Si falta, crea el enlace hacia la misma instalación y abre una sesión nueva:

```powershell
$destino = Join-Path $env:USERPROFILE '.claude/skills/propuesta-obra'
New-Item -ItemType Directory -Force -Path (Split-Path $destino)
New-Item -ItemType Junction -Path $destino -Target $skill
```

En Linux/macOS usa `python3 -m venv .venv`, `.venv/bin/python` y un enlace simbólico en el directorio de skills de Claude si corresponde. Para instalar desde un repositorio de trabajo existente también puedes enlazar la carpeta de Codex a dicho repositorio. Usa siempre el mismo entorno Python en ambos hosts.

## Configurar

Crea **config.local.yaml** junto a config.yaml. Las claves locales sobrescriben las distribuidas. En Windows las rutas YAML entre comillas simples admiten barras normales. Ejemplo:

```yaml
trabajo: 'D:/Obras'
planos_referencia: 'D:/Obras/Planos'
autor: Responsable local
cargo: ITO Estructural
organizacion: PMO
crs_faena: null
logo: null
imagen:
  alternativas: 1
  calidad: alta
```

Guarda las fotos en la carpeta de entrada o indica sus rutas. Configura el CRS desde antecedentes de faena. El número de alternativas puede ser de uno a tres. El entorno local, inventario privado, fotografías, propuestas y planos quedan fuera de Git.

## Usar

- **Codex** · «$propuesta-obra. En estas fotos quiero ampliar la plataforma hacia el costado marcado. La cota del croquis es de 2 m. Prepara una propuesta completa».
- **Claude Code** · «/propuesta-obra Retoma la propuesta en esta carpeta y emite la siguiente revisión». Claude usa la misma ficha y llama a Codex para el fotomontaje.
- **Prueba corta en Claude** · «/propuesta-obra Solo análisis. Enumera los datos mínimos que necesito darte para ampliar una plataforma desde una foto». Comprueba que pide foto y referencia si faltan, y espera la confirmación de la imagen anotada.
- **Calibración** · Ejecuta `python scripts/calibracion.py <salida.pdf>`, revisa la hoja al 100 % y registra la respuesta del usuario.

Cada propuesta vive en `propuestas/AAAA-MM-DD_nombre-corto/`. La ficha recopila dimensiones con origen, geometría e imágenes, controles y revisiones. Consulta [el contrato de datos](references/ficha.md) y [el flujo](SKILL.md). El proceso conserva la edición IA en PNG, verifica los píxeles fuera de máscara y añade una franja de identificación.

## Resolver problemas

| Situación | Acción |
| --- | --- |
| El host no descubre la skill | Verifica que SKILL.md sea legible en el directorio de descubrimiento. Reinicia la sesión y revisa si hay un enlace duplicado. |
| Python encuentra unas librerías y otras no | Ejecuta el verificador con el mismo intérprete del entorno virtual usado para instalar requirements.txt. |
| Codex no genera la imagen | Comprueba sesión ChatGPT, función image_generation, permisos de escritura del proyecto y salida de codex exec. La edición se detiene hasta que Codex esté disponible. |
| El recorte no alinea | Revisa el encuadre, agrega más contexto estable alrededor del elemento y regenera. Conserva el original y la alternativa previa. |
| Falta ortofoto o se desconoce el CRS | Registra la limitación y continúa el caso fotográfico si el usuario lo acuerda. El overlay a escala requiere georreferenciación. |
| Faltan base de diseño, suelo o cargas | Registra cada dato pendiente, la fuente que se necesita y el efecto en el predimensionamiento. |
| Se agota el espacio de una hoja | Divide el contenido en vistas u hojas y revisa cada PDF renderizado. |

## Alcance técnico

La biblioteca dibuja los elementos paramétricos indicados en la ficha. El agente debe seleccionar vistas y definir geometría, cargas, combinaciones y verificaciones aplicables. Los modelos simples de memoria cubren acciones y solicitaciones bajo hipótesis explícitas. Ingeniería verifica la resistencia, estabilidad, interacción con lo existente y constructibilidad. El módulo de ortofoto opera sobre un recorte local con CRS proyectado en metros. La edición de imagen requiere conexión y disponibilidad de la cuenta de ChatGPT.

Para reproducir la rotulación de la plantilla A1, el equipo emisor debe disponer de la fuente CAD Simplex IV25 o de la fuente de la referencia que se configure en `rotulacion.archivo`. Los ajustes locales de proporción e inclinación se describen en [estilo de planos](references/estilo-planos.md).
