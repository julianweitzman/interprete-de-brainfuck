use crate::error::LexerError;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum TokenKind {
    MoveRight,
    MoveLeft,
    Increment,
    Decrement,
    Output,
    Input,
    LoopStart,
    LoopEnd,
}

pub type TokenStreem = Vec<TokenKind>;

pub struct Lexer {
    source: String,
}

impl Lexer {
    pub fn new(source: String) -> Self {
        Self { source }
    }

    pub fn tokenizar(&self) -> Result<TokenStreem, LexerError> {
        let mut tokens = TokenStreem::new();

        for caracter in self.source.chars() {
            let token = match caracter {
                '>' => TokenKind::MoveRight,
                '<' => TokenKind::MoveLeft,
                '+' => TokenKind::Increment,
                '-' => TokenKind::Decrement,
                '.' => TokenKind::Output,
                ',' => TokenKind::Input,
                '[' => TokenKind::LoopStart,
                ']' => TokenKind::LoopEnd,
                caracter if caracter.is_whitespace() => continue,
                _ => return Err(LexerError::CaracterInvalido(caracter)),
            };

            tokens.push(token);
        }

        Ok(tokens)
    }
}
