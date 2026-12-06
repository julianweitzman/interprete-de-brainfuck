use std::string;

struct Preprocessor {
    source: Vec<String>,
}

impl Preprocessor {
    fn new(source: Vec<String>) -> Self {
        Self { source }
    }

    fn eliminar_comentarios(&mut self) {
        self.source = self
            .source
            .iter()
            .map(|linea| linea.split('#').next().unwrap_or("").to_string())
            .collect();
    }

    fn juntar_a_string(&self) -> String {
        self.source.join("")
    }

    fn procesar_source(source: Vec<String>) -> String {
        let mut preprocessor = Preprocessor::new(source);

        preprocessor.eliminar_comentarios();
        preprocessor.juntar_a_string()
    }
}
