# Cómo funciona la calculadora Brainfuck

[calculadora.bf](../examples/calculadora.bf) lee una expresión formada por dos enteros `i32` y uno de los operadores `+`, `-`, `*` o `/`. Ejecuta el cálculo e imprime el resultado decimal o `Error`, seguido de un salto de línea.

## Ejecutarla

Desde la raíz del repositorio:

```bash
printf '123 + 456\n' | cargo run -- examples/calculadora.bf
printf -- '-12 * 34\n' | cargo run -- examples/calculadora.bf
printf -- '-17 / 5\n' | cargo run -- examples/calculadora.bf
```

Las salidas son `579`, `-408` y `-3`, respectivamente. La división es entera y trunca hacia cero: descarta la parte fraccionaria del cociente.

Para usarla de forma interactiva:

```bash
cargo run -- examples/calculadora.bf
```

Escribe, por ejemplo, `12 + 34` y pulsa Enter. No hay un mensaje de solicitud de datos. La terminal muestra lo que escribes y la calculadora imprime después `46`.

Cada ejecución procesa una expresión. Los números admiten un signo opcional, varios dígitos y ceros iniciales. Puedes separar los elementos con espacios, tabulaciones o saltos de línea; no se admiten espacios entre el signo y sus dígitos ni dentro de un número. Por ejemplo, `-12 * -3` es válido y `- 12 * 3` no lo es.

Después del segundo número se permiten espacios, tabulaciones y retorno de carro; un salto de línea o EOF termina la expresión. Si escribes otras líneas después, no se procesan como nuevos cálculos.

## Por qué utiliza varias celdas

Una celda de este intérprete almacena un byte: un valor entre 0 y 255. Un entero `i32` admite valores entre `-2147483648` y `2147483647`.

La calculadora representa cada magnitud mediante dígitos decimales, con una celda para cada dígito y una bandera de signo separada. El signo vale `0` para positivo y `1` para negativo. La magnitud de `-123` se almacena como `123`; la bandera indica que es negativa.

Los dígitos están ordenados desde las unidades hacia las posiciones mayores:

| Posición decimal | Peso | Dígito de la magnitud 123 |
| --- | --- | --- |
| 0 | 1 | 3 |
| 1 | 10 | 2 |
| 2 | 100 | 1 |
| 3 y siguientes | 1000 y superiores | 0 |

Estas celdas contienen los valores numéricos `3`, `2` y `1`, sin convertirlos a caracteres ASCII. La conversión a texto ocurre al imprimir.

## Distribución de memoria

Las celdas `0..39` son auxiliares globales. Las celdas `40..59` contienen el estado de lectura y cálculo:

| Celda | Nombre en el generador | Uso |
| --- | --- | --- |
| 40 | `CHAR` | Byte leído que se está interpretando |
| 41 | `DIGIT` | Valor numérico del dígito reconocido |
| 42 | `ISDIGIT` | Indica si `CHAR` es un carácter entre `0` y `9` |
| 44 | `SEEN` | Indica que se leyó al menos un dígito del número |
| 45 | `BAD` | Error persistente: una vez activado, permanece activo |
| 46, 47, 48 | `SA`, `SB`, `SR` | Signos del primer número, segundo número y resultado |
| 49, 50, 51, 52 | `PLUS`, `MINUS`, `TIMES`, `DIVIDE` | Banderas del operador seleccionado |
| 53 | `BORROW` | Préstamo final de la última resta de magnitudes |

Las demás celdas de ese bloque están reservadas. A partir de la dirección `60`, cada posición decimal ocupa una fila de 32 celdas:

| Desplazamiento dentro de la fila | Contenido |
| --- | --- |
| 0 | Dígito de la magnitud `A` |
| 1 | Dígito de la magnitud `B` |
| 2 | Dígito del resultado `R` |
| 3 | Dígito del temporal `T` |
| 4 | Dígito del resto `REM` |
| 5 | Dígito del límite permitido `LIMIT` |
| 6..25 | Auxiliares locales de la fila |
| 26 | Marca para recorrer filas |
| 27 | Préstamo de la resta |
| 28 | Acarreo de la suma |
| 29..31 | Reservadas |

