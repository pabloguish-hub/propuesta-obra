---
name: propuesta-obra
description: Genera propuestas de obra desde fotos u ortofotos. Úsala para «cómo quedaría», fotomontajes de ampliaciones, plataformas, radieres u otras modificaciones, láminas explicativas y planos preliminares para Ingeniería. Analiza, proyecta con IA y dibuja en español de Chile y unidades SI. Excluye inspecciones y retoques fotográficos sin obra.
---

# Propuesta de obra

Habla en español de Chile. Trabaja con la carpeta de esta skill como raíz de scripts y con la ruta del proyecto como argumento. Lee README.md para instalación y references/ficha.md para el contrato de datos. En la primera ejecución y ante fallas corre scripts/verificar_entorno.py con el Python configurado. Usa código Python y librerías para todos los productos. La edición de imagen usa exclusivamente el generador de Codex, con sesión de ChatGPT. No controles aplicaciones de escritorio ni convertidores.

## Inicio y reanudación

- Determina el modo a partir del encargo. Completo por defecto. Solo análisis y proyección termina en control 3. Desde la lámina o desde el plano recupera la ficha o reconstruye los antecedentes y confirmaciones con el usuario. Nueva revisión conserva las anteriores. Actualizar estilo sigue references/estilo-planos.md y requiere calibración aprobada.
- Si existe proyecto, lee proyecto.json y bitacora.md antes de escribir. El JSON es la fuente única. Registra fecha y decisión en la bitácora. Al cambiar datos conserva la revisión previa, invalida controles y salidas afectadas, explica el cambio y vuelve al primer control afectado.
- Usa originales de solo lectura. Si una foto llegó solo por chat pide que la guarden en entrada/ o indiquen su ruta. Crea el proyecto con proyecto.py crear. Incluye copias de croquis y pedido. Trabaja solo sobre copias. Para ortofotos grandes conserva el recorte con ortofoto.py; no dupliques el mosaico completo.
- En los controles muestra el material y pregunta. Si el host dispone de preguntas con opciones, úsalas. En otro caso presenta opciones numeradas. Espera la respuesta. Registra solo confirmaciones expresas con proyecto.py confirmar. El modo directo salta los controles 2, 3 y 4. El control 1 y la pregunta de maquinaria son obligatorios.

## 1. Recepción y análisis

1. Lee EXIF, orientación, GPS, focal y dirección si existen. Reconoce croquis, huincha, cota conocida y marcas del usuario. Una cota del croquis cuenta como medida entregada. Si falta toda referencia, pídela. Nunca inventes medidas. Anota unidad, origen y «verificar en terreno» para las críticas.
2. Visualiza la foto completa y recortes de resolución nativa. Contrasta marcas de color con el pedido. Si hay dos candidatos, numéralos. Inspecciona materiales, perfiles y conexiones visibles, daños, corrosión, apoyos, equipos, redes, tránsito, drenaje, suelo, accesos y espacio para izaje. Distingue observaciones e hipótesis. Describe luz y sombras. Conserva los ID entre vistas.
3. Para escalar una foto usa referencia coplanaria y corrección de perspectiva con medir.py cuando los puntos de control lo permitan. Declara qué dimensiones quedan indeterminadas. Una medida en otra profundidad no establece la escala global de la toma. Para ortofoto, verifica CRS y resolución y usa el overlay métrico como referencia.
4. Registra el análisis y polígonos en la ficha. Ejecuta imagenes.py analizar por foto. Abre las anotaciones y los recortes, corrige contornos y actualiza el análisis.
5. Para una plataforma, pregunta por separado «¿Qué perfil llevan los pilares?» y «¿Qué perfil llevan las vigas de borde?». Si corresponde reproducir un borde de la estructura existente, identifica el elemento análogo y confirma su perfil con el usuario. Registra las respuestas ya entregadas y pregunta solo por el rol que falte. Una designación es específica de la obra. Registra «por definir» si así lo indica el usuario. Aplica esta consulta también en modo directo y al retomar un plano anterior.
6. **Control 1**. Muestra foto anotada y origen de medidas. Confirma objetivo, emplazamiento y dimensiones antes de proponer la guía o generar.

## 2. Ficha y proyección

