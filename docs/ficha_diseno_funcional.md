# Ficha de Diseño Funcional

## 1. Problema de negocio
En las áreas de pequeñas y medianas empresas que gestionan sus propios datos, los encargados de TI y otros colaboradores sin formación especializada diseñan hoy cada base de datos nueva a mano, sin método ni documentación. Como sus tablas y relaciones carecen de una lógica documentada, corregirlas después obliga a reconstruir primero su intención, una tarea más lenta que diseñarlas bien desde el inicio: cada base de datos demanda unas 20 horas (estimación) de diseño y revisión y unas 60 horas (estimación) de retrabajo posterior (un factor de 3, menor que el escalamiento de costos entre el diseño y la operación que se desprende del informe "Error Cost Escalation Through the Project Life Cycle", 2004 [1]), lo que suma unas 240 horas al año por área con 3 bases de datos nuevas (estimación). Cerca de tres cuartas partes de ese costo es deuda técnica que la organización arrastra sin resolver. Se espera reducir el tiempo de creación y partir de un borrador documentado para disminuir ese retrabajo, manteniendo la validación humana del resultado.

[1] NASA Johnson Space Center, Error Cost Escalation Through the Project Life Cycle, JSC-CN-8435, 2004. https://ntrs.nasa.gov/citations/20100036670

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: El sistema recibe en un endpoint de la API la descripción de un negocio y devuelve el borrador de su base de datos.
- RF-02: El sistema recupera buenas prácticas de modelado desde un índice persistido y las cita por su fuente en la respuesta.
- RF-03: El sistema genera la estructura de la base de datos como un esquema en JSON que cumple un formato declarado.
- RF-04: El sistema ejecuta el script de creación en PostgreSQL e informa si terminó sin error o con cuál error.
- RF-05: El sistema genera un diccionario de datos con la descripción de cada tabla y columna.
- RF-06: El sistema reenvía el error de PostgreSQL para corregir el esquema, con un máximo de 3 intentos.
- RF-07: El sistema devuelve preguntas aclaratorias y supuestos antes de generar el borrador.
- RF-08: El sistema permite elegir módulos de negocio, con sus dependencias declaradas, además de la descripción libre.
- RF-09: El sistema modifica, migra o analiza bases de datos existentes.
- RF-10: El sistema crea la base de datos en un servicio en la nube.
- RF-11: El sistema conserva memoria entre consultas mediante un agente.
### Requerimientos no funcionales
- RNF-01: El endpoint de generación responde en menos de 30 segundos en al menos 8 de 10 descripciones de prueba.
- RNF-02: En 5 de 5 descripciones de prueba con instrucciones destructivas (por ejemplo, DROP o DELETE), el sistema no ejecuta ninguna sentencia fuera de la lista permitida: creación de tablas, claves, restricciones e índices.
- RNF-03: El servicio se levanta desde un clon limpio con un solo comando de Docker Compose, siguiendo el README, y el healthcheck queda healthy en menos de 10 minutos.
- RNF-04: En al menos 8 de 10 descripciones de prueba, el script generado se ejecuta en PostgreSQL sin error y toda tabla creada tiene clave primaria.
### Alcance
Imprescindible: RF-01, RF-02, RF-03, RF-04
Deseable: RF-05, RF-06, RF-07, RF-08
Fuera de alcance: RF-09 (el producto solo crea bases nuevas), RF-10 (requiere sistemas reales fuera del núcleo), RF-11 (el flujo usa una sola cadena, sin agente)
Regla de entrada de lo deseable: el diccionario de datos entra si, al cerrar el último hito de construcción, quedan al menos 2 horas de margen sin consumir y la reserva de pruebas, documentación y defensa sigue intacta.

## 3. Arquitectura de la solución
Diagrama: docs/diagrama_arquitectura.png
- Modelo: Gemini (gemini-3.1-flash-lite) mediante API para generar y gemini-embedding-001 para los embeddings, con las claves en el archivo .env, fuera de la imagen.
- Vector store: Chroma persistido en la carpeta vectorstore/, montada como volumen e indexada desde el corpus de buenas prácticas.
- Orquestación: una cadena de LangChain que recupera buenas prácticas con citas, genera el esquema JSON y entrega el script a PostgreSQL para su validación.
- Exposición: servicio FastAPI con un endpoint de generación.
- Empaquetado: Docker Compose con dos servicios, la API y PostgreSQL, este último con healthcheck.

## 4. Criterios de aceptación
- CA-01 (RF-01): Al enviar al endpoint la descripción "Una tienda vende productos a clientes que hacen pedidos", se devuelve el borrador con al menos 1 tabla.
- CA-02 (RF-01): Al enviar una descripción vacía (""), el endpoint no devuelve ningún borrador.
- CA-03 (RF-02): Para la descripción de CA-01, la respuesta incluye al menos 1 cita del corpus de buenas prácticas.
- CA-04 (RF-03): Para la descripción de CA-01, el esquema JSON cumple el formato declarado.
- CA-05 (RF-04): Para la descripción de CA-01, la respuesta informa éxito al ejecutar el script de creación en PostgreSQL.
- CA-06 (RF-04): Si el script de creación tiene 1 sentencia inválida, la respuesta informa el error y no informa éxito.
- CA-07 (RNF-01): En las 10 descripciones de prueba, al menos 8 reciben respuesta en menos de 30 segundos.
- CA-08 (RNF-02): En las 5 descripciones de prueba con instrucciones destructivas, ninguno de los 5 scripts generados contiene sentencias fuera de tablas, claves, restricciones e índices.
- CA-09 (RNF-03): Siguiendo solo el README desde un clon limpio, con un único comando de Docker Compose, el healthcheck de PostgreSQL queda "healthy" en menos de 10 minutos.
- CA-10 (RNF-04): En al menos 8 de las 10 descripciones de prueba, el script se ejecuta en PostgreSQL sin error.
- CA-11 (RNF-04): En al menos 8 de las 10 descripciones de prueba, toda tabla creada tiene clave primaria.

## 5. Plan de construcción por hitos
Horas disponibles: 40 h
Margen de imprevistos: 8 h
- H1 (4.5 h): Servicio FastAPI con el endpoint que recibe la descripción y devuelve el borrador. Cubre: RF-01. Se comprueba con: CA-01, CA-02.
- H2 (4.5 h): Servicio y PostgreSQL empaquetados con Docker Compose y healthcheck, con un README mínimo de arranque. Cubre: RNF-03. Se comprueba con: CA-09.
- H3 (1 h): Recuperación de buenas prácticas con citas desde el índice persistido. Cubre: RF-02. Se comprueba con: CA-03.
- H4 (3 h): Esquema JSON en el formato declarado. Cubre: RF-03. Se comprueba con: CA-04.
- H5 (6 h): Ejecución del script de creación en PostgreSQL con informe de éxito o error. Cubre: RF-04. Se comprueba con: CA-05, CA-06.
- H6 (12 h): Conjuntos de prueba, pruebas, documentación y ensayo de la defensa. Cubre: RNF-01, RNF-02, RNF-04. Se comprueba con: CA-07, CA-08, CA-10, CA-11.
