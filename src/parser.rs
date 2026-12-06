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

    fn procesar(&mut self) -> Result<Vec<Ast>, ParserError> {
        let mut body: Vec<Ast> = Vec::new();

        while let Some(&token) = self.source.get(self.ptr) {
            self.ptr += 1;
            match token {
                TokenKind::LoopStart => body.push(self.procesar_loop()?),
                _ => body.push(Self::token_to_ast(token)?),
            }
        }

        Ok(body)
    }

    fn procesar_loop(&mut self) -> Result<Ast, ParserError> {
        let mut body: Vec<Ast> = Vec::new();

        while let Some(&token) = self.source.get(self.ptr) {
            self.ptr += 1;
            match token {
                TokenKind::LoopStart => body.push(self.procesar_loop()?),
                TokenKind::LoopEnd => return Ok(Ast::Loop(body)),
                _ => body.push(Self::token_to_ast(token)?),
            }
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
