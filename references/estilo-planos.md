# Convención de dibujo para revisión

La plantilla se basa en la composición que el usuario eligió en la muestra de ampliación de bodega. Los valores de plantilla son decisiones gráficas de implementación.

- Plano A1 horizontal, 841 × 594 mm. La lámina explicativa usa A3 horizontal, 420 × 297 mm.
- Viñeta inferior dividida en revisiones, autor y cargo, organización, título, sector, código, escala y revisión. El bloque de notas queda a la derecha, separado de las vistas. Identificar explícitamente el estado de emisión. Agregar el logo propio solo si está configurado.
- El muestreo de dos hojas de bodega mediante PyMuPDF encontró texto trazado como curvas. La fuente original carece de identificación recuperable. Usar palo seco, mayúsculas en títulos, jerarquía de 2,5 a 5 mm en papel. Helvetica PDF es la sustitución base. Mantener esta altura al cambiar la escala del modelo.
- En las dos muestras predominan trazos negros de alrededor de 0,17 mm. También aparecen gris, azul y acentos de color. Usar negro para geometría, gris para proyección secundaria y discontinuas para ejes u ocultos. Reservar el mayor peso para cortes.
- Cotas alineadas con extensión, terminal oblicuo y texto centrado. Escribir unidad en cada vista. Rotular cortes con letra y sentido, detalles con identificador, ejes con burbuja y niveles con referencia. Dibujar norte solo con orientación conocida. Escala por vista y escala gráfica cuando corresponda.
- En las muestras hay vistas 1:50, 1:40 y detalles 1:20, 1:10 y 1:2. Elegir la escala que permita lectura en papel a tamaño real. El código interno de propuesta sigue el patrón de la ficha (proyecto, disciplina, tipo y correlativo).
- Notas por disciplina en sus referencias. Registrar revisión, fecha, descripción y responsable. Mantener separada la revisión de la lámina explicativa de la revisión del plano.
- Actualización de estilo: inventariar; elegir una muestra por viñeta/disciplina; medir tamaños, fuentes y trazos, renderizar y revisar visualmente las posiciones. Registrar las observaciones y ajustar plantilla. Generar calibración y solicitar conformidad antes de adoptar un cambio.

## Plataformas con radier

En la hoja estructural relaciona la planta acotada con el corte por los apoyos, una vista isométrica y el detalle del borde libre. Mantén los mismos identificadores en la planta, los detalles y el cuadro de elementos. En la hoja civil relaciona la huella con los vértices locales, un corte del encuentro radier–fundación, las interferencias observadas y la cubicación respaldada por la geometría. Sitúa el sector marcado en ambas hojas. Explicita la procedencia de las dimensiones y marca los esquemas sin escala. Comprueba la distancia entre ejes a tamaño real y la barra gráfica tras renderizar.
