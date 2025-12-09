from marshmallow import Schema, fields

class PlainCourse_ItemSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)
    type = fields.Str(required=True)

class Course_ItemSchema(PlainCourse_ItemSchema):
    specialization_id = fields.Int(required=True, load_only=True)
    specialization = fields.Nested(lambda: PlainSpecializationSchema(), dump_only=True)

class PlainSpecializationSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)

class SpecializationSchema(PlainSpecializationSchema):
    course_items = fields.List(fields.Nested(PlainCourse_ItemSchema(), dump_only=True))

class UserSchema(Schema):
    id = fields.Int(dump_only=True)
    username = fields.Str(required=True)
    password = fields.Str(required=True, load_only=True)
    type= fields.Str(required=False)
    secret_code=fields.Str(required=False, load_only=True)

