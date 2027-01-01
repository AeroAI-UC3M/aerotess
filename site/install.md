# Install

*En español: [Instalación](es/instalacion.md).*

AeroTESS is a Python package. You need:

- **Python 3.12, 3.13 or 3.14**, 64-bit. We recommend 3.13.
- Windows, macOS (Apple silicon or Intel) or Linux.
- An internet connection for the installation. `pip`, the installer that comes with Python, also fetches the two packages that AeroTESS needs:
  [numpy](https://numpy.org) and [lxml](https://lxml.de).

## 1. Install Python

**Windows.** Download the 64-bit installer from [python.org](https://www.python.org/downloads/windows/). On its first screen, tick **Add python.exe to
PATH**. Then choose *Install Now*.

**macOS.** Download the installer from [python.org](https://www.python.org/downloads/macos/). The same file works on Apple silicon and on Intel.

**Linux.** Use the Python of your distribution if it is 3.12 or later. On Debian and Ubuntu, also install the package `python3-venv`.

Open a **new** terminal and check the version. On Windows, the terminal is *PowerShell* or *Command Prompt*; on macOS, *Terminal*.

```sh
python --version       # Windows
python3 --version      # macOS and Linux
```

## 2. Install AeroTESS

Make a folder for your work and open the terminal in it. The commands below create a *virtual environment*: a folder of its own, here
`aerotess-env`, that holds AeroTESS and its packages. Nothing else on your computer changes.

**Windows**

```bat
py -3.13 -m venv aerotess-env
aerotess-env\Scripts\activate
python -m pip install aerotess
```

**macOS and Linux**

```sh
python3 -m venv aerotess-env
source aerotess-env/bin/activate
python -m pip install aerotess
```

When the environment is active, the terminal shows `(aerotess-env)` at the start of the line. **Activate it again in every new terminal** (the
second command) before you use AeroTESS. That command works only in the folder that contains `aerotess-env`, so open the terminal there.

## 3. Check the installation

```sh
aerotess --version
aerotess selftest
```

`aerotess selftest` runs 13 designs and compares the results with stored references. It takes from half a minute to three minutes. For a quick check with two of
the designs, called `A` and `DC01`, use `aerotess selftest --cases A,DC01`. The last line must end with `-> PASS`.

- `decided by tier 2` is normal. The stored references were made on a Mac with Apple silicon and numpy 2.5.4. Only there are the results equal to the last digit.
  With another computer or another version of numpy, which is the usual case, the numbers must agree within a relative difference of 0.000 000 000 1.
- `not converging: …` after `PASS` is normal too. Two of the 13 designs are meant to fail to converge.

You are ready for the [tutorial](tutorial.md).

## If something goes wrong

| What you see | What to do |
|---|---|
| `aerotess` is "not recognized" or "command not found" | Open the terminal in the folder that contains `aerotess-env` and activate the environment there (step 2). Or type `python -m aerotess` instead of `aerotess`: it always works in the environment. |
| `no such file or directory: aerotess-env/bin/activate`, or a path that Windows cannot find | The terminal is in another folder. Go to the one that contains `aerotess-env`. |
| PowerShell refuses to run `activate` | Use the *Command Prompt*. Or do not activate, and type `aerotess-env\Scripts\aerotess.exe` instead of `aerotess`. |
| Windows does not find `py` | Type `python` instead of `py -3.13`. |
| "requires a different Python" or "needs Python 3.12 or newer" | Install Python 3.13, delete the folder `aerotess-env` and repeat step 2. On macOS and Linux, use `python3.13` instead of `python3`. |
| `numpy cannot be imported` or `lxml cannot be imported` | Run the repair command that the message shows, in the active environment. |
| The same on a Mac, with "incompatible architecture" | The environment was made by a Python for the other type of processor. Delete `aerotess-env` and repeat step 2 with the Python of python.org. |
| `pip` cannot connect | A university or company network may need a proxy: `python -m pip install --proxy http://proxy:port aerotess`. Ask your IT service for the address. |
| `refusing to overwrite …` | AeroTESS writes only into a new or an empty folder. Choose another name after `--out`. |
| A path is too long (Windows) | Work in a folder with a short path. |

## Remove or update

To remove AeroTESS, delete the folder `aerotess-env`. To update it, activate the environment and type:

```sh
python -m pip install --upgrade aerotess
aerotess --version
aerotess selftest --cases A,DC01
```

**From version 0.3 to 0.4. Every number stays the same.** Two things are new: [`aerotess export`](export.md) and [the Python interface](python.md). In the CPACS file the wing now stands at its right place. To draw or export an old design, run it again.

**From version 0.2 to 0.3. The same command gives other numbers.** The errors that were found in the formulas are repaired: see [The corrected edition](corrected-edition.md). With `--edition legacy`
you get the numbers of version 0.2 again. An input without the bypass ratio of the engine, `engine.bypassRatio`, no longer runs: add it.

**From version 0.1 to 0.2.** Some files have new names, for example `aerotess.m` for the results: the
[change log](https://github.com/AeroAI-UC3M/aerotess/blob/main/CHANGELOG.md) has a table. If a script of yours reads a result file, change the name there. Input files of version 0.1, with the block `vampZero`, still work; the program prints one line with the new name.

The package is on PyPI, the public index of Python packages: [pypi.org/project/aerotess](https://pypi.org/project/aerotess).
