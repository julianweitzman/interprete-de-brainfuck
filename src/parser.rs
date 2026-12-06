use crate::{
    error::ParserError, 
    lexer::{
        TokenKind, 
        TokenStreem
    }
};

pub struct Parser {
    source: TokenStreem,
    ptr: usize,
}

pub enum Ast {
    MoveRight,
    MoveLeft,
    Increment,
    Decrement,
    Output,
    Input,
    Loop(Vec<Ast>),
}

impl Parser {
    pub fn new(source: TokenStreem) -> Self {
        Self {
            source,
            ptr: 0,
         }
    }

    pub fn procesar(&mut self) -> Result<Vec<Ast>, ParserError> {
        let mut body: Vec<Ast> = Vec::new();
        let mut pila: Vec<Vec<Ast>> = Vec::new();

        while let Some(&token) = self.source.get(self.ptr) {
            self.ptr += 1;
            match token {
                TokenKind::LoopStart => pila.push(std::mem::take(&mut body)),
                TokenKind::LoopEnd => {
                    let mut padre: Vec<Ast> = pila
                        .pop()
                        .ok_or(ParserError::LoopTokenError(token))?;
                    padre.push(Ast::Loop(body));
                    body = padre;
                }
                _ => body.push(Self::token_to_ast(token)?),
            }
        }

        if pila.is_empty() {
            Ok(body)
        } else {
            Err(ParserError::NotLoopEndTokenError)
        }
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
