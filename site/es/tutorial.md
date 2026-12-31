# Tu primer avión

*In English: [Your first aircraft](../tutorial.md).*

En este tutorial dimensionas un avión de transporte para 175 pasajeros y 4 100 km. Compruebas el resultado, miras el avión, lo cambias y
estudias cómo influye el alcance. Necesitas unos 45 minutos.

Tienes que tener AeroTESS [instalado](instalacion.md). Abre un terminal en la carpeta donde lo instalaste, la que contiene `aerotess-env`, y
**activa el entorno**. Guarda en esa carpeta todos los ficheros del tutorial. Todos los números de esta página salen de una ejecución de AeroTESS @{version}. En tu ordenador pueden cambiar las últimas cifras.

## 1. Escribe la entrada

Guarda este fichero en tu carpeta con el nombre `first_aircraft.xml` ({download}`descárgalo <../_static/downloads/first_aircraft.xml>`):

```{literalinclude} ../_static/downloads/first_aircraft.xml
:language: xml
```

En la entrada solo aparece lo que decides tú. El programa calcula lo demás o usa un valor por defecto.

| componente, nombre | valor | qué es |
|---|---:|---|
| `aircraft` `desRange` | 4100000 | alcance de diseño, en metros |
| `aircraft` `sTOFL` | 2400 | longitud de campo de despegue: la pista que el avión puede usar para despegar, en metros |
| `aircraft` `machCR` | 0.785 | número de Mach de crucero: la velocidad dividida por la del sonido |
| `aircraft` `altCR` | 11000 | altitud de crucero, en metros |
| `payload` `paxSeats` | 175 | número de asientos |
| `wing` `refArea` | 125 | superficie de referencia del ala, en metros cuadrados |
| `wing` `aspectRatio` | 9.5 | alargamiento: la envergadura al cuadrado dividida por la superficie. Un valor alto es un ala esbelta |
| `wing` `phi25` | 25 | flecha del ala, en grados, medida a un cuarto de la cuerda |
| `engine` `nEngine` | 2 | número de motores |
| `engine` `bypassRatio` | 5.5 | relación de derivación: el aire que rodea el núcleo del motor dividido por el que lo atraviesa |

**Las unidades son siempre del SI:** metros, kilogramos, newtons, segundos. Los ángulos van en grados. Escribe los decimales con punto, nunca con coma.

## 2. Ejecuta

```sh
aerotess run first_aircraft.xml --out first
```

A los pocos segundos aparece:

```text
@{console:first}
```

- **`converged`** quiere decir que los números han dejado de cambiar de una pasada a la siguiente. Cada pasada por todas las magnitudes es una *iteración* (*iteration*). `converged` no quiere decir que el diseño sea bueno.
- **`edition corrected`** indica qué conjunto de fórmulas se ha usado. Es la edición por defecto. La otra, `legacy`, tiene las fórmulas de un programa anterior, con sus errores.
  [The corrected edition](../corrected-edition.md) (en inglés) compara las dos.
- Los resultados están en la carpeta nueva `first`. Para repetir el cálculo elige otro nombre: AeroTESS nunca sobrescribe resultados.
- La línea con `CPACS 3.5.1 output` se refiere al fichero CPACS, un formato común para datos de aviones. Lo necesitas para dibujar el avión. La nota `XSD not
  checked` es normal.

## 3. Lee los resultados principales

Abre `first/aerotess.m` con un editor de texto. Cada línea es un resultado, `componente.nombre=valor;`. Hay varios centenares. Busca estos:

