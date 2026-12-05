# Arquitectura del intérprete

## Objetivo

El proyecto busca implementar un intérprete de Brainfuck en Rust para aprender las etapas de procesamiento de un lenguaje.

El intérprete ejecuta las ocho instrucciones descritas en [Brainfuck](brainfuck.md), con una extensión propia: comentarios que empiezan con `#` y terminan al finalizar la línea.

## Flujo de procesamiento

```mermaid
flowchart LR
    A[Archivo fuente] --> B[Preprocesador]
    B --> C[Lexer]
    C --> D[Parser]
    D --> E[Intérprete]
    I[Entrada de bytes] --> E
    E --> O[Salida de bytes]
```

El programa completo se prepara y valida antes de ejecutarse. Así, un corchete sin pareja se detecta antes de leer datos o producir salida.

## Organización

```text
src/
├── main.rs
├── lib.rs
├── preprocessor.rs
├── lexer.rs
├── parser.rs
├── interpreter.rs
└── error.rs
tests/
├── interpreter.rs
└── fixtures/
examples/
docs/
├── brainfuck.md
└── arquitectura.md
```

Las pruebas unitarias se ubican junto al código; `tests/` contiene pruebas del recorrido completo y `fixtures/`, sus archivos de entrada. `examples/` reúne programas `.bf` para probar manualmente.

## Componentes y contratos

### Punto de entrada: `main.rs`

Lee la ruta recibida por argumentos, carga el archivo fuente como texto UTF-8 y llama al preprocesador, al lexer, al parser y al intérprete en ese orden. Conecta la ejecución con la entrada y salida estándar, informa errores por la salida de errores y termina con un código distinto de cero cuando falla.

`lib.rs` expone los módulos para que el ejecutable y las pruebas compartan la misma implementación.

### Preprocesador: `preprocessor.rs`

Recibe el texto original y entrega texto sin comentarios ni saltos de línea, acompañado de un mapa de posiciones hacia el archivo original.

Reglas de la extensión:

- `#` inicia un comentario en cualquier posición de una línea. Se descarta desde ese carácter hasta el final de la línea o del archivo.
- Dentro del comentario se ignoran todos los caracteres, incluso instrucciones de Brainfuck y otros `#`.
- Se reconocen finales de línea LF (`\n`), CRLF (`\r\n`) y CR (`\r`). Primero se determina el final del comentario y después se elimina el salto de línea, para conservar las instrucciones de la línea siguiente.
- No hay comentarios de bloque ni un mecanismo de escape para `#`.
- Los demás caracteres, incluidos espacios y tabulaciones, se conservan para el lexer.

Por ejemplo:

```text
++ # estas instrucciones se ignoran: >---[]
>+.
```

El texto preprocesado es `++ >+.`. El lexer producirá las instrucciones equivalentes a `++>+.`.

Los comentarios con `#` cambian el significado de algunos programas de Brainfuck estándar: en el lenguaje original, `#` se ignora, pero las instrucciones escritas después de él siguen ejecutándose. Esta extensión debe indicarse en la documentación de uso.

### Analizador léxico: `lexer.rs`

Recibe el resultado del preprocesador y produce una secuencia de tokens. Cada token contiene su tipo y su posición original.

Reconoce un tipo de token por cada símbolo: `>`, `<`, `+`, `-`, `.`, `,`, `[` y `]`. Ignora cualquier otro carácter que haya conservado el preprocesador. No comprueba el emparejamiento de corchetes ni ejecuta instrucciones.

Aunque cada token tenga un único carácter, separar esta etapa permite estudiar el análisis léxico y mantener la clasificación de símbolos independiente de los bucles.

### Analizador sintáctico: `parser.rs`

Recibe los tokens y devuelve un programa ejecutable con instrucciones, posiciones originales y destinos de salto precalculados.

Utiliza una pila para asociar cada `[` con su `]`, admitiendo bucles anidados. Un cierre sin apertura o una apertura sin cierre produce un error de sintaxis con su ubicación original.

No hace falta construir un árbol de sintaxis para este diseño: una secuencia de instrucciones con los saltos resueltos permite ejecutar los bucles sin buscar sus corchetes en cada vuelta. Los destinos representan la instrucción posterior al corchete correspondiente, incluido el final del programa.

### Ejecución: `interpreter.rs`

Recibe un programa validado y flujos de entrada y salida de bytes. Mantiene la memoria, el puntero de datos y el índice de la instrucción actual. El estado pertenece a cada ejecución; ejecutar un programa nuevo reinicia la memoria.

El comportamiento de ejecución se define así:

| Aspecto | Decisión |
| --- | --- |
| Memoria | 30 000 celdas de tipo `u8`, inicialmente en cero. |
| Posición inicial | Primera celda y primera instrucción. |
| Aritmética | Circular: incrementar 255 da 0 y decrementar 0 da 255. |
| Límites de memoria | Moverse antes de la primera celda o después de la última produce un error. |
| Entrada | `,` lee un byte; al alcanzar el fin de la entrada, escribe 0 en la celda actual. |
| Salida | `.` escribe el byte de la celda actual. |
| Bucles | `[` salta si la celda actual vale 0; `]` vuelve si es distinta de 0. |

Los flujos de entrada y salida se reciben como dependencias, por ejemplo mediante `Read` y `Write` de Rust. Esto permite usar la terminal o buffers en memoria para comprobar programas sin interacción manual.

### Errores: `error.rs`

Agrupa los errores de lectura del archivo, sintaxis, límites de memoria y entrada o salida. Los módulos devuelven errores al punto de entrada, que decide cómo mostrarlos.

Para errores asociados al código fuente, se informa línea y columna desde 1 en el archivo original. El preprocesador conserva para cada carácter retenido su posición original; el lexer la transfiere a los tokens y el parser a las instrucciones. Las columnas se cuentan por caracteres Unicode, considerando una tabulación como un carácter.

## Comprobaciones

- Preprocesador: comentarios al final del archivo, instrucciones dentro de comentarios, líneas vacías y las tres formas de salto de línea; comprobar que la línea siguiente sigue procesándose.
- Lexer: reconocimiento de los ocho símbolos y descarte de texto restante.
- Parser: bucles vacíos y anidados, aperturas sin cierre y cierres sin apertura.
- Posiciones: errores después de comentarios y saltos de línea que señalen la ubicación original.
- Intérprete: aritmética circular, límites de memoria, entrada, fin de entrada, salida y saltos de bucles.
- Integración: programas completos con salida conocida y archivos con errores de sintaxis que no produzcan salida del programa.
