use std::io::{Read, Write};

use crate::{error::InterpreterError, parser::Ast};

const CANT_BYTES: usize = 30_000;

pub struct Interpreter {
    memoria: [u8; CANT_BYTES],
    source: Vec<Ast>,
    ptr: usize,
}

impl Interpreter {
    pub fn new(memoria: [u8; CANT_BYTES], source: Vec<Ast>) -> Self {
        Self {
            memoria,
            source,
            ptr: 0,
        }
    }
    pub fn ejecutar(&mut self) -> Result<(), InterpreterError> {
        let mut entrada = std::io::stdin().lock();
        let mut salida = std::io::stdout().lock();
        // Separar temporalmente source permite modificar el estado al recorrerlo.
        let source = std::mem::take(&mut self.source);
        let resultado = source
            .iter()
            .try_for_each(|comando| self.ejecutar_comando(comando, &mut entrada, &mut salida));
        self.source = source;
        resultado?;
        salida
            .flush()
            .map_err(|error| InterpreterError::IoError(error.kind()))
    }

    fn ejecutar_comando(
        &mut self,
        comando: &Ast,
        entrada: &mut impl Read,
        salida: &mut impl Write,
    ) -> Result<(), InterpreterError> {
        match comando {
            Ast::MoveRight => {
                if self.ptr == self.memoria.len() - 1 {
                    return Err(InterpreterError::OutOfRangeError);
                }
                self.ptr += 1;
            }
            Ast::MoveLeft => {
                if self.ptr == 0 {
                    return Err(InterpreterError::OutOfRangeError);
                }
                self.ptr -= 1;
            }
            Ast::Increment => self.memoria[self.ptr] = self.memoria[self.ptr].wrapping_add(1),
            Ast::Decrement => self.memoria[self.ptr] = self.memoria[self.ptr].wrapping_sub(1),
            Ast::Output => salida
                .write_all(&[self.memoria[self.ptr]])
                .map_err(|error| InterpreterError::IoError(error.kind()))?,
            Ast::Input => {
                let mut byte = [0];
                loop {
                    match entrada.read(&mut byte) {
                        Ok(_) => break,
                        Err(error) if error.kind() == std::io::ErrorKind::Interrupted => continue,
                        Err(error) => return Err(InterpreterError::IoError(error.kind())),
                    }
                }
                self.memoria[self.ptr] = byte[0];
            }
            Ast::Loop(body) => {
                while self.memoria[self.ptr] != 0 {
                    for comando in body {
                        self.ejecutar_comando(comando, entrada, salida)?;
                    }
                }
            }
        }
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn ejecutar_recorre_source_y_lo_conserva() {
        let mut interpreter = Interpreter::new(
            [0; CANT_BYTES],
            vec![Ast::Increment, Ast::MoveRight, Ast::Increment],
        );
        interpreter.ejecutar().unwrap();
        assert_eq!(&interpreter.memoria[..2], &[1, 1]);
        assert_eq!(interpreter.ptr, 1);
        assert_eq!(interpreter.source.len(), 3);
    }

    #[test]
    fn ejecutar_se_detiene_ante_error_y_conserva_source() {
        let mut interpreter = Interpreter::new(
            [0; CANT_BYTES],
            vec![Ast::Increment, Ast::MoveLeft, Ast::Increment],
        );
        assert_eq!(
            interpreter.ejecutar(),
            Err(InterpreterError::OutOfRangeError)
        );
        assert_eq!(interpreter.memoria[0], 1);
        assert_eq!(interpreter.source.len(), 3);
    }

    #[test]
    fn aritmetica_y_limites() {
        let mut interpreter = Interpreter::new([0; CANT_BYTES], vec![]);
        let mut entrada = std::io::empty();
        let mut salida = Vec::new();
        interpreter
            .ejecutar_comando(&Ast::Decrement, &mut entrada, &mut salida)
            .unwrap();
        assert_eq!(interpreter.memoria[0], 255);
        interpreter
            .ejecutar_comando(&Ast::Increment, &mut entrada, &mut salida)
            .unwrap();
        assert_eq!(interpreter.memoria[0], 0);
        assert_eq!(
            interpreter.ejecutar_comando(&Ast::MoveLeft, &mut entrada, &mut salida),
            Err(InterpreterError::OutOfRangeError)
        );
        assert_eq!(interpreter.ptr, 0);
        interpreter.ptr = CANT_BYTES - 1;
        assert_eq!(
            interpreter.ejecutar_comando(&Ast::MoveRight, &mut entrada, &mut salida),
            Err(InterpreterError::OutOfRangeError)
        );
        assert_eq!(interpreter.ptr, CANT_BYTES - 1);
    }

    #[test]
    fn bucle_entrada_y_salida() {
        let mut interpreter = Interpreter::new([0; CANT_BYTES], vec![]);
        let mut entrada = &b"\x03"[..];
        let mut salida = Vec::new();
        for comando in [
            Ast::Input,
            Ast::Loop(vec![
                Ast::MoveRight,
                Ast::Increment,
                Ast::MoveLeft,
                Ast::Decrement,
            ]),
            Ast::MoveRight,
            Ast::Output,
            Ast::Input,
            Ast::Output,
        ] {
            interpreter
                .ejecutar_comando(&comando, &mut entrada, &mut salida)
                .unwrap();
        }
        assert_eq!(salida, [3, 0]);
    }
}
