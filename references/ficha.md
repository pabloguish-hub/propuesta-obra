# Contrato de datos y comandos

Ejecuta los scripts con el Python del entorno. Sustituye PROY por la ruta absoluta del directorio de la propuesta. Coordenadas de píxel desde la esquina superior izquierda de la foto orientada. Coordenadas de plano y ortofoto en metros; origen de vista en mm de papel, desde el extremo inferior izquierdo.

1. `proyecto.py crear --nombre nombre-corto --titulo "..." --pedido "..." --fotos ruta1 ruta2` crea ficha, directorios y copias. Para HEIC conserva original y genera vista PNG. Distingue nombres de archivo y los ID estables F01, F02.
2. Completa sector, analisis (objeto de secciones de texto), medidas y fotos[].marcas. Un ejemplo de medida es `{"valor":2.0,"unidad":"m","origen":"cota del croquis C01"}`. En cada marca usa id, nombre, poligono de puntos [x,y] y, opcionalmente, color hex y etiqueta [x,y]. Ejecuta `imagenes.py analizar PROY F01`. Visualiza las salidas y confirma con `proyecto.py confirmar PROY 1 "respuesta del usuario"`.
3. Guarda solucion y fotos[].guia y mascara como listas de polígonos. Corre `imagenes.py preparar PROY F01 --alternativa 1`. Revisa recorte, guía y máscara. Tras control 2, genera e incorpora generada.png. Desde Claude, `imagenes.py generar-cli PROY F01`; desde Codex usa edición integrada. Para otra toma añade referencia_aprobada con la ruta relativa. Termina con `imagenes.py componer PROY F01`. Conserva aprobaciones en controles y decisiones en bitacora.md.
4. Para ortofoto agrega `ortofoto: {bbox_m:[xmin,ymin,xmax,ymax], crs:"EPSG:...", poligono_m:[[x,y],...], barra_m:10}` con escala adecuada a la escena. Ejecuta `ortofoto.py recortar PROY --origen mosaico.tif` y `ortofoto.py overlay PROY`. Un JPG requiere su world file y CRS conocido. El recorte guarda transformación y resolución propias; mantén los puntos GPS en longitud/latitud WGS84.
5. Para la lámina define estudios y pendientes como listas de texto. En lamina usa actual y proyeccion (rutas relativas a imágenes aprobadas), ubicacion, mapa opcional y listas maquinaria, secuencia, controles_riesgo. Cada equipo tiene motivo. Registra la confirmación de maquinaria y agrega a revisiones `{"rev":"A","fecha":"AAAA-MM-DD","detalle":"Propuesta inicial"}`. Corre `lamina.py PROY A`. Para Rev B agrega otra fila con la ruta relativa del PDF en plano, actualiza medidas y corre `lamina.py PROY B`.
6. En plano define codigo, revision, notas, hojas. Cada hoja tiene nombre y vistas con nombre, tipo (planta/elevacion/corte), escala, origen_mm, titulo_dy_mm e ids. Los elementos referencian medidas por clave para x/y/z, largo/ancho/alto o usan coordenadas literales trazables. Usa elementos de tipo plataforma, baranda, escalera, radier, losa, fundacion, pretil y caseta; linea, eje, nivel, detalle y corte para casos especiales. La baranda requiere postes, la escalera peldaños. En corte se usa ancho y eje y. Los ID controlan qué aparece en cada vista. Examina scripts/calibracion.py como ejemplo completo de modelo. Cumplido el control 4 corre `plano.py PROY` y `memoria.py PROY`.
7. Para memoria, criterios es una lista de textos y calculos una lista de casos con nombre, modelo y datos. Cada dato es `{"valor":...,"estado":"verificado","fuente":"documento, edición y numeral / tabla"}`. Revisa las unidades en scripts/memoria.py. Modelos: viga_simple, zapata_centrada, presion_lateral, corte_basal, anclajes_corte_directo, placa_contacto. Para comprobaciones adicionales incorpora cálculo trazable y revisión de aplicabilidad en criterios o amplía el módulo. Nunca marques como verificado un valor inventado.
8. Inspecciona el PDF renderizado, los textos, los orígenes de medida y el cuadro de revisiones. En nueva revisión conserva el PDF, PPTX y proyecciones anteriores. Si cambian las dimensiones de la proyección aprobada, registra la discrepancia, ofrece regenerarla e indica la decisión en la lámina.

Para abrir una revisión, ejecuta `proyecto.py revisar PROY --desde 2 --motivo "cambio de geometría"` con el primer control afectado. Conserva una instantánea previa y retira las aprobaciones posteriores. Reanuda desde ese control.

### Medición, croquis y detalles

Para corrección de perspectiva, define en la foto calibracion_plano con px y xy_m (cuatro o más pares en el mismo plano), origen, coplanar_confirmado y tolerancia_m justificada. En tramos_px define los dos extremos de cada dimensión dentro de la zona calibrada. Ejecuta `medir.py PROY F01` antes del control 1. La homografía tampoco recupera alturas fuera de ese plano.

Cuando falte ortofoto, puedes crear un croquis topológico: croquis.zonas contiene rect_px [x0,y0,x1,y1], etiqueta y color opcional; vinculos son pares de puntos. El lienzo es de 1120 × 410 px. Indica en croquis.orientacion qué se conoce del norte y escala. Ejecuta `croquis.py PROY` y usa el PNG en lamina.mapa.

Las hojas del plano admiten detalles opcionales con titulo, caja_mm [x,y,ancho,alto] y texto o imagen (ruta relativa). Rotula como «sin escala» los detalles fotográficos. La salida proyeccion_detalle.png muestra el recorte editado con su rótulo, útil en la lámina.

