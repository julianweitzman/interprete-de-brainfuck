use crate::{
    error::ParserError, 
    lexer::{
        TokenKind, 
        TokenStreem
    }
};

struct Parser {
    source: TokenStreem,
    ptr: usize,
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
        Self {
            source,
            ptr: 0,
         }
    }

    fn procesar() -> Ast {
        todo!()
    }

    fn procesar_loop(&mut self) -> Result<Ast, ParserError> {
        let mut token_streem: TokenStreem = vec![];

        while let Some(&token) = self.source.get(self.ptr) {
            self.ptr += 1;
            if token == TokenKind::LoopEnd {
                let body = token_streem
                    .into_iter()
                    .map(Self::token_to_ast)
                    .collect::<Result<Vec<_>, _>>()?;
                return Ok(Ast::Loop(body));
            }
            token_streem.push(token);
        }

        Err(ParserError::NotLoopEndTokenError)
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
