**CASO 1**

**Sistema Inteligente de Gestión de Inventarios, Préstamos y Trazabilidad de Recursos de Formación**

**Descripción Detallada**

El Centro de Acopio y los ambientes de formación 608, 609 y Taller de Redes requieren una solución tecnológica que permita administrar de manera centralizada todos los recursos utilizados en los procesos de formación. Actualmente existe dificultad para conocer la disponibilidad de materiales, herramientas y equipos, así como para controlar préstamos, devoluciones, consumos y movimientos entre ambientes. 

La solución deberá permitir:

- Registrar materiales, herramientas, kits y equipos.

- Controlar existencias.

- Gestionar préstamos y devoluciones.

- Conocer la ubicación actual de cada recurso.

- Mantener trazabilidad histórica.

- Administrar usuarios y roles.

- Generar reportes e indicadores para apoyo a la toma de decisiones. 

**Historias de Usuario**

**HU-01 Registrar elemento de inventario**

**Como** administrador de inventario

**Quiero** registrar un nuevo elemento

**Para** mantener actualizado el inventario institucional.

**Criterios de aceptación**

- El sistema solicita nombre, categoría, ubicación, cantidad y estado.

- El sistema valida campos obligatorios.

- El registro queda almacenado en la base de datos.

- El elemento aparece inmediatamente en las consultas.

**HU-02 Consultar inventario**

**Como** responsable de almacén

**Quiero** buscar elementos disponibles

**Para** conocer existencias y ubicación.

**Criterios de aceptación**

- Permite buscar por nombre.

- Permite filtrar por ubicación.

- Permite filtrar por categoría.

- Muestra disponibilidad en tiempo real.

**HU-03 Registrar préstamo**

**Como** encargado del Centro de Acopio

**Quiero** registrar préstamos de equipos y herramientas

**Para** conocer quién tiene cada elemento.

**Criterios de aceptación**

- Debe registrarse el responsable que entrega.

- Debe registrarse el responsable que recibe.

- Debe registrarse autorizador.

- Debe registrarse la fecha de devolución prevista.

- El estado cambia a "Prestado".

**HU-04 Registrar devolución**

**Como** gestor de inventarios

**Quiero** registrar devoluciones

**Para** actualizar la disponibilidad de los recursos.

**Criterios de aceptación**

- Permite registrar el estado del elemento.

- Permite registrar observaciones.

- Actualiza automáticamente el inventario.

- Conserva el historial.

**HU-05 Consultar trazabilidad**

**Como** administrador

**Quiero** visualizar todos los movimientos del elemento

**Para** conocer su historial completo.

**Criterios de aceptación**

- Muestra ingresos.

- Muestra traslados.

- Muestra préstamos.

- Muestra devoluciones.

- Muestra incidencias registradas.

**Product Back Log**

|          |                                                                                                                                          |                                                                                                                                                                                                                                                                                                       |
| -------- | ---------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **PBI**  | **Historia de Usuario**                                                                                                                  | **Criterios de Aceptación**                                                                                                                                                                                                                                                                           |
| PBI001   | Como encargado de inventario, quiero registrar elementos con su cantidad, estado y ubicación, para conocer las existencias disponibles.  | 1. Se registran código único, nombre, categoría, cantidad, estado y ubicación. 2. Los campos obligatorios se validan antes de guardar. 3. No se permite duplicar un código de elemento. 4. El inventario muestra el registro recién creado.                                                           |
| PBI002   | Como encargado de inventario, quiero registrar ingresos de materiales y equipos, para mantener actualizadas las existencias.             | 1. Se indican elemento, cantidad, fecha, procedencia y responsable. 2. La cantidad de ingreso debe ser mayor que cero. 3. Al confirmar, se incrementa la existencia disponible. 4. El movimiento queda asociado al elemento y al responsable.                                                         |
| PBI003   | Como instructor, quiero solicitar la salida de materiales de consumo para una ficha, para disponer de insumos para la formación.         | 1. La solicitud identifica elemento, cantidad, ficha, finalidad y solicitante. 2. El sistema rechaza cantidades superiores al saldo disponible. 3. La salida requiere registrar quién autoriza y quién entrega. 4. Al confirmar la entrega, se descuenta el saldo y se conserva el movimiento.        |
| PBI004   | Como encargado de acopio, quiero registrar préstamos de equipos y herramientas, para controlar su devolución.                            | 1. El préstamo registra elemento, receptor, entregador, autorizador y fechas. 2. No se presta un elemento que figure como no disponible. 3. La fecha prevista de devolución no puede preceder la entrega. 4. El préstamo queda marcado como pendiente hasta su devolución.                            |
| PBI005   | Como encargado de acopio, quiero registrar devoluciones y novedades, para actualizar la custodia y el estado de los elementos.           | 1. Se puede seleccionar un préstamo pendiente. 2. Se registra fecha real de devolución y estado del elemento. 3. Una devolución cierra el préstamo y actualiza la disponibilidad cuando corresponda. 4. Daños o pérdidas quedan registrados como novedades sin aumentar indebidamente el inventario.  |
| PBI006   | Como administrador, quiero consultar movimientos y existencias por ubicación, para auditar los recursos de formación.                    | 1. La consulta permite filtrar por elemento, fecha y ubicación. 2. Cada movimiento muestra tipo, cantidad y responsable. 3. Los traslados registran origen, destino y custodio. 4. Los saldos por ubicación son consistentes con los movimientos registrados.                                         |

 

