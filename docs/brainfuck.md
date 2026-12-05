# Brainfuck

Brainfuck es un lenguaje de programación esotérico creado por Urban Müller en 1993. Su sintaxis tiene solo ocho instrucciones, cada una representada por un carácter. Su sencillez permite estudiar cómo funciona un intérprete, aunque escribir programas en él resulte poco intuitivo.

## Modelo de ejecución

Un programa trabaja sobre una secuencia de celdas de memoria inicialmente en cero. Un puntero señala la celda actual y comienza en la primera. Las instrucciones permiten mover ese puntero, modificar el valor de la celda, leer datos y escribir resultados.

Es habitual utilizar celdas de un byte y una memoria de 30 000 celdas. El tamaño de la memoria, el comportamiento al superar sus límites, el desbordamiento de las celdas y el tratamiento del fin de la entrada dependen del intérprete.

## Sintaxis

| Instrucción | Significado |
| --- | --- |
| `>` | Mueve el puntero una celda a la derecha. |
| `<` | Mueve el puntero una celda a la izquierda. |
| `+` | Incrementa en uno el valor de la celda actual. |
| `-` | Decrementa en uno el valor de la celda actual. |
| `.` | Envía el valor de la celda actual a la salida como un byte. |
| `,` | Lee un byte de la entrada y lo guarda en la celda actual. |
| `[` | Si la celda actual vale cero, salta a la instrucción posterior al `]` correspondiente. |
| `]` | Si la celda actual es distinta de cero, vuelve a la instrucción posterior al `[` correspondiente. |

Las instrucciones se ejecutan en orden, salvo los saltos de los bucles. Los corchetes deben estar emparejados y pueden anidarse. La condición de un bucle se evalúa sobre la celda que señala el puntero en ese momento.

Los demás caracteres se ignoran, incluidos espacios y saltos de línea. Se puede intercalar texto explicativo, pero cualquier carácter que coincida con una de las ocho instrucciones se ejecutará: no existe un delimitador especial para comentarios.

La salida representa bytes, no números escritos en decimal. Por ejemplo, una celda con valor 65 produce `A` al ejecutar `.` si la salida se interpreta como ASCII.

## Ejemplos

### Modificar celdas

```brainfuck
+++>++<-
```

Partiendo de memoria en cero, `+++` deja la primera celda en 3. Después, `>` mueve el puntero a la segunda y `++` la deja en 2. Finalmente, `<-` vuelve a la primera y reduce su valor a 2. Las primeras dos celdas quedan en `[2, 2]`, con el puntero en la primera.

### Repetir instrucciones y escribir un carácter

```brainfuck
+++++[>+++++++++++++<-]>.
```

1. `+++++` establece un contador de 5 en la primera celda.
2. El bucle mueve el puntero a la segunda celda, suma 13, vuelve a la primera y resta 1 al contador.
3. Tras cinco vueltas, la primera celda vale 0 y la segunda vale 65.
4. `>.` selecciona la segunda celda y escribe `A`.

### Leer y devolver un byte

```brainfuck
,.
```

La coma lee un byte y el punto lo escribe. Si la entrada contiene `A`, la salida será `A`. Con caracteres codificados en varios bytes, una sola coma lee únicamente uno de esos bytes.

## Alcance en este proyecto

Esta página describe el lenguaje. El programa actual en `src/main.rs` solo imprime `Hello, world!`; todavía no implementa un intérprete de Brainfuck.

## Referencia

- [Brainfuck en Wikipedia](https://es.wikipedia.org/wiki/Brainfuck): descripción del lenguaje, sus instrucciones y ejemplos.