### Puntos de fuga y restitución de una plataforma

En fotos[].perspectiva registra aristas.profundidad y aristas.frente como listas de segmentos [x1,y1,x2,y2] medidos sobre la foto orientada completa. Elige aristas físicamente paralelas en cada familia, a distintas alturas y separadas en la imagen. Excluye riostras oblicuas. El modelo presupone dos familias ortogonales, cámara de píxeles cuadrados y punto principal principal_px, por defecto en el centro. Comprueba que el marco de apoyo local esté orientado según las mismas direcciones.

Define arranque_px, extremo_empalme_x_px, medidas_en_planta (claves de largo y ancho), signo_frente y signo_profundidad (+1 hacia su punto de fuga, −1 hacia la cámara). base_arranque_y_px y pasamano_arranque_y_px son referencias de posición en imagen en la vertical del arranque. No constituyen alturas levantadas. Ejecuta `perspectiva.py PROY F01`. Revisa fugas_px, residuos_angulares_grados y la guía sobre la foto. Calcula una máscara que incluya toda la geometría revisada y prepara el recorte. Conserva la versión previa si hay una corrección.

Compara el horizonte con el piso. Si la cámara queda por debajo de la plataforma, el montaje debe mostrar el canto y la cara inferior. Registra medidas e hipótesis en la ficha y confirma la guía con el usuario. Para omitir por solicitud expresa el bloque de equipos, fija lamina.maquinaria a [] y lamina.mostrar_maquinaria a false.


### Imagen de ubicación aportada por el usuario

Copia la ortofoto marcada o la captura de Google Maps en 00_entrada. Comprueba en la imagen que el cuadro rojo y las referencias del entorno se distinguen a tamaño de lámina. Conserva los créditos de la fuente. Si la marca es ambigua, confirma el sector con el usuario. Para un GeoTIFF grande, trabaja con el recorte local y conserva la marca al preparar el PNG de presentación.

En lamina.mapa guarda la ruta relativa al PNG o JPG de presentación, en lamina.titulo_mapa usa «Ubicación de la obra» y en lamina.ubicacion describe el sector señalado. Una imagen marcada basta para ubicar la intervención. Las coordenadas, el norte y la escala deben proceder de antecedentes comprobables. Si la imagen está pendiente, registra la decisión en la ficha y retoma la lámina al recibirla.

### Hojas coordinadas de plataforma y radier

El formato opcional `plataforma_radier` de `plano.hojas[]` dibuja un módulo rectangular junto a E01 con piso P1, radier R1, baranda B1 en tres lados, cuatro apoyos S1, fundaciones propias F1 y dos vigas interiores. Úsalo cuando la disposición represente el proyecto. Adapta las vistas para otro sistema resistente. La planta se imprime a escala. Los cortes, el isométrico y el detalle son esquemas. Indica en las notas el origen de las dimensiones y qué partes de la disposición son conceptuales.

- Cada hoja lleva `nombre`, `formato`, `disciplina` (estructuras o civil), `elemento` (P1 o R1), `escala_planta` (denominador), `notas_disciplina` (textos), `verificaciones` (filas de referencia y verificación) y `partidas`. En estructuras, cada partida contiene identificador, elemento y criterio. En civil contiene referencia y alcance.
- En civil, `fotos_interferencias` reúne hasta dos recortes observados en F01. Cada entrada lleva `archivo`, `id` y `nota`. Los vértices parten del encuentro con el elemento existente. El volumen se expresa en función del espesor hasta que exista un valor respaldado.
- `plano.contexto` guarda `mapa` (ruta local opcional), `leyenda_mapa` y `pie_mapa`. `plano.historial` recoge emisiones con `rev`, `fecha` y `detalle`. La viñeta muestra las dos últimas.
- La ventana de planta admite huellas de 145–300 mm de largo y 85–205 mm de ancho **en papel**. Usa dimensiones en metros y elige el denominador de escala para encajar las cotas. Para otra proporción, adapta el diseño de la hoja.

### Detalles y cubicación del módulo rectangular

El modelo detallado conserva P1 y R1 y añade una pareja de tensores en el frente B y una diagonal lateral en el costado 2. Si este esquema corresponde al encargo, activa `mostrar_riostras` en ES-01 y añade dos hojas `formato: detalles_plataforma` con `disciplina` estructuras o civil, `nombre`, `bases` (párrafos de metrado) y `fuentes` (pares de título y URL). Para otro sistema, adapta geometría, partidas y fórmulas en conjunto. Usa `plano.grating` con valor predeterminado ARS-5. Un cambio de modelo requiere la ficha correspondiente.

Genera la cubicación editable con `python scripts/metrado_plataforma.py PROYECTO`. Completa en Excel los parámetros disponibles para obtener cantidades netas. El área instalada y la masa dimensionada de grating son distintas del número de paneles y la masa de compra. El detalle presenta alternativas de unión para revisión. Asocia cada dimensión de catálogo a la fila del modelo y cada criterio de cálculo a la edición contractual de la norma.

### Perfiles de pilares y borde

Registra la respuesta mediante `proyecto.py perfiles PROYECTO --pilares "designación S1" --bordes "designación V1"`. Los campos `perfiles_estructura.pilares` y `bordes` guardan designacion y origen. Para un borde similar al existente registra también el identificador del elemento comparable. Si hay catálogo comprobado, agrega fuente y kg_m. Para secciones doble T agrega forma = doble_te, b_mm, h_mm, tw_mm y tf_mm. Comprueba dimensiones, unidades y orientación antes de emitir. S1 y V1 se cubican individualmente. Las vigas interiores V2 requieren su propia designación.
