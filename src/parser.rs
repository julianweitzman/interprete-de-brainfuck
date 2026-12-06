use crate::lexer::{TokenKind, TokenStreem};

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
