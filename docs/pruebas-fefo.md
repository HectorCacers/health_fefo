# Pruebas de FEFO en la asignación de salidas

FEFO (primero en vencer, primero en salir) se aplica cuando Tryton **asigna**
un movimiento de salida (`stock.move.assign_try`). El código está en
`health_fefo/stock_move_fefo.py` y la regla de orden en `health_fefo/fefo.py`
(`clave_fefo` y `esValido`).

## Cómo funciona

- **Movimiento sin lote:** Tryton elige el lote. Si un lote no alcanza,
  divide el movimiento en uno por lote.
- **Orden:** primero se respeta el orden de ubicaciones que ya usa Tryton
  (la ubicación de origen primero, luego sus hijas). Dentro de cada ubicación:
  1. lotes con fecha de vencimiento, del que vence antes al que vence después;
  2. lotes sin fecha;
  3. stock sin lote.

  En empate, va primero el lote con menor id.
- **Lotes vencidos** (vencimiento anterior a hoy) no se asignan nunca. Un lote
  que vence hoy sí se asigna.
- **Movimiento con lote elegido a mano:** se respeta ese lote y no se
  reasigna.
- **Fecha de referencia:** la fecha de hoy (`ir.date`), no la fecha planificada
  del movimiento.
- **Stock insuficiente:** se asigna lo que haya en orden FEFO. El resto queda
  como un movimiento en borrador sin lote y el envío queda en espera.

## Preparación

1. Actualiza el módulo: `trytond-admin -u health_fefo` (con el servidor
   detenido o según tu procedimiento habitual).
2. Entra como `admin`.
3. Usa **un producto distinto para cada caso** (por ejemplo "FEFO prueba a",
   "FEFO prueba b", ...), tipo bien (no consumible), para que el stock de un
   caso no afecte a otro.
4. Crea los lotes en **Inventario → Lotes** con su número y, en el campo
   **Expiration Date**, la fecha indicada (vacío si es "sin fecha").
5. Carga el stock de cada lote en la ubicación de almacenamiento del
   almacén (por ejemplo con un inventario en **Inventario → Inventarios**,
   una línea por lote, y confírmalo).

## Cómo hacer una salida y asignarla

1. Ve a **Inventario → Envíos internos** y crea uno nuevo.
2. Origen: la ubicación de almacenamiento donde cargaste el stock. Destino:
   otra ubicación (por ejemplo la del área).
3. Agrega una línea con el producto del caso y la cantidad indicada.
   **Deja el lote vacío** (salvo en el caso e).
4. Pulsa **Esperar** y luego **Asignar**.
5. Revisa la pestaña de movimientos del envío: columnas **Lote** y
   **Cantidad**. Si hay varias líneas, el movimiento se dividió por lote.

## Casos

### a. Dos lotes con vencimientos distintos

- Stock: lote A vence 2027-03-31 con 10 u; lote B vence 2026-12-31 con 10 u.
- Salida: 5 u.
- **Resultado esperado:** un movimiento de 5 u del **lote B**. El envío queda
  asignado.
- **Cómo verificar:** en los movimientos del envío, Lote = B y Cantidad = 5.

### b. Lote sin fecha

- Stock: lote C sin fecha con 10 u; lote D vence 2027-01-31 con 4 u.
- Salida 1: 3 u.
  - **Resultado esperado:** un movimiento de 3 u del **lote D**.
- Cancela ese envío (o usa otro producto con el mismo stock) y crea la
  salida 2: 6 u.
  - **Resultado esperado:** dos movimientos: **4 u del lote D** y **2 u del
    lote C**.
- **Cómo verificar:** columnas Lote y Cantidad de los movimientos. El lote
  sin fecha solo aparece cuando D no alcanza.

### c. Un lote no alcanza

- Stock: lote A vence 2027-01-31 con 3 u; lote B vence 2027-06-30 con 10 u.
- Salida: 8 u.
- **Resultado esperado:** dos movimientos asignados: **3 u del lote A** y
  **5 u del lote B**. El envío queda asignado.
- **Cómo verificar:** dos líneas en los movimientos; la suma es 8.

### d. Lote vencido

- Stock: lote E vence 2026-01-31 (antes de hoy) con 10 u, y ningún otro lote
  del producto.
- Salida: 5 u.
- **Resultado esperado:** **no se asigna nada**. El movimiento queda en
  borrador sin lote, por 5 u, y el envío queda en espera.
- **Cómo verificar:** el lote del movimiento sigue vacío y el estado no es
  "Asignado". Si además agregas un lote F no vencido con stock, al pulsar
  Asignar de nuevo debe tomar F y nunca E.

### e. Lote elegido a mano

- Stock: lote A vence 2026-12-31 con 10 u; lote B vence 2027-06-30 con 10 u.
- Salida: 5 u, con **Lote = B elegido en la línea** antes de pulsar Esperar.
- **Resultado esperado:** un movimiento de 5 u del **lote B**, aunque A
  venza antes.
- **Cómo verificar:** Lote = B en el movimiento.

## Limitaciones

- **FEFO no aplica a movimientos que pasan directo de borrador a Hecho.**
  Eso incluye el consumo que registran las áreas (menú "Registrar consumo") y
  el asistente de recetas de GNU Health, que llama a `do` sin asignar antes.
  En esos casos el lote sigue siendo el que elige el usuario.
- **Las pruebas automáticas cubren solo la lógica pura** (`clave_fefo` y
  `esValido`, en `health_fefo/tests/test_fefo_asignacion.py`). La asignación
  real, la división de movimientos y la lectura de fechas de los lotes se
  prueban en la aplicación con los casos de arriba.
- **Consumibles:** si el producto es consumible, Tryton fuerza el faltante
  desde la ubicación de origen sin lote, así que el movimiento queda asignado
  aunque no haya stock suficiente (comportamiento normal de Tryton).
