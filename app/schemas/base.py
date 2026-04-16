from pydantic import BaseModel, ConfigDict

class AppSchema(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,   # lets Pydantic read SQLAlchemy model attributes directly
        populate_by_name=True,  # allows field aliases to work both ways
    )