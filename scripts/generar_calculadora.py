#!/usr/bin/env python3
"""Genera el ejemplo Brainfuck de calculadora i32, sin dependencias externas.

Las funciones Python solo construyen texto Brainfuck; el archivo .bf realiza
la lectura, las operaciones, la validacion y la salida por si mismo.
Ejecutar desde cualquier directorio: python3 scripts/generar_calculadora.py.
"""

from contextlib import contextmanager
from pathlib import Path

class BF:
    """Emite instrucciones y sigue la posicion del puntero durante la generacion.

    self.p describe donde quedara el puntero al ejecutar el texto emitido;
    no es el puntero de una calculadora ejecutandose en Python.
    """
    def __init__(self):
        self.p = 0
        self.parts = []
        self.free = list(range(40))
    def emit(self, s): self.parts.append(s)
    def at(self, n):
        d = n - self.p
        self.emit('>' * max(d, 0) + '<' * max(-d, 0))
        self.p = n
    def change(self, n, v=1):
        self.at(n); self.emit('+' * max(v, 0) + '-' * max(-v, 0))
    def clear(self, n): self.at(n); self.emit('[-]')
    def set(self, n, v): self.clear(n); self.change(n, v)
    @contextmanager
    def temps(self, count=1):
        # Reservar evita que dos condiciones anidadas compartan una celda viva.
        # Limpiar al entrar y salir permite reutilizar los auxiliares con seguridad.
        cells = []
        for _ in range(count):
            cell = min(self.free, key=lambda c: abs(c - self.p))
            self.free.remove(cell)
            cells.append(cell)
        for c in cells: self.clear(c)
        yield cells[0] if count == 1 else cells
        for c in cells: self.clear(c)
        self.free.extend(reversed(cells))
    @contextmanager
    def loop(self, n):
        self.at(n); self.emit('[')
        yield
        self.at(n); self.emit(']')
    def move(self, a, b):
        # Transferencia destructiva: suma a sobre b y deja a en cero.
        # El llamador limpia b si necesita reemplazar su contenido.
        with self.loop(a): self.change(a, -1); self.change(b)
    def copy(self, a, b):
        # Repartir a entre b y t; devolver luego t a a conserva el origen.
        assert a != b
        self.clear(b)
        with self.temps() as t:
            with self.loop(a):
                self.change(a, -1); self.change(b); self.change(t)
            self.move(t, a)
    @contextmanager
    def when(self, a):
        # Ejecutar una sola vez si a no es cero, sin consumir el valor de a.
        with self.temps() as t:
            self.copy(a, t)
            with self.loop(t):
                self.clear(t)
                yield
    @contextmanager
    def zero(self, a):
        # Bandera inicialmente cierta; cualquier valor no nulo de a la apaga.
        with self.temps() as flag:
            self.set(flag, 1)
            with self.when(a): self.clear(flag)
            with self.loop(flag):
                self.clear(flag)
                yield
    @contextmanager
    def equals(self, a, value):
        # a == value equivale a que su diferencia sea cero en una copia.
        with self.temps() as t:
            self.copy(a, t); self.change(t, -value)
            with self.zero(t): yield
    def read(self): self.at(CHAR); self.emit(',')
    def note(self, msg): self.emit('\n# ' + msg + '\n')
    def text(self, msg):
        with self.temps() as c:
            prev = 0
            for ch in msg:
                self.change(c, ord(ch) - prev); self.emit('.'); prev = ord(ch)

b = BF()
# Celdas 0..39: temporales globales; 40..59: estado; desde 60: filas decimales.
CHAR, DIGIT, ISDIGIT, ACTIVE, SEEN, BAD = range(40, 46)
SA, SB, SR, PLUS, MINUS, TIMES, DIVIDE, BORROW, CARRY = range(46, 55)
A, B, R, T, REM, LIMIT = [[60 + row * 32 + col for row in range(20)] for col in range(6)]

def zero_array(a):
    for c in a: b.clear(c)

@contextmanager
def rows(count):
    # Este bucle recorre filas durante la ejecucion del .bf, no en Python.
    # Su cuerpo se emite una vez usando direcciones de la primera fila.
    # Al avanzar 32 celdas antes de ], la siguiente vuelta opera sobre otra fila.
    # Todos los temporales del cuerpo deben estar dentro de la fila: las celdas
    # globales reservadas por condiciones exteriores no pueden ser pisadas.
    # La marca de la fila siguiente a la ultima permanece en cero y detiene el bucle.
    for i in range(count): b.set(60 + i * 32 + 26, 1)
    saved_free = b.free
    b.free = list(range(66, 86))
    b.at(86); b.emit('[')
    yield
    b.clear(86); b.at(118); b.emit(']')
    # Corregir el seguimiento estatico: al terminar estaremos en el centinela.
    b.p = 60 + count * 32 + 26
    b.free = saved_free

