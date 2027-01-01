# Instalación

*In English: [Install](../install.md).*

AeroTESS es un paquete de Python. Necesitas:

- **Python 3.12, 3.13 o 3.14**, de 64 bits. Recomendamos el 3.13.
- Windows, macOS (Apple silicon o Intel) o Linux.
- Conexión a internet durante la instalación. `pip`, el instalador que viene con Python, descarga también los dos paquetes que usa AeroTESS:
  [numpy](https://numpy.org) y [lxml](https://lxml.de).

El programa y sus mensajes están en inglés.

## 1. Instala Python

**Windows.** Descarga el instalador de 64 bits de [python.org](https://www.python.org/downloads/windows/). En la primera pantalla marca **Add
python.exe to PATH**. Después pulsa *Install Now*.

**macOS.** Descarga el instalador de [python.org](https://www.python.org/downloads/macos/). El mismo fichero sirve para Apple silicon y para Intel.

**Linux.** Usa el Python de tu distribución si es el 3.12 o posterior. En Debian y Ubuntu instala además el paquete `python3-venv`.

Abre un terminal **nuevo** y comprueba la versión. En Windows, el terminal es *PowerShell* o *Símbolo del sistema*; en macOS, *Terminal*.

```sh
python --version       # Windows
python3 --version      # macOS y Linux
```

## 2. Instala AeroTESS

Crea una carpeta para tu trabajo y abre el terminal en ella. Las órdenes siguientes crean un *entorno virtual*: una carpeta propia, aquí
`aerotess-env`, donde quedan AeroTESS y sus paquetes. El resto del ordenador no cambia.

**Windows**

```bat
py -3.13 -m venv aerotess-env
aerotess-env\Scripts\activate
python -m pip install aerotess
```

**macOS y Linux**

```sh
python3 -m venv aerotess-env
source aerotess-env/bin/activate
python -m pip install aerotess
```

Con el entorno activo, el terminal muestra `(aerotess-env)` al principio de la línea. **Actívalo de nuevo en cada terminal que abras** (la
segunda orden) antes de usar AeroTESS. Esa orden solo funciona en la carpeta que contiene `aerotess-env`: abre ahí el terminal.

## 3. Comprueba la instalación

```sh
aerotess --version
aerotess selftest
```

`aerotess selftest` calcula 13 diseños y compara los resultados con unas referencias guardadas. Tarda entre medio minuto y tres minutos. Para una
comprobación rápida con dos de los diseños, llamados `A` y `DC01`, usa `aerotess selftest --cases A,DC01`. La última línea debe terminar en `-> PASS`.

- `decided by tier 2` es normal. Las referencias guardadas se hicieron en un Mac con Apple silicon y numpy 2.5.4. Solo ahí coinciden los resultados hasta la última cifra.
  Con otro ordenador u otra versión de numpy, que es lo habitual, los números deben coincidir con una diferencia relativa menor que 0,000 000 000 1.
- `not converging: …` después de `PASS` también es normal. Dos de los 13 diseños están pensados para no converger.

Ya puedes empezar el [tutorial](tutorial.md).

## Si algo falla

| Qué ves | Qué hacer |
|---|---|
| `aerotess` «no se reconoce» o «command not found» | Abre el terminal en la carpeta que contiene `aerotess-env` y activa ahí el entorno (paso 2). O escribe `python -m aerotess` en lugar de `aerotess`: dentro del entorno funciona siempre. |
| `no such file or directory: aerotess-env/bin/activate`, o una ruta que Windows no encuentra | El terminal está en otra carpeta. Ve a la que contiene `aerotess-env`. |
| PowerShell no deja ejecutar `activate` | Usa el *Símbolo del sistema*. O no actives el entorno y escribe `aerotess-env\Scripts\aerotess.exe` en lugar de `aerotess`. |
| Windows no encuentra `py` | Escribe `python` en lugar de `py -3.13`. |
| «requires a different Python» o «needs Python 3.12 or newer» | Instala Python 3.13, borra la carpeta `aerotess-env` y repite el paso 2. En macOS y Linux escribe `python3.13` en lugar de `python3`. |
| `numpy cannot be imported` o `lxml cannot be imported` | Ejecuta la orden de reparación que aparece en el mensaje, con el entorno activo. |
| Lo mismo en un Mac, con «incompatible architecture» | El entorno se creó con un Python para el otro tipo de procesador. Borra `aerotess-env` y repite el paso 2 con el Python de python.org. |
| `pip` no conecta | La red de una universidad o de una empresa puede necesitar un proxy: `python -m pip install --proxy http://proxy:puerto aerotess`. Pide la dirección a tu servicio de informática. |
| `refusing to overwrite …` | AeroTESS solo escribe en una carpeta nueva o vacía. Elige otro nombre después de `--out`. |
| Una ruta demasiado larga (Windows) | Trabaja en una carpeta con una ruta corta. |

## Desinstalar o actualizar

Para desinstalar AeroTESS, borra la carpeta `aerotess-env`. Para actualizarlo, activa el entorno y escribe:

```sh
python -m pip install --upgrade aerotess
aerotess --version
aerotess selftest --cases A,DC01
```

**De la versión 0.3 a la 0.4. Todos los números son los mismos.** Hay dos cosas nuevas: [`aerotess export`](../export.md), que escribe el avión para otros programas, y [la interfaz de Python](../python.md) (las dos páginas, en inglés). En el fichero CPACS el ala está ahora en su sitio. Para dibujar o exportar un diseño antiguo, calcúlalo otra vez.

**De la versión 0.2 a la 0.3. La misma orden da otros números.** Los errores que se encontraron en las fórmulas están corregidos: mira [The corrected edition](../corrected-edition.md) (en inglés). Con `--edition legacy`
vuelves a obtener los números de la versión 0.2. Una entrada sin la relación de derivación del motor, `engine.bypassRatio`, ya no se calcula: añádela.

**De la versión 0.1 a la 0.2.** Algunos ficheros tienen un nombre nuevo, por ejemplo `aerotess.m` para los resultados: el
[registro de cambios](https://github.com/AeroAI-UC3M/aerotess/blob/main/CHANGELOG.md) (en inglés) tiene una tabla. Si un script tuyo lee un fichero de resultados, cambia allí el nombre. Los ficheros de entrada de la versión 0.1, con el bloque `vampZero`, siguen funcionando; el programa muestra una línea con el nombre nuevo.

El paquete está en PyPI, el índice público de paquetes de Python: [pypi.org/project/aerotess](https://pypi.org/project/aerotess).
