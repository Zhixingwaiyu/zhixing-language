from ..extension import db


class Document(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(50))
    title = db.Column(db.String(200))
    filename = db.Column(db.String(200))
    source_type = db.Column(db.String(20))
    text_length = db.Column(db.Integer)
    target_language = db.Column(db.String(20))
    ocr_language_used = db.Column(db.String(20))
    level = db.Column(db.String(20))
    purpose = db.Column(db.String(200))
    original_url = db.Column(db.String(500))
    material = db.Column(db.JSON)
    create_time = db.Column(db.Float, index=True)