def copy_array(a, dest):
    with rows(len(a)): b.copy(a[0], dest[0])

def classify_digit():
    # ASCII 48..57 son caracteres; DIGIT contiene su valor numerico 0..9.
    # ISDIGIT distingue el caracter cero de un separador o del fin de entrada.
    b.clear(ISDIGIT); b.clear(DIGIT)
    for n in range(10):
        with b.equals(CHAR, 48 + n):
            b.set(ISDIGIT, 1); b.set(DIGIT, n)

def skip_space(newline=True):
    # Conservar CHAR al encontrar el primer byte que no sea espacio admitido.
    # Despues del segundo numero, LF debe finalizar la expresion, no consumirse.
    with b.temps() as repeat:
        b.set(repeat, 1)
        with b.loop(repeat):
            b.clear(repeat)
            for code in ([9, 10, 13, 32] if newline else [9, 13, 32]):
                with b.equals(CHAR, code): b.set(repeat, 1)
            with b.when(repeat): b.read()

def subtract(x, y, out):
    # Restar magnitudes de unidades a decenas, etc., propagando el prestamo.
    # Si una columna contiene cero, convertirlo en diez antes de decrementar.
    # El resultado temporal de una resta negativa queda modulo 10**20; nunca
    # se imprime: BORROW indica que hay que invertir el orden de los operandos.
    assert out != x and out != y
    b.clear(87)
    with rows(len(x)):
        with b.temps() as n:
            b.copy(y[0], n); b.move(87, n); b.copy(x[0], out[0])
            with b.loop(n):
                b.change(n, -1)
                with b.zero(out[0]): b.set(out[0], 10); b.set(87, 1)
                b.change(out[0], -1)
        b.clear(119); b.move(87, 119)
    b.clear(BORROW); b.move(60 + len(x) * 32 + 27, BORROW)

def add_to(x, dest):
    # Sumar digitos y acarreo anterior. Al llegar a diez, escribir cero y
    # llevar uno a la siguiente columna. El origen x queda intacto.
    b.clear(88)
    with rows(len(x)):
        with b.temps() as n:
            b.copy(x[0], n); b.move(88, n)
            with b.loop(n):
                b.change(n, -1); b.change(dest[0])
                with b.equals(dest[0], 10): b.clear(dest[0]); b.set(88, 1)
        b.clear(120); b.move(88, 120)
    b.clear(60 + len(x) * 32 + 28)

def set_limit(sign):
    zero_array(LIMIT)
    for c, digit in zip(LIMIT, reversed('2147483647')): b.set(c, int(digit))
    with b.when(sign): b.change(LIMIT[0])

def check_range(value, sign):
    # limite - magnitud pide un prestamo final solo si la magnitud es excesiva.
    # BAD es persistente: una comprobacion correcta no borra errores anteriores.
    set_limit(sign)
    subtract(LIMIT, value, T)
    with b.when(BORROW): b.set(BAD, 1)

def read_number(value, sign, label):
    b.note('Leer ' + label + ': signo opcional y uno o mas digitos ASCII.')
    b.note('CHAR conserva el primer byte aun no interpretado. Saltar espacios no consume el siguiente elemento.')
    b.note('Signo 0 significa positivo; signo 1 significa negativo. El signo se guarda aparte de la magnitud.')
    skip_space()
    with b.temps() as had_sign:
        with b.equals(CHAR, 45): b.set(sign, 1); b.set(had_sign, 1)
        with b.equals(CHAR, 43): b.set(had_sign, 1)
        with b.when(had_sign): b.read()
    b.note('Cada digito desplaza la magnitud una posicion decimal: valor = valor * 10 + digito.')
    b.note('La coma consume el siguiente byte; el bucle termina al encontrar un separador o EOF.')
    b.note('Ejemplo: leer 1 guarda [1,0,...]; leer despues 2 produce [2,1,0,...], es decir, doce.')
    b.note('ISDIGIT distingue el caracter ASCII 0, cuyo valor es 48, del byte cero usado al alcanzar EOF.')
    b.clear(SEEN)
    classify_digit()
    with b.loop(ISDIGIT):
        b.set(SEEN, 1)
        # Antes de desplazar, un digito no nulo en la posicion 9 indica
        # que el siguiente paso excederia diez cifras significativas.
        # Los ceros iniciales no cuentan: desplazar cero sigue dando cero.
        with b.when(value[9]): b.set(BAD, 1)
        for i in range(9, 0, -1):
            b.clear(value[i]); b.move(value[i - 1], value[i])
        b.move(DIGIT, value[0])
        b.read(); classify_digit()
    with b.zero(SEEN): b.set(BAD, 1)
    b.note('Comprobar el rango de ' + label + ': maximo 2147483647 o magnitud 2147483648 si es negativo.')
    b.note('Restar magnitud al limite en un temporal: si queda un prestamo final, activar BAD sin borrar errores previos.')
    check_range(value, sign)