| nombre | valor | qué es |
|---|---:|---|
| `aircraft.mTOM` | @{first:aircraft.mTOM|0} kg | masa máxima al despegue |
| `aircraft.oEM` | @{first:aircraft.oEM|0} kg | masa en vacío operativa: el avión listo para volar, sin carga de pago ni combustible |
| `payload.mPayload` | @{first:payload.mPayload|0} kg | carga de pago: pasajeros con su equipaje, y mercancías |
| `fuel.mFM` | @{first:fuel.mFM|0} kg | combustible de la misión, con reservas |
| `engine.thrustTO` | @{first:engine.thrustTO|0} N | empuje de despegue de **un** motor, en un día 15 °C más cálido que el estándar |
| `aircraft.loDCR` | @{first:aircraft.loDCR|1} | eficiencia aerodinámica en crucero, L/D: cuántos newtons de peso sostiene cada newton de empuje |
| `wing.span` | @{first:wing.span|1} m | envergadura |
| `fuselage.lfus` | @{first:fuselage.lfus|1} m | longitud del fuselaje |

El significado y la unidad de cada nombre están en el [buscador de parámetros](../parameters.md) (en inglés).

## 4. Comprueba el resultado

No uses un resultado que no hayas comprobado. Hay dos comprobaciones que llevan un minuto.

**Las masas tienen que cuadrar.** Masa en vacío, carga de pago y combustible dan la masa al despegue:

@{first:aircraft.oEM|0} + @{first:payload.mPayload|0} + @{first:fuel.mFM|0} = @{calc:first.sum|0} kg (la última cifra puede variar, porque las masas están redondeadas)

**La relación empuje/peso tiene que ser razonable.** Es el empuje de todos los motores dividido por el peso del avión, que es su masa por
9,81 m/s². En un avión comercial de dos motores espera un valor cercano a 0,3. Aquí:

@{first:engine.nEngine|0} × @{first:engine.thrustTO|0} N / (@{first:aircraft.mTOM|0} kg × 9,81 m/s²) = @{calc:first.thrust_to_weight|3}

Un script corto hace estas cuentas y dos más. Guarda {download}`check_masses.py <../_static/downloads/check_masses.py>` en tu carpeta:

```{literalinclude} ../_static/downloads/check_masses.py
:language: python
```

```sh
python check_masses.py first
```

```text
@{console:check_masses}
```

La última línea compara el combustible que pide la misión con el que cabe en el ala. **AeroTESS no se detiene si el combustible no cabe**, sino que muestra avisos: entonces
este valor es mayor que 1. Aquí los depósitos van al @{calc:first.tank_use|0} %.

## 5. Mira el avión

Escribe:

```sh
aerotess view first
```

La orden crea la página `aerotess_view.html` en tu carpeta y la abre en el navegador. Puedes girar el avión, ocultar partes e imprimir un plano de tres
vistas. La página está en inglés. La próxima vez que uses la orden, la sustituirá. Para conservar las dos, ponle otro nombre:
`aerotess view second --out second.html`.

:::{aircraft} first
:title: La página que crea la orden para este avión.
:link: Ábrela en su propia página
:::

Los motores aparecen como cuerpos sencillos, porque el programa solo calcula su posición, su longitud y su diámetro. Hay más en
[See your aircraft](../viewer.md) (en inglés).

## 6. Cambia un dato

¿Qué efecto tiene un ala más esbelta? Copia `first_aircraft.xml` como `second_aircraft.xml`. En la copia, cambia el alargamiento de 9.5 a 11. Después:

```sh
aerotess run second_aircraft.xml --out second
python check_masses.py second
```

| | alargamiento 9,5 | alargamiento 11 | cambio |
|---|---:|---:|---:|
| envergadura | @{first:wing.span|1} m | @{second:wing.span|1} m | @{calc:change.wing.span|+1} m |
| masa del ala, `wing.mWing` | @{first:wing.mWing|0} kg | @{second:wing.mWing|0} kg | @{calc:change.wing.mWing|+0} kg |
| eficiencia aerodinámica | @{first:aircraft.loDCR|1} | @{second:aircraft.loDCR|1} | @{calc:change_percent.aircraft.loDCR|+1} % |
| combustible de la misión | @{first:fuel.mFM|0} kg | @{second:fuel.mFM|0} kg | @{calc:change.fuel.mFM|+0} kg |
| masa en vacío operativa | @{first:aircraft.oEM|0} kg | @{second:aircraft.oEM|0} kg | @{calc:change.aircraft.oEM|+0} kg |
| masa al despegue | @{first:aircraft.mTOM|0} kg | @{second:aircraft.mTOM|0} kg | @{calc:change.aircraft.mTOM|+0} kg |

