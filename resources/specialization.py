from flask import request
from flask.views import MethodView
from flask_smorest import Blueprint, abort
from models.specialization import SpecializationModel
from schemas import SpecializationSchema
from db import db
from flask_jwt_extended import jwt_required

blp = Blueprint("specializations", "specializations", description="Operations on specializations")

@blp.route("/specialization/<int:specialization_id>")
class Specialization(MethodView):
    @blp.response(200, SpecializationSchema)
    def get(self, specialization_id):
        specialization = SpecializationModel.query.get_or_404(specialization_id)
        return specialization
    @jwt_required()
    def delete(self, specialization_id):
        specialization = SpecializationModel.query.get_or_404(specialization_id)
        db.session.delete(specialization)
        db.session.commit()
        return {"message": "Specialization deleted."}


@blp.route("/specialization")
class SpecializationList(MethodView):
    @blp.response(200, SpecializationSchema(many=True))
    def get(self):
        return SpecializationModel.query.all()
    
    @jwt_required()
    @blp.arguments(SpecializationSchema)
    @blp.response(201, SpecializationSchema)
    def post(self, specialization_data):
        # Check if name already exists
        if SpecializationModel.query.filter_by(name=specialization_data["name"]).first():
            abort(400, message="Specialization already exists.")

        specialization = SpecializationModel(**specialization_data)
        db.session.add(specialization)
        db.session.commit()
        return specialization
