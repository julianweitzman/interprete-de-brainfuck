use std::fmt;

use crate::lexer::TokenKind;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum LexerError {
    CaracterInvalido(char),
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ParserError {
    LoopTokenError(TokenKind),
    NotLoopEndTokenError,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum InterpreterError {
    IoError(std::io::ErrorKind),
    OutOfRangeError,
}

impl fmt::Display for LexerError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::CaracterInvalido(caracter) => {
                write!(f, "Carácter inválido: {caracter:?}")
            }
        }
    }
}

impl std::error::Error for LexerError {}