Los cambios se calculan antes de redondear, así que la última cifra puede no coincidir con tu resta.

Un ala esbelta tiene menos resistencia para la misma sustentación, así que el avión gasta menos combustible. Pero pesa más. En la masa al despegue
los dos efectos casi se anulan. Para esto sirve el diseño conceptual: más que saber cuánto pesa el avión, interesa saber hacia dónde va el resultado
y por qué.

**Cambia un solo dato cada vez.** Si cambias dos, no sabrás cuál hizo qué.

## 7. Estudia el alcance

Ahora deja el trabajo a un script: el mismo avión, diseñado para alcances de 2 000 a 8 000 km. Para la figura hace falta un paquete más:

```sh
python -m pip install matplotlib
```

Guarda {download}`range_study.py <../_static/downloads/range_study.py>` en tu carpeta, junto a `check_masses.py`:

```{literalinclude} ../_static/downloads/range_study.py
:language: python
```

```sh
python range_study.py
```

Los 14 cálculos tardan alrededor de medio minuto en un ordenador rápido y dejan unos 85 MB en la carpeta `range_study`. Después puedes borrarla.

```text
@{console:range_study}
```

![Masa al despegue, masa en vacío operativa y combustible frente al alcance de diseño, con un escalón en 5 550 km](../_static/range_study.png){.picture}

En la figura, *take-off mass* es la masa al despegue, *operating empty mass* la masa en vacío operativa y *mission fuel* el combustible. Las masas
crecen con el alcance, y cada vez más deprisa: el avión también tiene que llevar el combustible que gasta en llevar combustible.

**¿Por qué hay un escalón?** Entre 5 500 y 5 600 km la masa al despegue salta @{calc:study.step|0} kg. Justo antes, 100 km costaban unos
@{calc:study.before|0} kg. No ha fallado nada: es una regla del modelo. AeroTESS clasifica los aviones por su alcance de diseño, y el primer límite está en 5 550 km.
A partir de ahí:

- un pasajero con su equipaje cuenta @{calc:passenger_after|0} kg en lugar de @{calc:passenger_before|0} kg (`payload.mSinglePax`);
- cada fila de asientos tiene más espacio, así que la cabina pasa de @{calc:cabin_before|1} a @{calc:cabin_after|1} m (`fuselage.lcabin`), y el fuselaje y el mobiliario pesan más.

Los aviones reales no cambian a saltos. Si comparas dos diseños a distinto lado de un límite, comparas dos reglas. Los límites siguientes están en
8 325 y 13 875 km. La clase aparece en los resultados como `aircraft.rangeType`.

**¿Cabe el combustible?** En el ala de este avión caben @{first:fuel.mFuelMAX|0} kg (`fuel.mFuelMAX`). Con los alcances más largos, el script también mostró los avisos de que el combustible no cabe y, en los últimos, de que el ala queda fuera del rango de la ley de su masa. Abre `range_study.csv` y busca el primer alcance que necesita más:
@{calc:study.first_over_tank|0} km. Desde ese alcance, los diseños han convergido, pero no se pueden construir así. Necesitan un ala mayor.

## 8. Cuando un diseño no converge

Copia `first_aircraft.xml` como `too_small.xml`. En la copia, pon 300 asientos (`paxSeats`) y un alcance de 6 000 km (`desRange` 6000000), y no toques el ala.

```sh
aerotess run too_small.xml --out too_small
```

```text
@{console:too_small}
```

La línea que empieza por `aerotess: warning` dice por qué se ha detenido el programa: el diseño pide motores con un empuje de más de 0,7 veces su peso. Un avión comercial real de dos motores tiene alrededor de 0,3. En la carpeta no hay
`aerotess.m`, sino un fichero `ResultOnError.m`: **no uses sus números**.

