import os
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv
from .extension import db

from .config import Config


def create_app() -> Flask:
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
    if os.path.exists(env_path):
        load_dotenv(env_path)

    app = Flask(__name__)
    app.config.from_object(Config)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    db.init_app(app)

    # CORS 全局配置
    CORS(app, origins=["http://localhost:8080"])

    with app.app_context():
        from .models import database_model
        from .models import bookmark
        from .models import user

        db.create_all()

        app.config["DOC_SENTENCES"] = {}
        docs = database_model.Document.query.all()
        for doc in docs:
            if doc.material and doc.material.get("sentences"):
                app.config["DOC_SENTENCES"][str(doc.id)] = doc.material.get("sentences")
        print(f"已加载 {len(app.config['DOC_SENTENCES'])} 个文档")

    from .routes import files_blueprint
    from .routes.word import bp as word_blueprint
    from .routes.dictionary_routes import bp as dict_blueprint
    from .routes.chat_routes import bp as chat_blueprint
    from .routes.auth_routes import bp as auth_blueprint

    app.register_blueprint(files_blueprint, url_prefix="/api")
    app.register_blueprint(word_blueprint)
    app.register_blueprint(dict_blueprint)
    app.register_blueprint(chat_blueprint)
    app.register_blueprint(auth_blueprint)

    try:
        from .routes import tts_blueprint

        if tts_blueprint:
            app.register_blueprint(tts_blueprint, url_prefix="/api")
    except ImportError as e:
        print(f"[警告] TTS 模块未加载: {e}")

    @app.route("/health", methods=["GET"])
    def health_check():
        return {"status": "ok"}, 200

    return app