def xor_signs():
    # Producto y cociente son negativos exactamente cuando los signos difieren.
    b.copy(SA, SR)
    with b.when(SB):
        with b.temps() as inverse:
            b.set(inverse, 1)
            with b.when(SR): b.clear(inverse)
            b.copy(inverse, SR)

def signed_add():
    b.note('Con signos iguales se suman magnitudes conservando el signo; cada columna acarrea al llegar a diez.')
    b.note('Con signos distintos se resta la magnitud menor de la mayor y se conserva el signo de la mayor.')
    b.note('Para comparar, se resta en un vector temporal: un prestamo final indica que A es menor que B.')
    with b.temps() as opposite:
        b.copy(SA, opposite)
        with b.when(SB):
            with b.temps() as inv:
                b.set(inv, 1)
                with b.when(opposite): b.clear(inv)
                b.copy(inv, opposite)
        with b.zero(opposite):
            copy_array(A, R); add_to(B, R); b.copy(SA, SR)
        with b.when(opposite):
            subtract(A, B, T)
            with b.temps() as less:
                b.copy(BORROW, less)
                with b.zero(less): copy_array(T, R); b.copy(SA, SR)
                with b.when(less): subtract(B, A, R); b.copy(SB, SR)

b.note('CALCULADORA DE ENTEROS i32 EN BRAINFUCK')
b.note('Generado por scripts/generar_calculadora.py; editar ese archivo para regenerar este ejemplo.')
b.note('Uso: printf -- "-123 * 45\\n" | cargo run -- examples/calculadora.bf')
b.note('Lee una sola expresion: entero operador entero; termina con Enter o EOF.')
b.note('Admite signos opcionales y espacios entre elementos; tambien entradas en lineas separadas.')
b.note('Rango de entrada y resultado: -2147483648 a 2147483647.')
b.note('Division entera truncada hacia cero. No hay decimales ni precedencia de operadores.')
b.note('Error indica sintaxis invalida, division por cero o desbordamiento i32.')
b.note('Todas las anotaciones empiezan con # porque el lexer del proyecto exige ese prefijo.')
b.note('MEMORIA: 0..39 temporales; 40 caracter leido; 41 digito; 42 indicador de digito;')
b.note('43 reservado; 44 numero leido; 45 error; 46 signo A; 47 signo B; 48 signo resultado;')
b.note('49 suma; 50 resta; 51 multiplicacion; 52 division; 53 prestamo final; 54 reservado.')
b.note('Desde la celda 60 hay filas de 32 celdas, una por posicion decimal; unidades primero.')
b.note('En cada fila: +0 A, +1 B, +2 resultado, +3 temporal, +4 resto, +5 limite,')
b.note('+6..25 auxiliares, +26 marca de recorrido, +27 prestamo y +28 acarreo.')
b.note('Las primeras veinte filas guardan digitos 0..9; la fila 21 es centinela.')
b.note('Los bucles por filas avanzan 32 celdas antes del corchete de cierre; paran al llegar al centinela.')
b.note('Veinte digitos permiten calcular el producto completo antes de comprobar su rango.')
b.note('No se almacena un i32 en una celda: se combinan digitos y una bandera de signo.')
b.note('Los bucles de copia conservan el original mediante una celda auxiliar; [-] limpia una celda.')
b.read()
read_number(A, SA, 'el primer numero')
b.note('Leer y validar exactamente un operador + - * /.')
skip_space()
for code, flag in [(43, PLUS), (45, MINUS), (42, TIMES), (47, DIVIDE)]:
    with b.equals(CHAR, code): b.set(flag, 1)
with b.temps() as found:
    for flag in [PLUS, MINUS, TIMES, DIVIDE]:
        with b.when(flag): b.set(found, 1)
    with b.zero(found): b.set(BAD, 1)
b.read()
read_number(B, SB, 'el segundo numero')
b.note('Despues del segundo numero solo se admiten espacios, salto de linea o EOF.')
skip_space(False)
with b.temps() as valid_end:
    with b.equals(CHAR, 0): b.set(valid_end, 1)
    with b.equals(CHAR, 10): b.set(valid_end, 1)
    with b.zero(valid_end): b.set(BAD, 1)

