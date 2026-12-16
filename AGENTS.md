# Instrucciones para agentes · sitio PERSA

## Contexto

- Usar español de México.
- PERSA vende tóner, tinta y rollos térmicos en Aguascalientes con atención y entrega a domicilio.
- No mencionar la existencia de un local para visitar ni ofrecer reparación de impresoras.
- Leer `README.md` antes de modificar el repositorio.
- El proyecto original y materiales privados pueden estar en `C:\PERSA`. Si no están disponibles, no asumir su contenido.

## Arquitectura

- `sitio/` contiene el sitio que se publica.
- `sitio/plantilla.html`, `sitio/estilos.css`, `sitio/productos.js`, `sitio/img/` y `herramientas/build_sitio.py` son fuentes principales.
- Los cuatro productos propios se definen en `PROPIOS` dentro de `herramientas/build_sitio.py`.
- `sitio/index.html`, `sitio/producto/*.html`, `sitio/sitemap.xml` y `sitio/robots.txt` son salida generada.
- Editar las fuentes y ejecutar el generador; no modificar únicamente archivos generados.

## Comandos

- Arranque local desde la raíz: `python -m http.server 8000 --directory sitio`
- Abrir `http://localhost:8000/`.
- Reconstruir desde la raíz: `python herramientas/build_sitio.py`
- Después de cambios funcionales o visuales, revisar las rutas principales y las fichas en navegador de escritorio y móvil.
- No existe una suite de pruebas ni un flujo de compilación adicional documentado en el repositorio.

## Datos y publicación

- Verificar derechos de imágenes y tipografía, vigencia, stock, compatibilidad y condiciones comerciales antes de publicar.
- No exponer proveedores, costos, datos de clientes, credenciales ni archivos privados.
- `persa.mx` es un dominio previsto dentro de `DOM`, no una confirmación de propiedad.
- El aviso de privacidad es un borrador.
- No publicar ni cambiar DNS, dominio, cuentas, precios o existencias sin instrucción y datos verificables.
- Evitar promesas, cifras o existencias no verificadas.

## Diseño y contenido

- Mantener el diseño y tono aprobados.
- Mostrar propuestas visuales antes de implementar cambios importantes de estilo.
- CTA de contacto PERSA: WhatsApp 449 170 5456.
- No escribir dos puntos en copys o textos visibles de la página.
- No introducir emojis en imágenes o láminas.

## Al cerrar una tarea

- Resumir los cambios realizados.
- Indicar las verificaciones ejecutadas.
- Señalar riesgos pendientes, datos no comprobados o decisiones que requieren aprobación.
- No borrar ni sobrescribir cambios ajenos.
