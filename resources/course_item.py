from flask import request
from flask.views import MethodView
from flask_smorest import Blueprint, abort
from models.course_item import Course_itemModel
from models.specialization import SpecializationModel
from schemas import Course_ItemSchema
from db import db
from flask_jwt_extended import jwt_required

blp = Blueprint("course_items", "course_items", description="Operations on course items")

@blp.route("/course_item/<int:item_id>")
class CourseItem(MethodView):
    @blp.response(200, Course_ItemSchema)
    def get(self, item_id):
        item = Course_itemModel.query.get_or_404(item_id)
        return item
    
    @jwt_required()
    def delete(self, item_id):
        item = Course_itemModel.query.get_or_404(item_id)
        db.session.delete(item)
        db.session.commit()
        return {"message": "Course item deleted."}


@blp.route("/course_item")
class CourseItemList(MethodView):
    @blp.response(200, Course_ItemSchema(many=True))
    def get(self):
        return Course_itemModel.query.all()

    @jwt_required()
    @blp.arguments(Course_ItemSchema)
    @blp.response(201, Course_ItemSchema)
    def post(self, item_data):
        # Check if the specialization exists
        specialization = SpecializationModel.query.get(item_data["specialization_id"])
        if not specialization:
            abort(404, message="Specialization not found.")

        item = Course_itemModel(**item_data)
        db.session.add(item)
        db.session.commit()
        return item
