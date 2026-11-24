# Permisos de health_fefo

Los grupos y permisos se definen en `health_fefo/security.xml`. Se aplican al
actualizar el módulo (`trytond-admin -u health_fefo`).

## Grupos

| Modelo | FEFO - Almacén central | FEFO - Áreas |
|---|---|---|
| Niveles de stock (`health_fefo.product_stock_level`) | Leer, crear, modificar, borrar | Solo leer |
| Productos (`product.product` y `product.template`) | Leer, crear, modificar, borrar | Solo leer |
| Lotes (`stock.lot`) | Leer, crear, modificar, borrar | Solo leer |
| Movimientos (`stock.move`) | Leer, crear, modificar, borrar | Leer y crear (no modificar ni borrar) |

## Cómo funcionan los permisos en Tryton 7.0

Esto se comprobó leyendo `trytond/ir/model.py`, clase `ModelAccess`:

- **Si un modelo no tiene ninguna regla `ir.model.access`, todos los usuarios
  tienen acceso total.** Por eso `security.xml` agrega una regla sin grupo y
  con todo en `False` para los niveles de stock. Sin esa regla, cualquier
  usuario podría seguir creando y borrando niveles.
- **Los permisos se suman entre grupos.** Para cada permiso se toma el máximo
  entre todas las reglas de los grupos del usuario y las reglas sin grupo.
  Basta con que un grupo lo dé para que el usuario lo tenga. Un grupo no
  puede quitar un permiso que otro grupo da.
- `product.product` también toma en cuenta los permisos de `product.template`.
  Para crear un producto hay que crear su plantilla, así que el grupo central
  tiene acceso completo a las dos.

Hay reglas que ya existían y siguen vigentes:

- Productos: todos pueden leer; solo "Product Administration" puede modificar.
- Lotes y movimientos: nadie tiene acceso salvo "Stock" (acceso completo).

**Importante:** un usuario de Áreas que también esté en "Stock",
"Product Administration" o en un grupo de GNU Health con más permisos va a
tener también esos permisos. Para que la restricción funcione, el usuario de
Áreas debe tener solo los grupos que necesita.

## Asignar usuarios

1. Entra como administrador y ve a **Administration → Users → Users**.
2. Abre el usuario.
3. En la pestaña **Access Permissions**, en la lista **Groups**, agrega
   "FEFO - Almacén central" o "FEFO - Áreas".
4. Revisa que no tenga otros grupos que den más permisos que los que quieres
   (ver la sección anterior).
5. Guarda. El usuario tiene que cerrar sesión y volver a entrar para que se
   apliquen los cambios.

El usuario `admin` se agrega automáticamente a "FEFO - Almacén central" para
que no pierda acceso a los niveles de stock.

## Limitaciones conocidas

- **Finalizar un movimiento:** el grupo Áreas puede crear movimientos en
  borrador, pero no tiene permiso para modificarlos. Los botones que cambian
  el estado ("Hecho", "Cancelar") modifican el movimiento, así que lo tiene
  que finalizar un usuario del almacén central o de "Stock". Si las áreas
  tienen que finalizar las salidas, hay que darles permiso de modificar.
- **Menú "Registrar consumo":** es un menú de primer nivel que solo ve el
  grupo Áreas. Muestra movimientos que salen de ubicaciones de tipo storage,
  en borrador o hechos. El permiso sobre ubicaciones es de solo lectura, pero
  no se limita a las de tipo storage.
- **Menú de niveles:** el menú de niveles de stock está en
  Inventario → Configuración, que solo ven los usuarios de
  "Stock Administration". Los grupos FEFO tienen permiso sobre el modelo,
  pero no ven ese menú a menos que se les dé acceso.

## Pruebas manuales

Hazlas después de actualizar el módulo, con un usuario de prueba que solo
tenga el grupo "FEFO - Áreas".

**(a) El admin crea un producto de prueba**
1. Entra como `admin`.
2. En Productos → Productos, crea "Producto prueba FEFO" y guarda.
3. Resultado esperado: se guarda sin errores.

**(b) Un usuario de Áreas intenta crear un producto**
1. Entra con el usuario de prueba de Áreas.
2. En Productos → Productos, intenta crear un producto nuevo y guardar.
3. Resultado esperado: error de permisos (acceso denegado) y el producto no
   se crea. Si se crea, revisa qué otros grupos tiene el usuario.

**(c) El usuario de Áreas registra una salida**
1. Entra con el usuario de prueba de Áreas.
2. Crea un movimiento de stock (`stock.move`) desde la ubicación de
   almacén hacia la ubicación del área, con el producto y lote de la prueba
   (a), y guarda.
3. Resultado esperado: el movimiento se guarda en estado borrador.
4. Si intenta borrarlo o marcarlo como "Hecho", debe dar error de permisos
   (ver Limitaciones conocidas).
