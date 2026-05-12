from flask import Blueprint, request, jsonify
from .models import User
from . import db, bcrypt
import jwt
import datetime
import os

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


def gerar_token(user_id):
    payload = {
        "user_id": user_id,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1),
        "iat": datetime.datetime.utcnow(),
    }
    from flask import current_app
    return jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")


@auth_bp.route("/cadastro", methods=["POST"])
def cadastro():
    dados = request.get_json()

    # Validação dos campos obrigatórios
    if not dados or not all(k in dados for k in ("name", "email", "password")):
        return jsonify({"erro": "Campos obrigatórios: name, email, password"}), 400

    name = dados["name"].strip()
    email = dados["email"].strip().lower()
    password = dados["password"]

    if not name or not email or not password:
        return jsonify({"erro": "Nenhum campo pode estar vazio"}), 400

    # Verifica se o e-mail já existe
    if User.query.filter_by(email=email).first():
        return jsonify({"erro": "E-mail já cadastrado"}), 409

    # Criptografa a senha e salva
    senha_hash = bcrypt.generate_password_hash(password).decode("utf-8")
    novo_usuario = User(name=name, email=email, password=senha_hash)
    db.session.add(novo_usuario)
    db.session.commit()

    token = gerar_token(novo_usuario.id)

    return jsonify({
        "mensagem": "Usuário cadastrado com sucesso",
        "token": token,
        "usuario": {"id": novo_usuario.id, "name": novo_usuario.name, "email": novo_usuario.email}
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    dados = request.get_json()

    if not dados or not all(k in dados for k in ("email", "password")):
        return jsonify({"erro": "Campos obrigatórios: email, password"}), 400

    email = dados["email"].strip().lower()
    password = dados["password"]

    usuario = User.query.filter_by(email=email).first()

    # Verifica usuário e senha
    if not usuario or not bcrypt.check_password_hash(usuario.password, password):
        return jsonify({"erro": "Credenciais inválidas"}), 401

    token = gerar_token(usuario.id)

    return jsonify({
        "mensagem": "Login realizado com sucesso",
        "token": token,
        "usuario": {"id": usuario.id, "name": usuario.name, "email": usuario.email}
    }), 200
