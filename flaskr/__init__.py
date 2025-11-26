import os 
import requests
from datetime import datetime, timedelta
import base64
from flask import Flask, jsonify, redirect, request
# Certifique-se que o arquivo routes.py está na mesma pasta e tem o blueprint definido
from .routes import spotify_bp 

tokens = {}

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY='dev',
        DATABASE=os.path.join(app.instance_path, 'flaskr.sqlite'),
    )

    if test_config is None:
        # load the instance config, if it exists, when not testing
        app.config.from_pyfile('config.py', silent=True)
    else:
        # load the test config if passed in
        app.config.from_mapping(test_config)

    # ensure the instance folder exists
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    # 1. REGISTRAR O BLUEPRINT (Já que você importou lá em cima)
    app.register_blueprint(spotify_bp)

    # 2. RETORNAR O APP (A correção principal)
    return app