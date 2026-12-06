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

## Comportamiento

Se admiten las ocho instrucciones de Brainfuck: `>`, `<`, `+`, `-`, `.`, `,`, `[` y `]`. Los espacios y saltos de línea se ignoran; los comentarios empiezan con `#` y terminan al final de la línea. Cualquier otro carácter produce un error.

La memoria contiene 30 000 celdas de un byte, inicialmente en cero. Los valores se desbordan de 255 a 0 y de 0 a 255. Mover el puntero fuera de la memoria produce un error. La entrada y la salida trabajan con bytes; al alcanzar EOF, la instrucción `,` guarda cero.
