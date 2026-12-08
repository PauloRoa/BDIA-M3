# Revisión del alcance

Revisor: autorrevisión
Fecha: 2026-12-08

- Hallazgo 1 (criterio 5): H2 declara "Se comprueba con: CA-09", y CA-09 exige seguir solo el README desde un clon limpio, pero ningún hito anterior a H6 produce el README (H6 incluye la documentación); H2 no puede cerrarse antes.
  Decisión: aceptado. H2 incluye un README mínimo de arranque; si excede las 4,5 h, el tiempo se toma de la holgura de 1 h (32 h menos 31 h planificadas), no del margen de imprevistos.
- Hallazgo 2 (criterio 4): CA-04 dice "cumple el formato declarado", pero la ficha no declara ese formato, así que quien lea solo la línea no puede decidir.
  Decisión: aplazado. El formato se declara al construir RF-03 (H4) y entonces se reescribe CA-04 con él.

Acierto: cada RNF lleva un número medible (30 segundos en 8 de 10 descripciones, 5 de 5, 10 minutos, 8 de 10) y su criterio (CA-07 a CA-11) repite exactamente ese número.