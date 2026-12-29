# Limitaciones

*In English: [Limitations](../limitations.md).*

**Lee esto antes de usar un resultado.** AeroTESS reproduce un programa anterior de diseño conceptual, VAMPzero 0.8.1b0, con sus errores. Gracias a eso se pueden comparar los dos, pero **no** significa que un
resultado se parezca a un avión real.

Usa AeroTESS para aprender el método, comparar alternativas y ver tendencias. No lo uses para decisiones de diseño reales.

## Errores conocidos en las fórmulas

Se encontraron leyendo el código y se han comprobado. Una versión posterior los corregirá. En la versión @{version} siguen todos. El *Caso A* es el primer avión de [Examples](../examples.md).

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
| [La resistencia de los flaps se divide por su superficie]{#err-flap-drag} | Los flaps casi no tienen resistencia en despegue y aterrizaje |
| [La resistencia del tren extendido usa la masa del tren, y no la del avión al aterrizar]{#err-gear-drag} | La resistencia en despegue y aterrizaje sale unas diez veces menor |
| [El motor se dimensiona para un día 15 °C más cálido que el estándar, con una pérdida de empuje que los motores modernos no tienen hasta esa temperatura]{#err-hot-day} | El empuje del motor es un 11,6 % mayor que el que pide el despegue. Motores y pilones pesan más |
| [**Con cola en T se pierde la masa de la cola horizontal**]{#err-ttail}: se queda en cero | El avión sale demasiado ligero. En la cola en T de [Examples](../examples.md#t-tail) faltan unos 620 kg. Con ellos, la masa al despegue sube unos 1 200 kg |
| [En la masa del tren de aterrizaje están cambiados los factores de ala baja y ala alta]{#err-gear-wing} | El tren de un avión de ala baja pesa un 8 % de más, unos 230 kg en el Caso A. Con ala alta pesa un 7 % de menos |
| [La masa al aterrizaje se calcula con el alcance en metros, en una fórmula hecha para kilómetros]{#err-landing-mass} | La masa al aterrizaje sale baja, sobre todo con alcances cortos. En el Caso A sale un 2 % baja, y la longitud de aterrizaje, 55 m corta. Si el aterrizaje dimensiona el ala, el ala sale pequeña |
| [La flecha del borde de ataque de la deriva sale demasiado grande]{#err-fin-sweep} | 41,4° en lugar de 36,1° en el Caso A, también en el fichero CPACS y en todas las imágenes. Las superficies de las colas cambian menos de un 4 % en los tres ejemplos |

**Estos errores se compensan entre sí.** Con las correcciones medidas juntas hasta ahora, el Caso A cambia así: masa al despegue +1,6 %, combustible +4 %, eficiencia aerodinámica −6 %, superficie de la cola horizontal −12 %,
superficie de la vertical −16 %, coste directo de operación +12 %. Que la masa total sea razonable no demuestra que lo sea cada parte. Estas cifras todavía pueden cambiar: dos correcciones no están terminadas, y los cuatro últimos errores de la tabla no están incluidos.

## Comparación con aviones reales

Se han calculado 25 aviones de Airbus y Boeing con datos públicos, con los asientos típicos y la carga de pago máxima de cada uno. **Es una indicación, no una validación**: algunas masas de referencia tienen una sola
fuente, y los datos de alas, colas y motores proceden de ficheros de entrada antiguos.

| | empuje calculado por el programa | empuje real como dato |
|---|---|---|
| **Diseños que convergen** | **9 de 25** | **16 de 25** |
| Masa en vacío operativa, error de los que convergen | +5 % de media, de +1 % a +10 % | +4 % de media, de −8 % a +14 % |
| Masa al despegue, error de los que convergen | 0 % de media, de −17 % a +8 % | 0 % de media, de −15 % a +11 % |

- **Es frecuente que un cálculo no converja, y tus datos no tienen por qué estar mal.** Ocurre con aviones grandes y también con aviones reales de unos 150 asientos. Una versión posterior empezará el cálculo de forma más segura: en una
  prueba convergieron así 24 de los 25 con el empuje calculado, y los 25 con el real.
- **El empuje calculado es el resultado más débil.** Con ese inicio más seguro queda entre 0,6 y 1,9 veces el real, y la masa en vacío sale entre un 12 % menor y un 23 % mayor.
- **Si conoces el empuje del motor, indícalo.** `engine.thrustTOISA` es el empuje de un motor en newtons, a nivel del mar y en un día estándar. Indica también `engine.thrustTO`, con 0.896 veces ese valor. La longitud de despegue ya no dimensiona
  entonces el motor: compruébala aparte.
- El resultado depende de la carga de pago. En una comparación anterior, con el número máximo de asientos, sin mercancías y con el empuje calculado, convergieron 15 de 25.

## Entradas con las que hay que tener cuidado

- [**Los nombres mal escritos**]{#care-names} se ignoran sin ningún mensaje, y también las comas decimales. [Comprueba tu entrada](../input.md#a-mistake-in-a-name-is-not-reported) después de cada cambio (en inglés).
- [**`factor`, el factor tecnológico**]{#care-factor}, se aplica dos veces a los valores calculados. Un factor de 0.8 actúa como 0.64. Para una reducción del 20 % escribe la raíz cuadrada, 0.894. Un valor fijado por ti se multiplica una sola vez.
- [**Relación de derivación**]{#care-bypass}, `engine.bypassRatio`: indícala siempre. Si falta, el programa usa 4,0 sin avisar. La fórmula del diámetro del motor se hizo para valores
  de 0 a 6, más o menos. Los motores más nuevos los superan. El programa usa entonces la misma fórmula, también sin avisar: comprueba `engine.dEngine` o indica tú el diámetro.
- [**Mach y altitud de crucero**]{#care-mach-altitude}: indica siempre `aircraft.machCR` y `aircraft.altCR`. Sin número de Mach, el programa calcula con Mach 0 sin avisar. Si pones la altitud como `atmosphere.hCR`, no le hace caso y usa 11 155 m.
- [**Masa al despegue fija**]{#care-fixed-mass}: indica también el alcance de diseño o el combustible de la misión. Sin ellos el alcance no tiene sentido, aunque el programa diga `converged`.
- [**Campo de despegue corto**]{#care-field-length}: el empuje calculado puede salir muy alto, y con él la masa de los motores y la masa en vacío. Compara la relación empuje/peso con la de un avión parecido.
- [**Datos de más**]{#care-too-many-inputs}: si fijas a la vez superficie, envergadura y alargamiento, o masa, alcance y combustible, el programa no comprueba que sean compatibles.
- [**Alas muy pequeñas o de poco alargamiento**]{#care-slats}: la superficie de los slats, las piezas móviles del borde de ataque, puede salir negativa.
- [**Cola en T**]{#care-ttail}: indica la masa de la cola horizontal, `htp.mHtp`, como valor fijo, porque el programa [la pierde](#err-ttail).
- [**Motores en la parte trasera del fuselaje**]{#care-rear-pylon}: la fórmula de la masa de los pilones puede contar dos veces el número de motores. Los datos en que se basa no están publicados, así que no está decidido. Comprueba `pylon.mPylon`.
- [**Volumen de combustible**]{#care-tank-volume}: el programa calcula cuánto combustible cabe en el ala, `fuel.mFuelMAX`, pero no se detiene si la misión necesita más. Compáralo con `fuel.mFM`.

## Qué comprobar siempre

1. **`converged` significa que los números han dejado de cambiar,** no que el diseño sea bueno.
2. [**La relación empuje/peso se redondea a tres decimales.**]{#check-rounding} Un cambio pequeño en la entrada puede producir un salto.
3. **Suma las masas.** Masa en vacío operativa, carga de pago y combustible tienen que dar la masa al despegue.
4. **Compara con un avión real parecido** y explica las diferencias. Es el ejercicio más útil. En el [tutorial](tutorial.md#compara-con-un-avion-real) se explica cómo.
