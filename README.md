# PERSA Comercializadora · catálogo web

Sitio estático de PERSA Comercializadora para mostrar tóner, tinta y rollos térmicos en Aguascalientes y atender consultas por WhatsApp. La versión copiada aquí es una base local de diciembre de 2026, pendiente de revisión antes de publicarse.

## Arranque local

Desde la raíz del repositorio, con Python 3.11 o posterior

```powershell
python -m http.server 8000 --directory sitio
```

Abrir `http://localhost:8000/`. La página también se puede abrir desde `sitio/index.html`, pero un servidor local facilita comprobar rutas y fichas.

## Reconstruir el sitio

```powershell
python herramientas/build_sitio.py
```

El generador utiliza la biblioteca estándar de Python. Lee `sitio/plantilla.html` y `sitio/productos.js`, y escribe `sitio/index.html`, fichas en `sitio/producto/`, `sitio/sitemap.xml` y `sitio/robots.txt`. Editar las fuentes, no solo los archivos generados. Los cuatro productos propios se definen en `PROPIOS` dentro del generador; los demás están en `productos.js`.

El catálogo usa búsqueda fija en el encabezado y filtros laterales por categoría, marca y compatibilidad; en pantallas pequeñas, los filtros se abren en un panel. La portada destaca el envío gratis en Aguascalientes y la atención de lunes a domingo. También conserva los productos PERSA, la ayuda por WhatsApp para identificar cartuchos y las preguntas frecuentes.

## Publicación en GitHub Pages

El workflow `.github/workflows/pages.yml` reconstruye el sitio con Python y publica únicamente `sitio/` al hacer push a `main`. También se puede iniciar manualmente desde la pestaña Actions. En Settings → Pages, selecciona GitHub Actions como fuente de publicación.

Antes de publicar, ajusta `DOM` en `herramientas/build_sitio.py` a la URL elegida; actualmente está configurado como `https://persa.mx`, que es un dominio previsto y no confirmado. La rama `feature/new-site` no se publica automáticamente; integra los cambios a `main` para iniciar el despliegue.

## Mapa de archivos

```text
.
├── AGENTS.md                      Reglas e instrucciones para agentes
├── README.md                      Arranque, mapa y estado
├── .github/
│   └── workflows/
│       └── pages.yml              Despliegue en GitHub Pages
├── herramientas/
│   └── build_sitio.py             Generador del catálogo y fichas
└── sitio/                         Carpeta raíz para hosting estático
    ├── plantilla.html             Fuente del inicio y código del buscador
    ├── estilos.css                Estilos compartidos
    ├── productos.js               Datos de productos no propios
    ├── index.html                 Inicio generado
    ├── producto/                  Fichas individuales generadas
    ├── img/                       Imágenes del sitio y productos
    ├── fonts/                     Tipografía local
    ├── aviso-de-privacidad.html    Borrador que requiere revisión
    ├── llms.txt                   Información pública para lectores automáticos
    ├── sitemap.xml                Generado
    └── robots.txt                 Generado
```

## Datos y publicación

Las imágenes y la tipografía incluidas en `sitio/` viajan con este repositorio. Algunos productos o fotos pueden ser provisionales; verificar su origen, derechos de uso, disponibilidad y compatibilidad antes de publicar. El catálogo refleja información histórica, no stock en tiempo real. Revisar precios y existencias antes de prometer disponibilidad.

El catálogo omite el precio si no hay un importe verificado. Para mostrarlo, agrega `precio` como número en pesos mexicanos al producto en `sitio/productos.js` o en `PROPIOS` dentro del generador y reconstruye el sitio.

El sitio sigue siendo estático y no tiene inicio de sesión ni edición compartida; cada cambio requiere actualizar las fuentes y reconstruirlo.

El generador contiene `https://persa.mx` para canonical, sitemap y datos estructurados. Es un valor previsto, no prueba de que el dominio esté comprado o el sitio publicado. Cambiarlo si se elige otro dominio. Revisar el aviso de privacidad con el asesor correspondiente antes de publicarlo. No subir credenciales, listas internas de proveedores, datos de clientes ni archivos de uso privado.

La documentación histórica y los materiales de trabajo de PERSA viven en el proyecto local `C:\PERSA`; este repositorio contiene únicamente el sitio y lo necesario para reconstruirlo.

## Inventario privado local

`herramientas/crear_inventario.py` crea una base SQLite nueva fuera del repositorio. Separa el catálogo histórico, la lista del proveedor y el conteo físico. Los costos se guardan como centavos enteros y el stock del proveedor conserva la fecha de la lista. El programa no publica productos ni modifica el sitio.

```powershell
python herramientas/crear_inventario.py --fuentes C:\PERSA\plan-2027\proveedor-2026-12-09 --fisico C:\PERSA\datos\inventario.csv --salida C:\PERSA\datos\inventario-interno-2026-12-09.sqlite3
```

Se importan consumibles con cinco o más unidades de la lista histórica y laptops de la selección de dos o más; son candidatos sujetos a revisión, no stock en tiempo real. Los rollos físicos se toman del conteo aproximado existente. Las imágenes apuntan a rutas de `sitio/` y se relacionan por número de parte exacto y único o por la relación ya existente en el catálogo. Las asociaciones necesitan revisión visual y los productos sin coincidencia se quedan sin imagen. La base no sustituye automáticamente los archivos del sitio y no debe subirse al repositorio porque contiene costos y datos del proveedor. El script no sobrescribe una base existente.

Para una página con varios usuarios o edición remota se puede migrar después a PostgreSQL con un servicio privado y publicar únicamente los campos aprobados. Antes de conectar la página, resolver productos duplicados, imágenes, precios y disponibilidad; este paso no crea un servidor ni cambia la página.
