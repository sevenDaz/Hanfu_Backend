from exts import db
from datetime import datetime


class UserModel(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    openid = db.Column(db.String(50), nullable=False, unique=True)
    username = db.Column(db.String(50), nullable=False)
    avatar = db.Column(db.String(255), nullable=False)

    likes = db.relationship('LikeModel', backref=db.backref('users'))


class LikeModel(db.Model):
    __tablename__ = 'like'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    article_id = db.Column(db.Integer, db.ForeignKey('article.id'))


class ArticleModel(db.Model):
    __tablename__ = 'article'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(50), nullable=False)
    outline = db.Column(db.String(150), nullable=False)
    source = db.Column(db.String(50), nullable=False)
    image_url = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text(), nullable=False)
    tag = db.Column(db.String(50), nullable=False)
    hot = db.Column(db.Integer, default=0)

    likes = db.relationship('LikeModel', backref=db.backref('articles'))


class AtlasModel(db.Model):
    __tablename__ = 'atlas'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), nullable=False)
    dynasty = db.Column(db.String(50), nullable=False)
    picture = db.Column(db.String(255), nullable=False)
    detail = db.Column(db.Text, nullable=False)
    annals = db.Column(db.Text, nullable=False)
    tag = db.Column(db.String(50), nullable=False)


class DynastyModel(db.Model):
    __tablename__ = 'dynasty'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), nullable=False)
    pinyin = db.Column(db.String(50), nullable=False)
    image_url = db.Column(db.String(225), nullable=False)
    content = db.Column(db.Text, nullable=False)


