# Limitaciones

*In English: [Limitations](../limitations.md).*

**Lee esto antes de usar un resultado.** AeroTESS reproduce [un programa anterior](../about.md#acknowledgements) de diseño conceptual, con sus errores. Gracias a eso se pueden comparar los dos, pero **no** significa que un
resultado se parezca a un avión real.

Usa AeroTESS para aprender el método, comparar alternativas y ver tendencias. No lo uses para decisiones de diseño reales.

## Errores conocidos en las fórmulas

Se encontraron leyendo el código y se han comprobado. Una versión posterior los corregirá. En la versión @{version} siguen todos. El *Caso A* es el primer avión de [Examples](../examples.md).
Las ecuaciones, con sus fuentes y sus errores, están (en inglés) en las páginas sobre [masas y combustible](../model-masses.md), [aerodinámica](../model-aerodynamics.md), [propulsión](../model-propulsion.md), [actuaciones](../model-performance.md), [colas y equilibrio](../model-stability.md) y
[costes](../model-costs.md).

| Qué calcula mal | Dónde lo notarás |
|---|---|
| [**Al factor de Oswald le falta un término**]{#err-oswald}. Este factor dice cuánta resistencia causa la sustentación | **La eficiencia aerodinámica en crucero sale demasiado alta y el combustible demasiado bajo.** Con la fórmula correcta, en el Caso A la eficiencia baja un 7 % y el combustible sube un 10 %. En otros diseños la eficiencia baja entre un 1 % y un 11 % |
| [La velocidad verdadera en subida y descenso sale demasiado baja]{#err-climb-speed} | La subida dura demasiado: 40,6 minutos en el Caso A, y 25,5 con la fórmula correcta. El combustible de subida y descenso sale alto |
| [El precio del combustible por kilogramo está mal convertido]{#err-fuel-price} | 0,41 $/kg en lugar de 0,64. El coste del combustible sale bajo |
| [La masa de los motores cuenta dos veces en el coste de capital]{#err-engine-capital} | El coste de capital sale alto |
| [Las fuerzas aerodinámicas en la carrera de despegue salen diez veces menores]{#err-takeoff-run} | En la longitud de despegue, pero solo cuando la calcula el programa |
| [El punto neutro queda demasiado atrás]{#err-neutral-point}. En ese punto actúa la sustentación de todo el avión cuando cambia su ángulo | 1,06 m en el Caso A. El avión parece más estable de lo que es |
| [La cuerda media aerodinámica se sitúa a la mitad de su posición lateral]{#err-mac-position}. Esta cuerda representa a toda el ala en el equilibrio del avión | El ala queda demasiado atrás, unos 3,4 m en el Caso A, y las colas salen demasiado grandes |
| [La masa del tren de morro no está en la masa en vacío]{#err-nose-gear} | Faltan unos 540 kg en el Caso A |
| [El combustible de despegue cuenta un solo motor, con el consumo de crucero]{#err-takeoff-fuel} | Los dos errores se compensan en parte |
| [La cuerda en los depósitos se calcula con la mitad de la semienvergadura]{#err-tank-chord} | El centro de gravedad del combustible está desplazado |
| [Errores pequeños en la posición de las colas]{#err-tail-position}: se usa el borde trasero en lugar del delantero, la deriva cuenta con la mitad de su altura y el diedro desplaza el estabilizador horizontal hacia atrás | Con las posiciones correctas, la masa al despegue del Caso A cambia menos de un 0,1 % |
| [La resistencia de los flaps se divide por su superficie]{#err-flap-drag} | Los flaps casi no tienen resistencia en despegue y aterrizaje |
| [La resistencia del tren extendido usa la masa del tren, y no la del avión al aterrizar]{#err-gear-drag} | La resistencia en despegue y aterrizaje sale unas diez veces menor |
| [El motor se dimensiona para un día 15 °C más cálido que el estándar, con una pérdida de empuje que los motores modernos no tienen hasta esa temperatura]{#err-hot-day} | El empuje del motor es un 11,6 % mayor que el que pide el despegue. Motores y pilones pesan más |
| [**Con cola en T se pierde la masa de la cola horizontal**]{#err-ttail}: se queda en cero | El avión sale demasiado ligero. En la cola en T de [Examples](../examples.md#t-tail) faltan unos 620 kg. Con ellos, la masa al despegue sube unos 1 200 kg |
| [En la masa del tren de aterrizaje están cambiados los factores de ala baja y ala alta]{#err-gear-wing} | El tren de un avión de ala baja pesa un 8 % de más, unos 230 kg en el Caso A. Con ala alta pesa un 7 % de menos |
| [La masa al aterrizaje se calcula con el alcance en metros, en una fórmula hecha para kilómetros]{#err-landing-mass} | La masa al aterrizaje sale baja, sobre todo con alcances cortos. En el Caso A sale un 2 % baja, y la longitud de aterrizaje, 55 m corta. Si el aterrizaje dimensiona el ala, el ala sale pequeña |
| [La flecha del borde de ataque de la deriva sale demasiado grande]{#err-fin-sweep} | 41,4° en lugar de 36,1° en el Caso A, también en el fichero CPACS y en todas las imágenes. Las superficies de las colas cambian menos de un 4 % en los tres ejemplos |
| [**El consumo de combustible en crucero sale alrededor de un 20 % alto**]{#err-engine-flow}. El caudal de aire del motor se calcula con una fórmula de despegue, pero con el empuje de crucero | El combustible de la misión sale alto. Con el caudal correcto, el Caso A necesita un 18 % menos de combustible y pesa un 5 % menos. Otras carencias ocultan parte de este error: el consumo en subida es probablemente bajo y no hay combustible de contingencia. Si conoces el motor, indica `engine.sfcCR` |
| [Los flaps dan poca sustentación en el despegue]{#err-takeoff-lift}: 0,6 en todos los aviones, cuando los datos publicados dan cerca de 0,77 | El despegue pide demasiado empuje y los motores salen grandes. Con 0,77, la masa al despegue del Caso A baja un 1,5 %. Puedes dar tu propio valor, `flap.dCLmaxTO` |
| [Los márgenes sobre la velocidad de pérdida son antiguos, 1,3 en la aproximación y 1,2 en el despegue]{#err-stall-margins}. La sustentación máxima del programa es un valor a 1 g, y le corresponden 1,23 y 1,13 | Con los márgenes correctos, la longitud de aterrizaje del Caso A es un 10 % menor. Si el aterrizaje dimensiona el ala, el ala sale grande |
| [En un día cálido, la fórmula de la longitud de despegue usa la presión del aire en lugar de la densidad]{#err-takeoff-density} | A 30 °C el despegue pide un 5 % menos de empuje que la fuente de la fórmula. La pérdida de empuje en día cálido, más arriba, actúa en sentido contrario y es mayor |
| [La longitud de despegue calculada no está equilibrada]{#err-v1-search}. El programa no encuentra la velocidad a la que frenar y seguir tras un fallo de motor necesitan la misma longitud | `aircraft.sTOFLISA`, y `aircraft.sTOFL` si no la das, salen demasiado largas: 3 047 m en el Caso A, donde una búsqueda equilibrada da 2 039 m. No uses estos dos valores. No dimensionan nada |
| [El coste del combustible cuenta también las reservas]{#err-cost-reserves}, aunque un vuelo normal no las quema | En el Caso A el coste del combustible sale por esto un 19 % alto. Casi compensa los errores del precio del combustible y del coste de capital: el coste total es más o menos correcto, pero su reparto no. En el coste de mantenimiento una constante es 57,7 en lugar de 57,5: 0,2 € por vuelo |
| [En el fichero CPACS de un ala con montante, la sección del montante tiene un ángulo equivocado]{#err-strut-twist} | 1,2° en lugar de unos 2,7° en el ejemplo con montante. Ningún otro resultado lo usa |
| [El coeficiente de sustentación de la carrera de despegue usa el factor de Oswald del ala sola]{#err-roll-lift} | `aircraft.cLROLL` sale un 4 % alto en el Caso A. Los demás resultados de los ejemplos no cambian |

**Estos errores se compensan entre sí.** Con las correcciones medidas juntas hasta ahora, el Caso A cambia así: masa al despegue +1,6 %, combustible +4 %, eficiencia aerodinámica −6 %, superficie de la cola horizontal −12 %,
superficie de la vertical −16 %, coste directo de operación +12 %. Que la masa total sea razonable no demuestra que lo sea cada parte. Estas cifras todavía pueden cambiar: dos correcciones no están terminadas, y los doce últimos errores de la tabla no están incluidos.

## Comparación con aviones reales

La versión @{version}, con los errores conocidos de la tabla anterior, se ha ejecutado para 23 aviones de Airbus y Boeing en un día estándar, cada uno en el punto de diseño de su diagrama de carga de pago y alcance. La longitud de despegue, la carga de
pago, el alcance y las masas proceden de los documentos de los fabricantes; en los tres A340 el punto de diseño procede de un libro. Los demás datos de entrada se han comparado con documentos publicados, pero no todos se han
cambiado: el espesor del ala y la altitud de crucero de la mayoría de los aviones son los de ficheros de proyecto más antiguos. Con los valores de los documentos converge el mismo número de diseños y las medias cambian menos de un punto porcentual. **Es una indicación, no una validación:** para algunos datos no se encontró ningún documento.

| | empuje calculado por el programa | empuje real como dato |
|---|---|---|
| **Diseños que convergen** | **9 de 23** | **16 de 23** |
| Masa en vacío operativa, error de los que convergen | +7 % de media, de −3 % a +14 % | +3 % de media, de −6 % a +14 % |
| Masa al despegue, error de los que convergen | +4 % de media, de −3 % a +9 % | +1 % de media, de −5 % a +4 % |
| Empuje calculado dividido por el real | de 0,93 a 1,54 | – |

- **Es frecuente que un cálculo no converja, y tus datos no tienen por qué estar mal.** Con el empuje calculado no convergió ninguno de los once aviones de fuselaje ancho, y tampoco tres más pequeños (737-200, 737-400 y 757-200). Una versión
  posterior empezará el cálculo de forma más segura: en una prueba convergieron así todos menos el 737-200, tanto con el empuje calculado como con el real.
- **El empuje calculado es el resultado más débil.** Con ese inicio más seguro queda entre 0,9 y 2,3 veces el real, y la masa en vacío sale entre un 5 % menor y un 43 % mayor. Los valores mayores son los del 747-400; sin él son 1,5 veces y un 17 %.
- **Si conoces el empuje del motor, indícalo.** `engine.thrustTOISA` es el empuje de un motor en newtons, a nivel del mar y en un día estándar. Indica también `engine.thrustTO`: 0,896 veces ese valor con la temperatura por defecto, o el mismo valor si
  pones `atmosphere.deltaT` a 0. La longitud de despegue ya no dimensiona entonces el motor: compruébala aparte.
- **Indica la temperatura.** Sin `atmosphere.deltaT` el programa toma un día 15 K por encima del estándar. Convergen entonces los mismos nueve aviones, su empuje calculado es de 1,1 a 1,8 veces el real y su masa en vacío sale de media un 11 % mayor.
- **Con la carga de pago máxima la concordancia es peor.** Con esa carga y el alcance que le corresponde convergen menos diseños, y la masa en vacío sale de media alrededor de un 10 % mayor.

## Entradas con las que hay que tener cuidado

- [**Los nombres mal escritos**]{#care-names} y las comas decimales no detienen el cálculo. El programa muestra [un aviso](../input.md#a-value-that-the-program-does-not-use) (en inglés) y sigue sin tu valor.
- [**`factor`, el factor tecnológico**]{#care-factor}, se aplica dos veces a los valores calculados. Un factor de 0.8 actúa como 0.64. Para una reducción del 20 % escribe la raíz cuadrada, 0.894. Un valor fijado por ti se multiplica una sola vez.
- [**Relación de derivación**]{#care-bypass}, `engine.bypassRatio`: indícala siempre. Si falta, el programa usa 4,0 sin avisar. La fórmula del diámetro del motor se hizo para valores
  de 0 a 6, más o menos. Los motores más nuevos los superan. El programa usa entonces la misma fórmula, también sin avisar: comprueba `engine.dEngine` o indica tú el diámetro.
- [**Mach y altitud de crucero**]{#care-mach-altitude}: indica siempre `aircraft.machCR` y `aircraft.altCR`. Sin número de Mach, el programa calcula con Mach 0 sin avisar. Si pones la altitud como `atmosphere.hCR`, la sustituye por 11 155 m y te avisa.
- [**Masa al despegue fija**]{#care-fixed-mass}: indica también el alcance de diseño o el combustible de la misión. Sin ellos el alcance no tiene sentido, aunque el programa diga `converged`.
- [**Campo de despegue corto**]{#care-field-length}: el empuje calculado puede salir muy alto, y con él la masa de los motores y la masa en vacío. Compara la relación empuje/peso con la de un avión parecido.
- [**Datos de más**]{#care-too-many-inputs}: si fijas a la vez superficie, envergadura y alargamiento, o masa, alcance y combustible, el programa no comprueba que sean compatibles. Con una masa al despegue demasiado pequeña, el combustible de la misión sale negativo y el programa dice igualmente `converged`: comprueba `fuel.mFM`.
- [**Alas muy pequeñas o de poco alargamiento**]{#care-slats}: la superficie de los slats, las piezas móviles del borde de ataque, puede salir negativa.
- [**Torsión del ala**]{#care-twist}, `wing.twist`: el ángulo de la punta del ala respecto al fuselaje, −2° si no das nada. En la raíz el fichero CPACS tiene 4°, como giro de toda el ala. Con montante cambia el significado: la punta tiene 4° más `wing.twist`.
- [**Superficie de una cola**]{#care-tail-area}: si das `htp.refArea` o `vtp.refArea`, da también el alargamiento de esa cola. Solo con la superficie, el cálculo no converge nunca. El programa muestra un aviso antes de empezar.
- [**Cola en T**]{#care-ttail}: indica la masa de la cola horizontal, `htp.mHtp`, como valor fijo, porque el programa [la pierde](#err-ttail).
- [**Motores en la parte trasera del fuselaje**]{#care-rear-pylon}: la fórmula de la masa de los pilones puede contar dos veces el número de motores. Los datos en que se basa no están publicados, así que no está decidido. Comprueba `pylon.mPylon`.
- [**Volumen de combustible**]{#care-tank-volume}: el programa calcula cuánto combustible cabe en el ala, `fuel.mFuelMAX`, pero no se detiene si la misión necesita más. Muestra un aviso con las dos masas.
- [**Formas del ala 2 y 4**]{#care-wing-shape}, `wing.LoD`: el fichero CPACS de estas alas no es correcto y `aerotess view` no lo puede mostrar. Usa los valores de `aerotess.m`.

## Qué comprobar siempre

1. **`converged` significa que los números han dejado de cambiar,** no que el diseño sea bueno.
2. [**La relación empuje/peso se redondea a tres decimales.**]{#check-rounding} Un cambio pequeño en la entrada puede producir un salto.
3. **Suma las masas.** Masa en vacío operativa, carga de pago y combustible tienen que dar la masa al despegue.
4. **Compara con un avión real parecido** y explica las diferencias. Es el ejercicio más útil. En el [tutorial](tutorial.md#compara-con-un-avion-real) se explica cómo.
