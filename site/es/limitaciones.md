# Limitaciones

*In English: [Limitations](../limitations.md).*

**Lee esto antes de usar un resultado.** AeroTESS está hecho para aprender un método, comparar alternativas y ver tendencias. **No está validado. No lo uses para decisiones de diseño reales.**

Esta página tiene tres listas y una comprobación corta para cada cálculo. Las listas son: lo que es débil en la edición `corrected`, la que usa `aerotess run` si no dices nada; las entradas con las que hay que tener cuidado, en las dos ediciones; y los errores conocidos de la edición `legacy`, que da los resultados [del programa original](../about.md#acknowledgements).
Las páginas sobre [la edición corregida](../corrected-edition.md) y sobre [la comparación con aviones reales](../comparison.md) están en inglés.

(limites-de-la-edicion-corregida)=
## Lo que la edición corregida todavía no hace bien

La edición `corrected` repara [los errores que se encontraron](../corrected-edition.md) en las fórmulas del programa original. Quedan estos puntos débiles. La mayoría vale también para `legacy`, a menudo con otras cifras; donde `legacy` se comporta de otra manera, la línea lo dice.

| Punto débil | Dónde lo notarás |
|---|---|
| [**El empuje del motor sale de la longitud de despegue**]{#lim-thrust} y de poco más | En 33 aviones reales queda entre 0,65 y 1,31 veces el empuje real. [Si conoces el empuje, indícalo](#care-thrust) |
| [**El consumo de combustible apenas depende de la relación de derivación**]{#lim-bypass}: solo baja un 5 % entre una relación de 4,5 y una de 12. En `legacy` baja un 25 % en el Caso A: no compares motores con resultados de ediciones distintas | Los motores nuevos gastan demasiado en el programa: alrededor de un 23 % en dos aviones de la [comparación](../comparison.md#comparison-weak). Si conoces el consumo en crucero, indica `engine.sfcCR` |
| [**Los depósitos salen pequeños**]{#lim-tanks} en la mayoría de los aviones: el combustible no cupo en 19 de 23 aviones comerciales | El programa avisa con el combustible de la misión y la capacidad de los depósitos, `fuel.mFuelMAX`. El diseño conserva su combustible, pero el diagrama de carga de pago y alcance se corta en los depósitos, y sus puntos A, B y C no pertenecen a este diseño |
| [**El cálculo pone los motores del ala demasiado adelante**]{#lim-engine-position}, alrededor de 1 m en el Caso A y 3 m en el 747-400. En `legacy` los pone unos 0,7 m demasiado atrás en el Caso A | `engine.xEngine` y, un poco, el equilibrio del avión. En el fichero CPACS de `corrected` los motores cuelgan en su sitio del ala, así que no están en `engine.xEngine` |
| [**El fichero CPACS tiene como mucho dos motores**]{#lim-more-engines}, uno a cada lado | Un avión de tres o cuatro motores se dibuja con dos. `aerotess view` y `aerotess export` lo dicen. Masas, resistencia y empuje los cuentan todos |
| [**El fuselaje del fichero CPACS es redondo**]{#lim-drawn-fuselage}, también si das una altura y una anchura distintas. Y si el fuselaje mide menos de unas 5 veces su diámetro, el morro y la cola se solapan | Solo el fichero CPACS. `aerotess view` y `aerotess export` lo dicen. Si el morro y la cola se solapan, `aerotess export` no escribe ningún fichero |
| [**La masa de las alas esbeltas deja de crecer**]{#lim-slender-wing}: en el Caso A solo crece hasta un alargamiento de unos 12,5, y después baja | Un estudio del alargamiento no encuentra el mejor valor, o encuentra uno falso. [Mira el estudio](../python.md#study-the-aspect-ratio) (en inglés). `corrected` muestra una línea por encima de 13 |
| [**No hay margen estático**]{#lim-static-margin}. Las colas se dimensionan con coeficientes estadísticos. `aircraft.static_margin` es una constante del programa, y `aircraft.posNP` no cuenta el fuselaje ni los motores | No juzgues la estabilidad de tu avión con estos dos valores |
| [La longitud de despegue calculada]{#lim-field-length} no cuenta la distancia entre el despegue y la velocidad segura de subida | `aircraft.sTOFLISA`, y `aircraft.sTOFL` si no la das: de media un 10 % corta en 22 aviones comerciales, de 0,61 a 1,30 veces la real, y demasiado larga cuando el avión apenas sube con un motor parado. En `legacy` salen demasiado largas [por otra razón](#err-v1-search). No dimensionan nada |
| [Los aviones muy pesados de largo alcance]{#lim-heavy} quedan fuera de los datos de la fórmula de la masa del ala | La masa en vacío es incierta; la del 747-400 sale un 22 % alta. `corrected` muestra una línea |
| [Los aviones pequeños]{#lim-small}: las fórmulas de masa se hicieron para reactores de más de 40 t | Las masas son inciertas. `corrected` muestra una línea |
| [Motores traseros]{#lim-rear-pylon}: la fórmula de la masa de los pilones puede contar dos veces el número de motores | `pylon.mPylon`. Los datos en que se basa la fórmula no están publicados, así que no está decidido |
| [La masa del tren de aterrizaje no depende de la altura del ala]{#lim-gear-wing} (en `legacy` sí), y la masa de un montante falta en el equilibrio | Poco |
| [La amortización en el coste de propiedad]{#lim-depreciation} parece equivocada. No se pudo leer su fuente | `aircraft.COO`. El coste de operación `aircraft.DOC` no la usa |

**Cuando el programa sale del rango de una fórmula, casi siempre lo dice.** Lee los avisos de cada cálculo.

Lo lejos que quedan los resultados de los aviones reales está en la página [Comparison with real aircraft](../comparison.md).

## Entradas con las que hay que tener cuidado

Cada línea dice para qué edición vale.

- [**Los nombres mal escritos**]{#care-names} y las comas decimales *(las dos ediciones)* no detienen el cálculo. El programa muestra [un aviso](../input.md#a-value-that-the-program-does-not-use) (en inglés) y sigue sin tu valor.
- [**`factor`, el factor tecnológico**]{#care-factor} *(distinto)*. En `corrected` multiplica una vez un valor calculado; junto a un valor que das tú no se usa, y el programa lo dice. En `legacy` se aplica dos veces a los valores calculados: 0.8 actúa como 0.64. Para una reducción del 20 % escribe allí la raíz cuadrada, 0.894.
- [**Relación de derivación**]{#care-bypass}, `engine.bypassRatio` *(distinto)*: indícala siempre. Sin ella, `corrected` no calcula, y `legacy` toma 4,0 y avisa. En las dos ediciones, la fórmula del diámetro del motor se hizo para valores de 0 a 6, más o menos. Los motores más nuevos los superan, y para esto no hay aviso:
  comprueba `engine.dEngine` o indica tú el diámetro.
- [**Mach y altitud de crucero**]{#care-mach-altitude} *(las dos ediciones)*: indica siempre `aircraft.machCR` y `aircraft.altCR`. Sin número de Mach, el consumo en crucero es cero; el programa avisa de que el resultado no es posible. Si pones la altitud como `atmosphere.hCR`, la sustituye por 11 155 m y te avisa.
- [**Temperatura**]{#care-temperature}, `atmosphere.deltaT` *(distinto)*: sin ella el programa toma un día 15 °C por encima del estándar. Para el despegue ese día es peor que uno estándar, sobre todo en `legacy`, donde el motor además [pierde empuje](#err-hot-day). Pon 0 cuando compares con datos de un día estándar.
- [**Empuje**]{#care-thrust} *(distinto)*: si conoces el motor, indica `engine.thrustTOISA`, el empuje de un motor en newtons a nivel del mar y en un día estándar. En `corrected` basta con eso. En `legacy` indica también `engine.thrustTO`: 0.896 veces ese valor con la temperatura por defecto, o el mismo valor si `atmosphere.deltaT` es 0.
  La longitud de despegue ya no dimensiona entonces el motor: compruébala aparte.
- [**Clases de la cabina**]{#care-classes}, `fuselage.nClasses` *(las dos ediciones)*: sin este dato el programa toma dos. Con tres clases pesan más los asientos y las cocinas: en tres aviones de fuselaje ancho, la masa en vacío es entre un 8 y un 10 % menor con dos clases que con tres. Por encima de 8 000 km de alcance de diseño el programa muestra una línea. `legacy` no tiene un valor para una clase
  (toma la fórmula de dos) y da 0 kg para más de tres.
- [**Combustible de contingencia**]{#care-contingency}, `fuel.fContingency` *(solo `corrected`)*: es una fracción, 0.05 para un 5 %.
- [**Masa al despegue fija**]{#care-fixed-mass} *(distinto)*: indica también el alcance de diseño o el combustible de la misión. Sin ellos, `corrected` no converge. `legacy` dice `converged`, con un alcance que no tiene sentido.
- [**Campo de despegue corto**]{#care-field-length} *(las dos ediciones)*: el empuje calculado puede salir muy alto, y con él la masa de los motores y la masa en vacío. Compara la relación empuje/peso con la de un avión parecido. Por debajo de 1 006 m, `corrected` toma el empuje de 1 006 m y lo dice.
- [**Datos de más**]{#care-too-many-inputs} *(las dos ediciones)*: si fijas a la vez superficie, envergadura y alargamiento, superficie del ala y longitud de aterrizaje, o masa, alcance y combustible, el programa no comprueba que sean compatibles. Con una masa al despegue demasiado pequeña, el combustible de la misión sale negativo; el programa dice `converged`, y un aviso dice que el resultado no es posible.
- [**Alas muy pequeñas o de poco alargamiento**]{#care-slats} *(las dos ediciones)*: la superficie de los slats, las piezas móviles del borde de ataque, puede salir negativa.
- [**Torsión del ala**]{#care-twist}, `wing.twist` *(las dos ediciones)*: el ángulo de la punta del ala respecto al fuselaje, −2° si no das nada. En la raíz el fichero CPACS tiene 4°, como giro de toda el ala. Con montante cambia el significado: la punta tiene 4° más `wing.twist`.
- [**Superficie de una cola**]{#care-tail-area} *(solo `legacy`)*: si das `htp.refArea` o `vtp.refArea`, da también el alargamiento de esa cola. Solo con la superficie, `legacy` no converge nunca. Muestra un aviso antes de empezar. En `corrected` basta con la superficie.
- [**Cola en T**]{#care-ttail} *(solo `legacy`)*: indica la masa de la cola horizontal, `htp.mHtp`, como valor fijo, porque `legacy` [la pierde](#err-ttail).
- [**Formas del ala 2 y 4**]{#care-wing-shape}, `wing.LoD` *(las dos ediciones)*: el programa no escribe el fichero CPACS de estas alas, porque no sería válido, y muestra un aviso. `aerotess view` no las puede mostrar. Usa los valores de `aerotess.m`.

(errores-conocidos-en-las-formulas)=
## Errores conocidos de la edición `legacy`

Esta edición da los resultados del programa original, con sus errores, para poder repetir resultados antiguos. Los errores se encontraron leyendo el código y se han comprobado. **La edición `corrected` no los tiene:** la última columna enlaza con la corrección (en inglés). El *Caso A* es el primer avión de [Examples](../examples.md).
Cada efecto es el de una corrección hecha sola, en `legacy`. La página [The corrected edition](../corrected-edition.md) suma las correcciones una tras otra, y por eso sus cifras pueden ser algo distintas.
Las ecuaciones, con sus fuentes y sus errores, están (en inglés) en las páginas sobre [masas y combustible](../model-masses.md), [aerodinámica](../model-aerodynamics.md), [propulsión](../model-propulsion.md), [actuaciones](../model-performance.md), [colas y equilibrio](../model-stability.md) y
[costes](../model-costs.md).

| Qué calcula mal `legacy` | Dónde lo notarás | En `corrected` |
|---|---|---|
| [**Al factor de Oswald le falta un término**]{#err-oswald}. Este factor dice cuánta resistencia causa la sustentación | **La eficiencia aerodinámica en crucero sale demasiado alta y el combustible demasiado bajo.** Con la fórmula correcta, en el Caso A la eficiencia baja un 7 % y el combustible sube un 10 %. En casi todos los demás diseños de prueba baja entre un 1 % y un 11 %, y en uno, un 18 % | [Factor de Oswald](../corrected-edition.md#fix-oswald-factor) |
| [La velocidad verdadera en subida y descenso sale demasiado baja]{#err-climb-speed} | La subida dura demasiado: 40,6 minutos en el Caso A, y 25,5 con la fórmula correcta. El combustible de subida y descenso sale alto | [Velocidad en subida](../corrected-edition.md#fix-climb-speed) |
| [El precio del combustible por kilogramo está mal convertido]{#err-fuel-price} | 0,41 $/kg en lugar de 0,64. El coste del combustible sale bajo | [Precio del combustible](../corrected-edition.md#fix-fuel-price) |
| [La masa de los motores cuenta dos veces en el coste de capital]{#err-engine-capital} | El coste de capital sale alto | [Precio de los motores](../corrected-edition.md#fix-engine-price) |
| [Las fuerzas aerodinámicas en la carrera de despegue salen diez veces menores]{#err-takeoff-run} | En la longitud de despegue, pero solo cuando la calcula el programa | [Longitud calculada](../corrected-edition.md#fix-calculated-field-length) |
| [El punto neutro queda demasiado atrás]{#err-neutral-point}. En ese punto actúa la sustentación de todo el avión cuando cambia su ángulo | 1,06 m en el Caso A. El avión parece más estable de lo que es | [Punto neutro](../corrected-edition.md#fix-neutral-point) |
| [La cuerda media aerodinámica se sitúa a la mitad de su posición lateral]{#err-mac-position}. Esta cuerda representa a toda el ala en el equilibrio del avión | El ala queda demasiado atrás, unos 3,3 m en el Caso A, y las colas salen demasiado grandes | [Cuerda media](../corrected-edition.md#fix-mean-chord) |
| [La masa del tren de morro no está en la masa en vacío]{#err-nose-gear} | Faltan unos 540 kg en el Caso A | [Tren de morro](../corrected-edition.md#fix-nose-gear) |
| [El combustible de despegue cuenta un solo motor, con el consumo de crucero]{#err-takeoff-fuel} | Los dos errores se compensan en parte | [Combustible de despegue](../corrected-edition.md#fix-take-off-fuel) |
| [La cuerda en los depósitos se calcula con la mitad de la semienvergadura]{#err-tank-chord} | El centro de gravedad del combustible está desplazado | [Centros de gravedad](../corrected-edition.md#fix-centres-of-gravity) |
| [Errores pequeños en la posición de las colas]{#err-tail-position}: se usa el borde trasero en lugar del delantero, la deriva cuenta con la mitad de su altura y el diedro desplaza el estabilizador horizontal hacia atrás | Con las posiciones correctas, la masa al despegue del Caso A cambia menos de un 0,1 % | [Centros de gravedad](../corrected-edition.md#fix-centres-of-gravity) |
| [La resistencia de los flaps se divide por su superficie]{#err-flap-drag} | Los flaps casi no tienen resistencia en despegue y aterrizaje | [Resistencia de los flaps](../corrected-edition.md#fix-flap-drag) |
| [La resistencia del tren extendido usa la masa del tren, y no la del avión al aterrizar]{#err-gear-drag} | La resistencia del tren extendido sale unas diez veces menor | [Resistencia del tren](../corrected-edition.md#fix-gear-drag) |
| [El motor se dimensiona para un día 15 °C más cálido que el estándar, con una pérdida de empuje que los motores modernos no tienen hasta esa temperatura]{#err-hot-day} | El empuje del motor es un 11,6 % mayor que el que pide el despegue. Motores y pilones pesan más | [Día cálido](../corrected-edition.md#fix-hot-day) |
| [**Con cola en T se pierde la masa de la cola horizontal**]{#err-ttail}: se queda en cero | El avión sale demasiado ligero. En la cola en T de [Examples](../examples.md#t-tail) faltan unos 620 kg. Con ellos, la masa al despegue sube unos 1 200 kg | [Cola en T](../corrected-edition.md#fix-t-tail) |
| [La masa del fuselaje no tiene en cuenta la forma de la sección]{#err-fuselage-shape} | Solo cuando el fuselaje es más alto que ancho, o más ancho que alto | [Forma del fuselaje](../corrected-edition.md#fix-fuselage-shape) |
| [En la masa del tren de aterrizaje están cambiados los factores de ala baja y ala alta]{#err-gear-wing} | El tren de un avión de ala baja pesa un 8 % de más, unos 230 kg en el Caso A. Con ala alta pesa un 7 % de menos | [Masa del tren](../corrected-edition.md#fix-gear-mass) |
| [La masa al aterrizaje se calcula con el alcance en metros, en una fórmula hecha para kilómetros]{#err-landing-mass} | La masa al aterrizaje sale baja, sobre todo con alcances cortos. En el Caso A sale un 2 % baja, y la longitud de aterrizaje, 55 m corta. Si el aterrizaje dimensiona el ala, el ala sale pequeña | [Masa al aterrizaje](../corrected-edition.md#fix-landing-mass) |
| [La flecha del borde de ataque de la deriva sale demasiado grande]{#err-fin-sweep} | 41,4° en lugar de 36,1° en el Caso A, también en el fichero CPACS y en todas las imágenes. Las superficies de las colas cambian menos de un 4 % en los tres ejemplos | [Geometría de las colas](../corrected-edition.md#fix-tail-geometry) |
| [Solo con la superficie de una cola, su alargamiento sale el doble de lo correcto]{#err-tail-area} | El cálculo no converge; mira [más arriba](#care-tail-area) | [Geometría de las colas](../corrected-edition.md#fix-tail-geometry) |
| [**El consumo de combustible en crucero sale alrededor de un 20 % alto**]{#err-engine-flow} con una relación de derivación cercana a 5. Con una de 12 es entre un 5 y un 7 % menor que en `corrected`. El caudal de aire del motor se calcula con una fórmula de despegue, pero con el empuje de crucero | El combustible de la misión sale alto. Solo con el caudal correcto, el Caso A necesita un 18 % menos de combustible y pesa un 5 % menos. Los dos errores siguientes ocultan una parte de este | [Caudal de aire](../corrected-edition.md#fix-air-flow) |
| [El consumo de combustible en subida es el mismo para todos los motores]{#err-climb-fuel}, 0,04 kg por newton y hora | Es entre un 22 y un 35 % bajo, y con él el combustible de la subida | [Consumo en subida](../corrected-edition.md#fix-climb-consumption) |
| [No hay combustible de contingencia]{#err-contingency}, aunque las normas lo exigen | Las reservas salen pequeñas | [Contingencia](../corrected-edition.md#fix-contingency) |
| [Cuando se da el combustible y se calcula el alcance, la resistencia usa el factor de Oswald del ala sola]{#err-cruise-time} | El diagrama de carga de pago y alcance: en el Caso A su primer punto está 57 km más allá del alcance de diseño | [Crucero con combustible dado](../corrected-edition.md#fix-cruise-time) |
| [Los flaps dan poca sustentación en el despegue]{#err-takeoff-lift}: 0,6 en todos los aviones, cuando los datos publicados dan cerca de 0,77 | El despegue pide demasiado empuje y los motores salen grandes. Con 0,77, la masa al despegue del Caso A baja un 1,5 %. Puedes dar tu propio valor, `wing.flap.dCLmaxTO` | [Sustentación de los flaps](../corrected-edition.md#fix-flap-lift) |
| [Los márgenes sobre la velocidad de pérdida son antiguos, 1,3 en la aproximación y 1,2 en el despegue]{#err-stall-margins}. La sustentación máxima del programa es un valor a 1 g, y le corresponden 1,23 y 1,13 | Con los márgenes correctos, la longitud de aterrizaje del Caso A es un 10 % menor. Si el aterrizaje dimensiona el ala, el ala sale grande | [Márgenes de pérdida](../corrected-edition.md#fix-stall-margins) |
| [En un día cálido, la fórmula de la longitud de despegue usa la presión del aire en lugar de la densidad]{#err-takeoff-density} | A 30 °C el despegue pide un 5 % menos de empuje que la fuente de la fórmula. La pérdida de empuje en día cálido, más arriba, actúa en sentido contrario y es mayor | [Densidad del aire](../corrected-edition.md#fix-air-density) |
| [La longitud de despegue calculada no está equilibrada]{#err-v1-search}. El programa no encuentra la velocidad a la que frenar y seguir tras un fallo de motor necesitan la misma longitud | `aircraft.sTOFLISA`, y `aircraft.sTOFL` si no la das, salen demasiado largas: 3 047 m en el Caso A, donde una búsqueda equilibrada da 2 039 m. No uses estos dos valores. No dimensionan nada | [Longitud calculada](../corrected-edition.md#fix-calculated-field-length) |
| [El coste del combustible cuenta también las reservas]{#err-cost-reserves}, aunque un vuelo normal no las quema | En el Caso A el coste del combustible sale por esto un 19 % alto. Casi compensa los errores del precio del combustible y del coste de capital: el coste total es más o menos correcto, pero su reparto no. En el coste de mantenimiento una constante es 57,7 en lugar de 57,5: 0,2 € por vuelo | [Reservas](../corrected-edition.md#fix-reserve-fuel) |
| [En el fichero CPACS de un ala con montante, la sección del montante tiene un ángulo equivocado]{#err-strut-twist} | 1,2° en lugar de unos 2,8° en el ejemplo con montante. Ningún otro resultado lo usa | [Sección del montante](../corrected-edition.md#fix-strut-section) |
| [El coeficiente de sustentación de la carrera de despegue usa el factor de Oswald del ala sola]{#err-roll-lift} | `aircraft.cLROLL` sale un 4 % alto en el Caso A. Los demás resultados de los ejemplos no cambian | [Sustentación en la carrera](../corrected-edition.md#fix-best-lift) |
| [En el fichero CPACS, las cuerdas en flaps, slats y alerones no son las del ala]{#err-control-surfaces}, y un segundo slat mide el doble de lo que debe | Hasta un 10 % en la cuerda. Con dos slats en la parte exterior del ala, el programa puede pararse al escribir el fichero | [Superficies móviles](../corrected-edition.md#fix-control-surfaces) |
| [En el fichero CPACS, el ala está demasiado atrás]{#err-drawn-wing}, un 17 % de su cuerda media en el Caso A, y pierde su diedro | El fichero CPACS, `aerotess view` y `aerotess export`, que te dicen la distancia. La superficie y la flecha son correctas. Ningún resultado de `aerotess.m` usa esta posición. Los ficheros de `corrected` de la versión 0.3 tienen el ala hasta 3,2 m demasiado adelante | [Posición del ala](../corrected-edition.md#place-of-the-wing) |
| [Algunas formas detienen el programa al escribir el fichero CPACS]{#err-file-parts}, por ejemplo `htp.LoD` 0 y 6 o `wing.LoD` 6 | No obtienes ningún resultado | [Formas en el fichero](../corrected-edition.md#fix-file-parts) |

**Estos errores se compensan entre sí.** Con todas las correcciones juntas, el combustible del Caso A cambia solo un @{calc:editions.fuel.mFM|+1} % y la masa al despegue un @{calc:editions.aircraft.mTOM|+1} %, aunque una corrección, hecha sola, cambia el combustible hasta un 18 %. El empuje del motor cambia un @{calc:editions.engine.thrustTOISA|+0} %.
Que la masa total sea razonable no demuestra que lo sea cada parte.

Además, `legacy` [empieza el cálculo de una forma](../corrected-edition.md#fix-bounds) que a menudo no converge, sobre todo con aviones de fuselaje ancho: tus datos no tienen por qué estar mal. Usa `corrected`.

## Qué comprobar siempre

1. **`converged` significa que los números han dejado de cambiar,** no que el diseño sea bueno.
2. **Lee los avisos.** Nombran las entradas que no se han usado, los resultados que no son posibles y las fórmulas usadas fuera de su rango.
3. [**Algunos resultados van a saltos.**]{#check-rounding} Un cambio pequeño en la entrada puede producir un salto, por ejemplo con un alcance de [5 550 km](../how-it-works.md#rules-that-make-steps). `legacy` redondea además la relación empuje/peso a tres decimales.
4. **Suma las masas.** Masa en vacío operativa, carga de pago y combustible tienen que dar la masa al despegue.
5. **Compara con un avión real parecido** y explica las diferencias. Es el ejercicio más útil. En el [tutorial](tutorial.md#compara-con-un-avion-real) se explica cómo.
