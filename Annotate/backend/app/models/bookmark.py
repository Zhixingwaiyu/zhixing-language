# models/bookmark.py
from ..extension import db
import time


class Bookmark(db.Model):
    """用户收藏的生词 / 句子"""
    __tablename__ = "bookmarks"

    id          = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id     = db.Column(db.String(64), nullable=False, index=True)
    # "word" 或 "sentence"
    item_type   = db.Column(db.String(16), nullable=False, default="word", index=True)
    # 收藏的核心内容（词 or 句子）
    content     = db.Column(db.Text, nullable=False)
    # 所在完整句子（词的上下文）
    sentence    = db.Column(db.Text, default="")
    # 所在段落（更宽上下文）
    paragraph   = db.Column(db.Text, default="")
    # LLM 生成的分析（可为空，首次查看时填入）
    analysis    = db.Column(db.Text, default="")
    # 用户自己写的笔记
    note        = db.Column(db.Text, default="")
    language    = db.Column(db.String(8), default="en", index=True)
    # 关联文档（可为空）
    doc_id      = db.Column(db.Integer, db.ForeignKey("document.id"), nullable=True)
    create_time = db.Column(db.Float, default=time.time)

    def to_dict(self):
        return {
            "id":          self.id,
            "user_id":     self.user_id,
            "item_type":   self.item_type,
            "content":     self.content,
            "sentence":    self.sentence,
            "paragraph":   self.paragraph,
            "analysis":    self.analysis,
            "note":        self.note,
            "language":    self.language,
            "doc_id":      self.doc_id,
            "create_time": self.create_time,
        }
