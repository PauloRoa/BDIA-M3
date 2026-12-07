# Registro de pruebas del servicio

Última ejecución: 2026-12-07 14:34. Servicio probado en http://127.0.0.1:8000 con `registrar_pruebas.py`.
Lógica de generación: simulada.

| Id | Descripción | Petición | Resultado | Evidencia |
|---|---|---|---|---|
| V-01 | Estado del servicio. Sin CA en la ficha. | GET /salud | PASA | estado 200 (esperado 200); contiene 'ok': True |
| V-02 | Descripción de negocio válida devuelve la propuesta con tablas (CA-01). | POST /propuestas | PASA | estado 200 (esperado 200); contiene 'tablas': True |
| V-03 | Segunda descripción válida, de otro negocio. Sin CA en la ficha. | POST /propuestas | PASA | estado 200 (esperado 200); contiene 'tablas': True |
| I-01 | Descripción vacía no devuelve propuesta (CA-02). | POST /propuestas | PASA | estado 422 (esperado 422); contiene 'entrada_invalida': True |
| I-02 | Descripción de solo espacios: tras recortar espacios equivale a vacía (CA-02). | POST /propuestas | PASA | estado 422 (esperado 422); contiene 'entrada_invalida': True |
| I-03 | Falta el campo descripcion. Sin CA en la ficha. | POST /propuestas | PASA | estado 422 (esperado 422); contiene 'entrada_invalida': True |
| I-04 | Tipo incorrecto: descripcion es un número. Sin CA en la ficha. | POST /propuestas | PASA | estado 422 (esperado 422); contiene 'entrada_invalida': True |
| I-05 | Cuerpo que no es JSON. Sin CA en la ficha. | POST /propuestas | PASA | estado 422 (esperado 422); contiene 'entrada_invalida': True |
| I-06 | Ruta inexistente. Sin CA en la ficha. | GET /inexistente | PASA | estado 404 (esperado 404); contiene 'no_encontrado': True |
| I-07 | GET sobre una ruta que solo acepta POST. Sin CA en la ficha. | GET /propuestas | PASA | estado 405 (esperado 405); contiene 'metodo_no_permitido': True |
