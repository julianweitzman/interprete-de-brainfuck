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
}