- Define geometría, materiales, uniones, terminación y colores en la ficha. Documenta si el elemento se apoya en terreno o estructura existente. Dibuja la guía en perspectiva y la máscara en la foto orientada. Usa imagenes.py preparar. Respeta config.yaml → imagen.alternativas cuando el usuario no indique cuántas vistas alternativas quiere. Para ortofoto ejecuta ortofoto.py overlay; si se pide render cenital, registra el recorte como vista y sigue el mismo proceso fotográfico.
- Para una plataforma fotografiada en perspectiva, identifica dos familias de aristas horizontales nítidas a distintas alturas y comprueba su paralelismo físico. Dibuja las referencias y prolongaciones hasta las fugas, incluso cuando queden fuera del cuadro. Usa perspectiva.py si son ejes ortogonales. Verifica contra el empalme local y contra el horizonte cuál cara del piso es visible. Si los ejes existentes tienen otra orientación, ajusta las familias antes de generar.
- **Control 2**. Presenta ficha, guía y alternativas. Pregunta antes de generar.
- En Codex invoca su herramienta de edición con el recorte real y guía, máscara si se admite y prompt.txt. En Claude Code ejecuta imagenes.py generar-cli. La edición debe salir de Codex. Ante falla detente e informa. Deja la salida en generada.png de la alternativa elegida. Usa una primera vista aprobada como referencia de las siguientes. Genera dos o tres alternativas cuando se pidan.
- Ejecuta imagenes.py componer. Si falla el registro, revisa referencias y regenera. Examina proyección y antes/después en resolución suficiente. Comprueba continuidad, escala, color, luz, adiciones y oclusiones. La franja exterior identifica la imagen IA y conserva los píxeles del área fotográfica fuera de la máscara. Solo entrega imágenes rotuladas.
- **Control 3**. Muestra las vistas y registra aprobación o ajuste.

## 3. Lámina Rev A

Para ubicar la obra, admite una ortofoto o una captura de Google Maps marcada por el usuario con un cuadro rojo. Usa la imagen marcada en el panel de ubicación y conserva el contexto y los créditos visibles. El cuadro identifica el sector de intervención. Si el usuario anuncia que enviará la imagen después, registra la ubicación como pendiente. Lee references/ficha.md para incorporarla.

Pregunta siempre qué maquinaria se necesitará. Propón cada equipo y su motivo según acceso, izaje, hormigonado, excavación y condiciones de operación. Registra la selección del usuario, incluso si confirma «ninguna». Si pide omitir la maquinaria, deja la lista vacía y omite el bloque de la lámina. Reserva los puntos de fuga, el horizonte y las guías de cámara para el control interno del montaje. En las láminas de Ingeniería muestra la proyección aprobada limpia y rotulada como IA. Define alcance, secuencia, estudios, permisos, riesgos y controles en la ficha. Usa lamina.py para PDF directo y PPTX A3 horizontal. Visualiza cada página del PDF renderizado y corrige solapes, texto pequeño o imágenes recortadas.

## 4. Plano y memoria

- Propón disciplinas, hojas, vistas y escalas. **Control 4**. Confirma con el usuario. Lee references/estilo-planos.md y la referencia de cada disciplina participante. Estructuras y civil tienen prioridad; mecánica, piping y eléctrica son alcances conceptuales.
- Desarrolla el predimensionamiento en la ficha: esquema resistente, acciones y combinación, capacidades, materiales, conexiones, placa y anclajes, fundaciones y deformación, según corresponda. Lee references/criterios.md. Registra fuente verificable y alcance de cada hipótesis. Datos pendientes permanecen como tales en plano y memoria. Nunca asumas suelo, zona sísmica, soporte o CRS en silencio.
- Para una plataforma rectangular con radier, consulta el formato `plataforma_radier` en references/ficha.md. Coordina la planta con el corte y el detalle en cada disciplina. Usa la imagen de ubicación en ambas hojas cuando esté disponible.
- Usa grating ARS-5 por defecto. Para plataformas con radier emite el detalle de parrilla, vigas, tensores, diagonales, uniones, hormigonado y cubicación por partidas. Vincula las normas con las verificaciones y declara las variables pendientes. Lee references/ficha.md para los formatos y metrado.
- Reproduce el estilo gráfico y la tipografía del plano de referencia seleccionado. Si el PDF solo conserva los trazos de las letras, compara palabras completas y calibra familia local, proporción e inclinación. Usa la misma rotulación para notas, cortes, tablas, cotas y viñeta.
- Modela geometría, cotas, cortes, ejes, detalles y estudios previos. Incluye tabla de pendientes, calidades y notas aplicables. Emite PDF vectorial a escala con plano.py y memoria con memoria.py. Renderiza y revisa cada página, escala física, viñeta y legibilidad. La viñeta siempre indica «PRELIMINAR – EMITIDO PARA REVISIÓN DE INGENIERÍA – NO APTO PARA CONSTRUCCIÓN». Todo cálculo está sujeto a validación de Ingeniería.

## 5. Cierre con lámina Rev B

Recupera los datos vigentes del plano, su código, revisión y miniatura. Actualiza medidas, pendientes y cuadro de revisiones. Si el plano contradice la proyección, avisa y ofrece regenerarla antes de cerrar. Ejecuta lamina.py para la nueva revisión, revisa ambos productos y entrega enlaces a cada archivo con una línea de contexto. Conserva los originales y revisiones anteriores.
