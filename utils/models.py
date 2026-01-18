from pydantic import create_model
from sqlmodel import SQLModel
from typing import Any, Type


class ModelSchema:
    class Meta:
        model: Type[SQLModel]
        fields: list[str] | str = "__all__"
        exclude: set[str] = set()

    @classmethod
    def schema(cls) -> Type[SQLModel]:
        meta = cls.Meta
        model = meta.model

        if meta.fields == "__all__":
            fields = model.model_fields.keys()
        else:
            fields = meta.fields

        exclude = set(meta.exclude)

        annotations = {}
        defaults = {}

        for name in fields:
            if name in exclude:
                continue

            field = model.model_fields[name]
            annotations[name] = field.annotation

            if field.default is not None:
                defaults[name] = field.default

        return create_model(
            f"{model.__name__}Schema",
            **{
                k: (annotations[k], defaults.get(k, ...))
                for k in annotations
            }
        )


'''
class UserSchema(ModelSchema):
    class Meta:
        model = User
        exclude = {"password_hash"}

UserRead = UserSchema.schema()

@app.get("/users/{id}", response_model=UserRead)
def get_user(...):
    return user

def partial_schema(schema: Type[SQLModel]):
    fields = {
        name: (field.annotation | None, None)
        for name, field in schema.model_fields.items()
    }
    return create_model(f"{schema.__name__}Partial", **fields)

'''