La dirección se calcula como `60 + 32 × posición + desplazamiento`. Por ejemplo, las unidades de `A` están en `60`, sus decenas en `92` y sus centenas en `124`.

Hay veinte filas para los dígitos y una fila adicional de centinela. Veinte dígitos permiten conservar el producto completo de las magnitudes de dos entradas `i32` antes de comprobar si el resultado cabe en el rango permitido.

## Lectura: del texto al número

La instrucción `,` consume un byte de la entrada y lo guarda en la celda señalada por el puntero. El código la ejecuta sobre `CHAR`; después reconoce el significado del byte y actualiza los vectores decimales.

Para leer el primer número de `12+34`:

| Paso | Byte leído en `CHAR` | Acción | Magnitud `A`, unidades primero |
| --- | --- | --- | --- |
| 1 | `1`, ASCII 49 | Reconocer el dígito de valor 1 | `[1, 0, 0, …]` |
| 2 | `2`, ASCII 50 | Desplazar el valor anterior y añadir 2 | `[2, 1, 0, …]` |
| 3 | `+`, ASCII 43 | Terminar el número y conservar el operador en `CHAR` | `[2, 1, 0, …]` |

Cada dígito nuevo aplica `magnitud = magnitud × 10 + dígito`. Multiplicar por diez consiste en desplazar los dígitos una fila hacia las posiciones mayores. El desplazamiento empieza por la posición más alta para no destruir los dígitos pendientes de mover.

El carácter `0` tiene código ASCII 48. Se reconoce como dígito aunque su valor numérico sea cero. Es distinto del byte cero que este intérprete guarda cuando `,` alcanza EOF.

El lector exige al menos un dígito, limita la magnitud a diez cifras significativas y compara su valor con el límite correspondiente al signo. Los ceros iniciales no aumentan la magnitud.

## Cómo se construyen condiciones y recorridos

Brainfuck solo ofrece bucles mediante `[` y `]`. El generador construye condiciones con una celda auxiliar: copia una bandera, entra en el bucle si no es cero y limpia la copia al comenzar. Así el cuerpo se ejecuta una sola vez y la bandera original se conserva.

`[-]` limpia una celda. Un bucle que decrementa el origen e incrementa un destino transfiere unidades entre celdas. Para copiar sin consumir el origen, se incrementa también un auxiliar y después se devuelve su contenido al origen.

Para recorrer filas, el programa pone una marca de valor uno en cada fila participante. El cuerpo termina moviendo el puntero a la marca de la fila siguiente, 32 celdas más adelante, antes de ejecutar `]`. Cada nueva vuelta trabaja sobre esa fila. La marca del centinela vale cero y detiene el recorrido.

Este recorrido explica por qué algunos bucles no regresan a la misma celda al cerrarse. El generador mantiene auxiliares locales dentro de cada fila y separa los temporales globales usados por condiciones exteriores.

## Suma y resta

La suma de magnitudes recorre las columnas desde las unidades. Suma el dígito del origen y el acarreo anterior al destino. Cada vez que el destino alcanza diez, lo convierte en cero y lleva uno a la siguiente columna. Por ejemplo, en `19 + 8`, las unidades pasan a `7` y se propaga un acarreo: el resultado es `27`.

La resta también empieza por las unidades. Si necesita decrementar un dígito que vale cero, lo convierte primero en diez y solicita un préstamo a la columna siguiente. Un préstamo al final de las veinte columnas indica que la primera magnitud era menor que la segunda.

Para sumar números con signo:

- Si tienen el mismo signo, suma sus magnitudes y conserva ese signo.
- Si los signos son distintos, resta la magnitud menor de la mayor y conserva el signo de la mayor.

Así, `-12 + 5` calcula la magnitud `12 - 5` y conserva el signo negativo: `-7`.

La resta de números con signo reutiliza ese algoritmo cambiando el signo del segundo operando: `A - B` se calcula como `A + (-B)`. Las magnitudes no se convierten a complemento a dos; el límite `-2147483648` puede representarse mediante su magnitud y su bandera.

## Multiplicación

La multiplicación sigue el método decimal por columnas. Para cada dígito de `B`, suma `A` tantas veces como indique ese dígito y desplaza la suma según la posición decimal.

En `12 × 34`:

