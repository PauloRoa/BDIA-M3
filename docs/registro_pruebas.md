# Registro de pruebas de la API
Fecha: 2026-12-10
Servicio probado: http://127.0.0.1:8000 (cliente: httpx2)
Resultado: 10 de 10 casos cumplidos
Lógica de generación: simulada

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | Estado del servicio. Sin CA en la ficha. | GET /salud | 200 | 200 | PASA |
| V-02 | Descripción de negocio válida devuelve la propuesta con tablas (CA-01). | POST /propuestas {"descripcion": "Una tienda vende produc... | 200 | 200 | PASA |
| V-03 | Segunda descripción válida, de otro negocio. Sin CA en la ficha. | POST /propuestas {"descripcion": "Una clínica agenda cita... | 200 | 200 | PASA |
| I-01 | Descripción vacía no devuelve propuesta (CA-02). | POST /propuestas {"descripcion": ""} | 422 | 422 | PASA |
| I-02 | Descripción de solo espacios: tras recortar espacios equivale a vacía (CA-02). | POST /propuestas {"descripcion": "   "} | 422 | 422 | PASA |
| I-03 | Falta el campo descripcion. Sin CA en la ficha. | POST /propuestas {} | 422 | 422 | PASA |
| I-04 | Tipo incorrecto: descripcion es un número. Sin CA en la ficha. | POST /propuestas {"descripcion": 123} | 422 | 422 | PASA |
| I-05 | Cuerpo que no es JSON. Sin CA en la ficha. | POST /propuestas esto no es json | 422 | 422 | PASA |
| I-06 | Ruta inexistente. Sin CA en la ficha. | GET /inexistente | 404 | 404 | PASA |
| I-07 | GET sobre una ruta que solo acepta POST. Sin CA en la ficha. | GET /propuestas | 405 | 405 | PASA |
