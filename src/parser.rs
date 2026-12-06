use crate::{
    error::ParserError, 
    lexer::{
        TokenKind, 
        TokenStreem
    }
};

struct Parser {
    source: TokenStreem,
}

enum Ast {
    MoveRight,
    MoveLeft,
    Increment,
    Decrement,
    Output,
    Input,
    Loop(Vec<Ast>),
}

impl Parser {
    fn new(source: TokenStreem) -> Self {
        Self { source }
    }

    fn procesar() -> Ast {
        todo!()
    }

    fn token_to_ast(token: TokenKind) -> Result<Ast, ParserError> {
        match token {
            TokenKind::MoveRight => Ok(Ast::MoveRight),
            TokenKind::MoveLeft  => Ok(Ast::MoveLeft),
            TokenKind::Increment => Ok(Ast::Increment),
            TokenKind::Decrement => Ok(Ast::Decrement),
            TokenKind::Output    => Ok(Ast::Output),
            TokenKind::Input     => Ok(Ast::Input),
            TokenKind::LoopStart |
            TokenKind::LoopEnd   => Err(ParserError::LoopTokenError(token)),
        }
    }
}
