"""Bank input rules and public API fields."""

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    ValidationInfo,
    field_validator,
)

FIELD_LIMITS = {"name": 150, "location": 255}


class BankInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    name: str = Field(min_length=1, max_length=FIELD_LIMITS["name"])
    location: str = Field(min_length=1, max_length=FIELD_LIMITS["location"])

    @field_validator("name", "location")
    @classmethod
    def check_sql_length(cls, value: str, info: ValidationInfo) -> str:
        # Some characters take two UTF-16 units in SQL Server's NVARCHAR.
        limit = FIELD_LIMITS[info.field_name]
        if len(value.encode("utf-16-le")) // 2 > limit:
            raise ValueError(f"Exceeds the limit of {limit} UTF-16 units")
        return value


class BankResponse(BaseModel):
    id: int
    name: str
    location: str


def format_validation_errors(error: ValidationError) -> dict[str, str]:
    """Return one message per field without exposing submitted values."""
    errors = {}
    for issue in error.errors():
        field = issue["loc"][0] if issue["loc"] else "body"
        errors[field] = issue["msg"]
    return errors
