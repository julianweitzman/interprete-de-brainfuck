# Intérprete de Brainfuck

Un intérprete de **Brainfuck** escrito en Rust como proyecto de aprendizaje. Lee un archivo, procesa sus instrucciones y ejecuta el programa desde la terminal.

## Objetivo

Aprender sobre la creación de lenguajes de programación mediante un preprocesador, un lexer, un parser y un intérprete. El proyecto ejecuta Brainfuck directamente; no compila los programas a binarios.

## Uso

Necesitas Rust y Cargo con soporte para la edición 2024. Desde la raíz del proyecto, ejecuta:

```bash
cargo run -- examples/hello.bf
```

Puedes pasar la ruta de cualquier archivo Brainfuck como único argumento:

```bash
cargo run -- ruta/al/programa.bf
```

## Ejemplos

- [hello.bf](examples/hello.bf): imprime `Hello World!` y un salto de línea. Usa bucles para inicializar las celdas y generar los caracteres.
- [echo.bf](examples/echo.bf): repite los bytes de entrada hasta llegar al fin de la entrada (EOF) o recibir un byte cero.
- [countdown.bf](examples/countdown.bf): imprime `9876543210` y un salto de línea usando un contador y una celda para el carácter ASCII.
- [add.bf](examples/add.bf): suma 2 y 3 mediante un bucle e imprime `5` y un salto de línea.
- [uppercase.bf](examples/uppercase.bf): lee una letra ASCII minúscula (`a` a `z`) e imprime su mayúscula y un salto de línea. Procesa solo el primer byte y no valida la entrada.
- [calculadora.bf](examples/calculadora.bf): lee dos enteros `i32` y un operador (`+`, `-`, `*` o `/`) e imprime el resultado. Incluye comentarios sobre la memoria y cada fase del cálculo.

Para probar el eco con una entrada finita:

```bash
printf 'Hola, Brainfuck!\n' | cargo run -- examples/echo.bf
```

La salida será `Hola, Brainfuck!` seguida de un salto de línea.

Para ejecutar los otros ejemplos:

```bash
cargo run -- examples/countdown.bf
cargo run -- examples/add.bf
printf 'a' | cargo run -- examples/uppercase.bf
```

Las salidas son, respectivamente, `9876543210`, `5` y `A`, cada una seguida de un salto de línea.

### Calculadora

Consulta [cómo funciona la calculadora](docs/calculadora.md) para ver la distribución de memoria, ejemplos de lectura y los algoritmos de cada operación.

Introduce una expresión con el formato `número operador número`, seguida de Enter o EOF:

```bash
printf '123 + 456\n' | cargo run -- examples/calculadora.bf
printf -- '-12 * 34\n' | cargo run -- examples/calculadora.bf
printf '17 / 5\n' | cargo run -- examples/calculadora.bf
```

Estos ejemplos imprimen `579`, `-408` y `3`. También puedes ejecutar el archivo sin `printf` y escribir la expresión en la terminal. Se admiten signos opcionales, varios dígitos y espacios entre números y operador. Los elementos también pueden introducirse en líneas separadas. Cada ejecución procesa una expresión.

Las entradas y el resultado deben estar entre `-2147483648` y `2147483647`. La división es entera y trunca hacia cero: `-17 / 5` produce `-3`. El programa imprime `Error` si la sintaxis es inválida, el divisor es cero o una entrada o resultado queda fuera del rango `i32`.

La calculadora representa las magnitudes con dígitos decimales en varias celdas y guarda el signo por separado. Así evita depender del desbordamiento de una sola celda de un byte. Los comentarios del archivo describen su distribución de memoria, la lectura, las operaciones y la salida.

Para mantener este ejemplo extenso, su código fuente se construye con [scripts/generar_calculadora.py](scripts/generar_calculadora.py). El `.bf` se ejecuta directamente con el intérprete; Python 3 solo se necesita para regenerarlo después de modificar el generador:

```bash
python3 scripts/generar_calculadora.py
```

## Comportamiento

Se admiten las ocho instrucciones de Brainfuck: `>`, `<`, `+`, `-`, `.`, `,`, `[` y `]`. Los espacios y saltos de línea se ignoran; los comentarios empiezan con `#` y terminan al final de la línea. Cualquier otro carácter produce un error.

La memoria contiene 30 000 celdas de un byte, inicialmente en cero. Los valores se desbordan de 255 a 0 y de 0 a 255. Mover el puntero fuera de la memoria produce un error. La entrada y la salida trabajan con bytes; al alcanzar EOF, la instrucción `,` guarda cero.