Ha pasado lo siguiente. El ala es demasiado pequeña para este avión. Cada metro cuadrado tiene que dar mucha sustentación, así que el avión necesita mucho empuje para despegar de la misma pista. Con motores
más grandes y más combustible pesa más, y un avión más pesado necesita todavía más empuje. El círculo no se cierra.

Qué hacer, por este orden:

1. **Lee los avisos y busca un error en la entrada.** Si un nombre está mal escrito o hay una coma decimal, el programa muestra un aviso y sigue sin tu valor. Lo explica
   [Input](../input.md#a-value-that-the-program-does-not-use) (en inglés).
2. **Dale una oportunidad al diseño.** Prueba un ala mayor, menos alcance o una pista de despegue más larga.
3. **Indica el empuje real del motor**, si lo conoces ([cómo](limitaciones.md#entradas-con-las-que-hay-que-tener-cuidado)).
4. **Pregúntate si los requisitos son compatibles.** Con los datos de 33 aviones comerciales reales, todos los cálculos [convergieron](../comparison.md). Un diseño que no converge suele pedir un avión que nadie podría construir así.

Prueba lo segundo. Copia `too_small.xml` como `larger_wing.xml` y pon la superficie del ala (`refArea`) en 220:

```sh
aerotess run larger_wing.xml --out larger_wing
python check_masses.py larger_wing
```

```text
@{console:larger_wing}
```

Converge, con una masa al despegue de @{larger_wing:aircraft.mTOM|0} kg y una relación empuje/peso de @{calc:larger_wing.thrust_to_weight|3}. El combustible es el
@{calc:larger_wing.tank_use|0} % de lo que cabe en los depósitos: esta ala todavía es pequeña para el combustible, como dicen los avisos. Que un diseño converja no significa que esté terminado. La relación
empuje/peso también es alta para un avión de dos motores: compárala con la de uno real.

Lee también el primer aviso. Cada metro cuadrado de esta ala soporta más peso que en los aviones con los que se hizo la fórmula de la masa del ala, así que aquí esa masa es menos segura.

## 9. Compara con un avión real

Es el ejercicio más útil. Elige un avión comercial con un número de asientos y un alcance parecidos. Busca sus datos en un documento del fabricante; los informes
llamados *Airplane characteristics for airport planning* son públicos y dan masas y dimensiones. Apunta de dónde sale cada número y completa esta
tabla:

| | tu diseño | avión real | fuente |
|---|---:|---:|---|
| asientos | 175 | | |
| masa al despegue | @{first:aircraft.mTOM|0} kg | | |
| masa en vacío operativa | @{first:aircraft.oEM|0} kg | | |
| masa en vacío / masa al despegue | @{calc:first.empty_fraction|2} | | |
| superficie del ala | @{first:wing.refArea|0} m² | | |
| envergadura | @{first:wing.span|1} m | | |
| masa al despegue / superficie del ala | @{first:aircraft.wsTO|0} kg/m² | | |
| relación empuje/peso, a nivel del mar y en un día estándar | @{calc:first.thrust_to_weight_isa|3} | | |

El empuje que se publica de un motor suele ser el que da a nivel del mar en un día estándar. En los resultados es `engine.thrustTOISA`, aquí
@{first:engine.thrustTOISA|0} N, y con él está calculada la última fila. `engine.thrustTO`, el empuje en un día 15 °C más cálido, es casi igual: los motores modernos mantienen el empuje de despegue hasta esa temperatura, más o menos.

Después explica cada diferencia. Pregúntate:

- ¿Es el mismo avión? Compara con los mismos asientos, la misma carga de pago y el mismo alcance.
- ¿Es la misma definición? «Masa en vacío» tiene varias.
- ¿Es un [punto débil](limitaciones.md) del modelo? Sospecha primero del empuje. [Comparison with real aircraft](../comparison.md) (en inglés) muestra las diferencias en 33 aviones comerciales.

## Cómo seguir

- [Limitaciones](limitaciones.md): léelas antes de usar un resultado en un trabajo.
- [Input](../input.md) y [How it works](../how-it-works.md), en inglés: todo lo que puedes escribir en la entrada y qué ocurre en cada iteración.