- Las unidades de `B` son 4: suma cuatro veces 12, obteniendo 48.
- Las decenas de `B` son 3: suma tres veces 120, obteniendo 360.
- Acumula ambas contribuciones: `48 + 360 = 408`.

El producto es negativo si los signos de los operandos son distintos. El resultado se conserva con hasta veinte dígitos y después se valida su rango `i32`.

## División

La división utiliza magnitudes positivas y baja los dígitos del dividendo desde el de mayor peso, como en una división larga. Antes comprueba que el divisor no sea cero.

En cada posición calcula `resto = resto × 10 + siguiente dígito`. Resta el divisor mientras pueda hacerlo sin dejar un resto negativo. Cada resta exitosa incrementa el dígito correspondiente del cociente.

Para `17 / 5`:

| Dígito que baja | Resto antes de restar | Restas exitosas | Nuevo resto | Dígito del cociente |
| --- | --- | --- | --- | --- |
| 1 | 1 | 0 | 1 | 0 |
| 7 | 17 | 3 | 2 | 3 |

El cociente es `3`; el resto `2` no se imprime. Como el resto de cada paso queda por debajo del divisor, al bajar el siguiente dígito se necesitan como máximo nueve restas exitosas. No se realizan tantas restas como unidades tenga el cociente completo.

Finalmente aplica el signo: `-17 / 5` produce `-3`. El caso `-2147483648 / -1` produce `Error`, porque su resultado positivo excede `2147483647`.

## Límites y errores

El máximo de una magnitud positiva es `2147483647`; el de una negativa es `2147483648`. Para verificar un número, se resta su magnitud al límite en el vector temporal. Un préstamo final activa `BAD`.

| Entrada | Salida | Motivo |
| --- | --- | --- |
| `2147483647 + 0` | `2147483647` | Máximo positivo válido |
| `-2147483648 / 1` | `-2147483648` | Mínimo negativo válido |
| `2147483647 + 1` | `Error` | Desbordamiento del resultado |
| `2147483648 + 0` | `Error` | Primer número fuera del rango |
| `10 / 0` | `Error` | División entre cero |
| `1.5 + 2` | `Error` | Solo se admiten enteros decimales |
| `1 +` | `Error` | Falta el segundo número |
| `1 + 2x` | `Error` | Texto inesperado después del segundo número |

`Error` es texto impreso por el programa Brainfuck. No identifica cuál de estas condiciones ocurrió ni cambia por sí mismo el código de salida del intérprete. No hay recuperación de entrada: para otro cálculo hay que ejecutar de nuevo el programa.

## Impresión del resultado

Si `BAD` está activo, imprime `Error`. En caso contrario, imprime el signo menos únicamente si el resultado es negativo y su magnitud no es cero. Así evita mostrar `-0`.

Después recorre los diez dígitos del resultado desde el de mayor peso y omite los ceros iniciales. Siempre imprime al menos las unidades, de modo que una magnitud nula se muestra como `0`.

Para imprimir un dígito suma 48 temporalmente a su celda y ejecuta `.`. Por ejemplo, el valor numérico `5` se convierte en ASCII 53, el carácter `5`. Después resta 48 para restaurar el dígito. La salida termina con el byte 10, un salto de línea.

## Modificar los comentarios o el código

El archivo `.bf` se genera con [scripts/generar_calculadora.py](../scripts/generar_calculadora.py). Python construye las instrucciones; no calcula las expresiones introducidas por el usuario. El archivo generado ejecuta por sí mismo la lectura, la validación, las operaciones y la salida.

Modifica el generador para que los cambios sobrevivan a la siguiente regeneración:

```bash
python3 scripts/generar_calculadora.py
```

Las llamadas `b.note(...)` añaden comentarios al `.bf`. Los comentarios Python explican cómo se construyen las instrucciones, pero no se copian automáticamente al archivo generado.

Todos los comentarios del `.bf` deben empezar con `#`: el preprocesador elimina desde ese símbolo hasta el final de la línea. El lexer de este proyecto rechaza texto libre sin ese prefijo. El generador también simplifica movimientos consecutivos del puntero y divide el código en líneas de hasta cien caracteres; los saltos de línea no alteran su ejecución.
