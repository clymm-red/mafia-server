class EnvironmentError(RuntimeError):
    """Потеряли переменную окружения"""

    model_name: str
    missing_fields: list[str]

    def __init__(self, model_name: str, missing_fields: list[str]):
        super().__init__(model_name, missing_fields)
        self.model_name = model_name
        self.missing_fields = missing_fields

    def __str__(self) -> str:
        name = self.model_name
        fiels = self.missing_fields

        return f"Model {name!r} missing env fields: {fiels}"
