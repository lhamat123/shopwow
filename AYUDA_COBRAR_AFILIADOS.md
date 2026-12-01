# Cómo se cobra por afiliación (ventas hechas desde tus enlaces)

## 1. Qué pasa cuando alguien compra
1. Una persona entra en tu web y pulsa "Ver oferta". Ese enlace lleva **tu identificador de afiliado** (en la URL o en un enlace de seguimiento de la red).
2. La tienda (o la red de afiliados) guarda una **cookie** en su navegador. Es la que dice "esta visita vino de shopwow".
3. Si compra mientras la cookie sigue vigente, la venta se **atribuye a ti**. La duración de la cookie depende de cada programa (de horas a semanas): léela en sus condiciones.
4. La venta aparece en tu panel como **pendiente**. No es dinero todavía.
5. Pasado el plazo de devoluciones/validación (suele ser de semanas) la tienda la marca como **confirmada**. Si el cliente devuelve el producto, la comisión se **cancela**.
6. Cuando tu saldo confirmado supera el **mínimo de pago** del programa, te pagan en el siguiente ciclo (normalmente mensual), por transferencia, PayPal o cheque regalo según el programa.

Resumen: venta → pendiente → confirmada → saldo mínimo → pago. El cobro llega semanas o meses después de la compra.

## 2. De dónde sale tu dinero
- **Comisión**: un porcentaje del precio sin impuestos, distinto por programa y por categoría de producto. En electrónica suele ser baja, así que importa el volumen. Mira la tabla vigente de cada programa, cambia con el tiempo.
- Cobras por **cualquier compra** que haga esa persona en la tienda durante la validez de la cookie, aunque compre otro producto distinto del que viste en tu web (según las reglas de cada programa).
- No cobras por clics, solo por ventas validadas (salvo programas concretos con otra mecánica).

## 3. Dónde ver lo que ganas
Cada programa tiene su panel: clics, ventas pendientes, confirmadas, canceladas y pagos. Mira el panel de cada uno una vez por semana. Con muchas tiendas conviene agruparlas en una red (Awin, etc.) y cobrar todo junto.

## 4. Qué NO hacer (te cierran la cuenta)
- Comprar tú mismo con tus enlaces o pedir a familiares que lo hagan.
- Ocultar que son enlaces de afiliado. La web ya lo declara en el pie y en la página de afiliación; no lo quites.
- Poner precios o ofertas falsas, o enlaces que no coincidan con lo que dices.
- Pujar con tu nombre de marca en anuncios ni usar cupones/códigos que no sean tuyos. Lee las condiciones.
- Cada programa tiene reglas propias (por ejemplo, frases obligatorias de afiliado): revísalas al darte de alta.

## 5. Impuestos (España, orientativo)
Las comisiones son ingresos de una actividad económica. Habla con un gestor o con la Agencia Tributaria sobre alta como autónomo, IVA, IRPF y facturas a cada programa (si cobras de una empresa extranjera, tiene reglas distintas). Esto no es asesoría fiscal.

## 6. Por dónde empezar con shopwow
1. Alta en los programas de las tiendas con más ofertas (ver `ENLACES_AFILIADO.md`: PcComponentes, PowerPlanet, MediaMarkt, Fnac, Amazon, El Corte Inglés).
2. Pega tus enlaces en `ENLACES_AFILIADO.csv` → `python3 enlaces_afiliado.py aplicar` → `python3 generar.py` → sube los cambios a GitHub.
3. Rellena `sitio.legal` en `productos.json` (tu nombre y contacto) y publica.
4. Espera tráfico (SEO tarda semanas o meses) y revisa los paneles cada semana.
5. Cuando haya ventas, reinvierte en mejorar las fichas que más visitas reciben.