\


**Pruebas de Aceptación**

|           |                                    |                                          |
| --------- | ---------------------------------- | ---------------------------------------- |
| **ID**    | **Escenario**                      | **Resultado Esperado**                   |
| **PA-01** | Registrar nuevo portátil           | El sistema guarda el equipo exitosamente |
| **PA-02** | Registrar préstamo de kit de redes | Estado pasa a "Prestado"                 |
| **PA-03** | Registrar devolución               | Estado pasa a "Disponible"               |
| **PA-04** | Consultar historial                | Se visualizan todos los movimientos      |
| **PA-05** | Registrar elemento sin nombre      | El sistema rechaza el registro           |
| **PA-06** | Generar reporte de consumos        | Se genera informe descargable            |



**Recomendación para los Equipos de la Hackathon**

Para una duración de 8:00 a.m. a 4:00 p.m., el **MVP mínimo evaluable** debería incluir:

1. Autenticación básica.

2. CRUD principal del proceso.

3. Base de datos.

4. Dashboard con indicadores.

5. Filtros de consulta.

6. Mínimo un reporte exportable.

7. Uso de IA generativa o IA analítica en al menos una funcionalidad diferenciadora.

**CASO 1**

**Gestión Inteligente de Inventarios y Préstamos**

**Priorización de Requerimientos (MoSCoW)**

|           |                                     |               |
| --------- | ----------------------------------- | ------------- |
| **ID**    | **Requerimiento**                   | **Prioridad** |
| **RQ-01** | Registro de elementos de inventario | Must Have     |
| **RQ-02** | Consulta de inventario              | Must Have     |
| **RQ-03** | Registro de ingresos y salidas      | Must Have     |
| **RQ-04** | Gestión de préstamos                | Must Have     |
| **RQ-05** | Registro de devoluciones            | Must Have     |
| **RQ-06** | Trazabilidad histórica              | Should Have   |
| **RQ-07** | Dashboard de indicadores            | Should Have   |
| **RQ-08** | Alertas de devolución               | Could Have    |
| **RQ-09** | Predicción de consumo mediante IA   | Could Have    |

**Reglas de Negocio**

**RN-01:** Todo elemento debe poseer un identificador único.

**RN-02:** No se puede prestar un elemento cuyo estado sea:

- Prestado

- Dañado

- Dado de baja

**RN-03:** Toda salida de inventario debe estar autorizada por un responsable.

**RN-04:** La devolución debe registrar el estado físico del elemento.

**RN-05:** Todo movimiento debe quedar auditado con:

- Usuario

- Fecha

- Hora

- Acción realizada

**RN-06:** El inventario nunca podrá tener cantidades negativas.

**Matriz de Trazabilidad**

|                   |              |            |
| ----------------- | ------------ | ---------- |
| **Requerimiento** | **Historia** | **Prueba** |
| **RQ-01**         | HU-01        | PA-01      |
| **RQ-02**         | HU-02        | PA-02      |
| **RQ-03**         | HU-03        | PA-02      |
| **RQ-04**         | HU-03        | PA-03      |
| **RQ-05**         | HU-04        | PA-03      |
| **RQ-06**         | HU-05        | PA-04      |
| **RQ-07**         | HU-05        | PA-06      |
