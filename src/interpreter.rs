use crate::{
    parser::Ast,
    error::InterpetarError,
};

struct Interpreter {
    memoria: [u8; 30_000],
    source: Vec<Ast>,
    ptr: usize,
}