b.note('Calcular solo si ambos numeros y el operador son validos.')
b.note('Las banderas de operador seleccionan una unica rama; las otras se saltan mediante bucles condicionales.')
b.note('A y B son magnitudes: para -12, A guarda unidades 2 y decenas 1; SA vale 1.')
with b.zero(BAD):
    b.note('SUMA Y RESTA: restar equivale a cambiar el signo B y sumar.')
    with b.when(MINUS):
        with b.temps() as inv:
            b.set(inv, 1)
            with b.when(SB): b.clear(inv)
            b.copy(inv, SB)
    with b.temps() as sum_or_sub:
        b.copy(PLUS, sum_or_sub)
        with b.when(MINUS): b.set(sum_or_sub, 1)
        with b.when(sum_or_sub): signed_add()
    b.note('MULTIPLICACION: por cada digito B[j], sumar A desplazado j posiciones tantas veces como indique B[j].')
    b.note('Cada columna propaga un acarreo decimal; se conserva el producto completo en veinte digitos.')
    b.note('Ejemplo 12 * 34: sumar cuatro veces 12 y tres veces 120, para obtener 408.')
    b.note('El signo del producto es negativo si solo uno de los operandos es negativo.')
    with b.when(TIMES):
        xor_signs()
        for j in range(10):
            b.note('Columna de multiplicacion ' + str(j) + ': peso 10 elevado a ' + str(j) + '.')
            with b.temps() as repeat:
                b.copy(B[j], repeat)
                with b.loop(repeat):
                    b.change(repeat, -1)
                    add_to(A[:20-j], R[j:])
    b.note('DIVISION: detectar divisor cero antes de iniciar la division larga decimal.')
    b.note('Un divisor con todos sus digitos en cero activa BAD; no se ejecuta el bucle de restas.')
    b.note('En cada paso: resto = resto * 10 + siguiente digito; cada resta exitosa suma uno al digito del cociente.')
    b.note('El resto anterior es menor que el divisor, por lo que cada digito del cociente requiere como maximo nueve restas.')
    b.note('Ejemplo 17 / 5: al bajar 1 no se puede restar; al bajar 7, tres restas dejan resto 2 y cociente 3.')
    b.note('Se descarta el resto y se aplica el signo al cociente; por eso -17 / 5 imprime -3.')
    with b.when(DIVIDE):
        xor_signs()
        with b.temps() as nonzero:
            for c in B:
                with b.when(c): b.set(nonzero, 1)
            with b.zero(nonzero): b.set(BAD, 1)
            with b.when(nonzero):
                for j in range(9, -1, -1):
                    b.note('Division: bajar el digito ' + str(j) + ' del dividendo; restar el divisor hasta que el resto sea menor.')
                    for i in range(19, 0, -1):
                        b.clear(REM[i]); b.move(REM[i - 1], REM[i])
                    b.copy(A[j], REM[0])
                    with b.temps() as repeat:
                        b.set(repeat, 1)
                        with b.loop(repeat):
                            subtract(REM, B, T)
                            with b.when(BORROW): b.clear(repeat)
                            with b.zero(BORROW): copy_array(T, REM); b.change(R[j])
    b.note('Validar el resultado segun su signo, incluyendo el caso -2147483648 / -1.')
    check_range(R, SR)

b.note('SALIDA: Error para entradas invalidas, division por cero o resultado fuera de i32.')
with b.when(BAD): b.text('Error\n')
with b.zero(BAD):
    b.note('Imprimir el signo menos solo si el resultado es negativo y distinto de cero.')
    with b.temps() as nonzero:
        for c in R:
            with b.when(c): b.set(nonzero, 1)
        with b.when(nonzero):
            with b.when(SR): b.text('-')
    b.note('Recorrer los diez digitos de mayor a menor omitiendo ceros iniciales; imprimir al menos el cero final.')
    b.note('Para imprimir un digito se suma 48 y se usa punto: el valor 5 pasa a ASCII 53, caracter 5.')
    b.note('Luego se resta 48 para restaurar el valor numerico. Terminar la salida con un salto de linea ASCII 10.')
    with b.temps() as started:
        for j in range(9, -1, -1):
            with b.when(R[j]): b.set(started, 1)
            if j == 0: b.set(started, 1)
            with b.when(started):
                b.change(R[j], 48); b.at(R[j]); b.emit('.'); b.change(R[j], -48)
    b.text('\n')

# Simplificar movimientos consecutivos y limitar las lineas de codigo a 100
# caracteres. Las notas quedan intactas y no forman parte del programa ejecutable.
raw = ''.join(b.parts)
import re
def collapse_moves(match):
    delta = match[0].count('>') - match[0].count('<')
    return '>' * max(delta, 0) + '<' * max(-delta, 0)
raw = '\n'.join(line if line.startswith('#') else re.sub(r'[<>]+', collapse_moves, line) for line in raw.splitlines())
lines = []
for line in raw.splitlines():
    if line.startswith('#') or not line: lines.append(line)
    else:
        for i in range(0, len(line), 100): lines.append(line[i:i+100])
destination = Path(__file__).resolve().parents[1] / 'examples' / 'calculadora.bf'
destination.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('Generado:', len(raw), 'caracteres;', len(lines), 'lineas')
