use std::{env, fs, process::ExitCode};

use interprete_de_brainfuck::{
    error::{InterpreterError, ParserError},
    interpreter::Interpreter,
    lexer::Lexer,
    parser::Parser,
    preprocessor::Preprocessor,
};

fn main() -> ExitCode {
    match ejecutar_archivo() {
        Ok(()) => ExitCode::SUCCESS,
        Err(error) => {
            eprintln!("Error: {error}");
            ExitCode::FAILURE
        }
    }
}

fn ejecutar_archivo() -> Result<(), String> {
    let mut argumentos = env::args_os();
    let programa = argumentos.next().unwrap_or_default();
    let ruta = argumentos
        .next()
        .filter(|_| argumentos.next().is_none())
        .ok_or_else(|| format!("Uso: {} <archivo.bf>", programa.to_string_lossy()))?;

    let source = fs::read_to_string(&ruta)
        .map_err(|error| format!("no se pudo leer '{}': {error}", ruta.to_string_lossy()))?;
    let lineas = source.split(['\r', '\n']).map(str::to_owned).collect();
    let source = Preprocessor::procesar_source(lineas);
    let tokens = Lexer::new(source)
        .tokenizar()
        .map_err(|error| error.to_string())?;
    let ast = Parser::new(tokens)
        .procesar()
        .map_err(|error| match error {
            ParserError::LoopTokenError(_) => "corchete de cierre sin apertura".to_owned(),
            ParserError::NotLoopEndTokenError => "bucle sin corchete de cierre".to_owned(),
        })?;

    Interpreter::new([0; 30_000], ast)
        .ejecutar()
        .map_err(|error| match error {
            InterpreterError::OutOfRangeError => {
                "puntero fuera de los límites de memoria".to_owned()
            }
            InterpreterError::IoError(kind) => format!("falló la entrada o salida: {kind}"),
        })
}
