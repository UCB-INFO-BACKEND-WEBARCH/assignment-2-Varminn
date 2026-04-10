import re
from marshmallow import Schema, fields, validate, validates, ValidationError


class CategorySchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    color = fields.Str(validate=validate.Length(max=7))

    @validates('color')
    def validate_color(self, value, **kwargs):
        if value and not re.match(r'^#[0-9A-Fa-f]{6}$', value):
            raise ValidationError('Invalid hex color format. Use #RRGGBB.')


class TaskSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    description = fields.Str(validate=validate.Length(max=500))
    completed = fields.Bool()
    due_date = fields.DateTime(format='iso')
    category_id = fields.Int(allow_none=True)
    created_at = fields.DateTime(dump_only=True, format='iso')
    updated_at = fields.DateTime(dump_only=True, format='iso')
    category = fields.Nested(CategorySchema, dump_only=True)


class TaskUpdateSchema(Schema):
    title = fields.Str(validate=validate.Length(min=1, max=100))
    description = fields.Str(validate=validate.Length(max=500))
    completed = fields.Bool()
    due_date = fields.DateTime(format='iso')
    category_id = fields.Int(allow_none=True)
