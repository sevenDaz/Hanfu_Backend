from flask import Blueprint, jsonify, request, session, make_response, render_template
from models import ArticleModel, UserModel, AtlasModel, LikeModel, DynastyModel
from test import predict
from exts import db
from sendSms import send_sms
import difflib
import config
import requests
import os


basedir = os.path.abspath(os.path.dirname(__file__))
bp = Blueprint('HanFu', __name__)


def similar(str1, str2):
    diff_result = difflib.SequenceMatcher(None, str1, str2).ratio()
    return diff_result


def check_status(openid, id):
    user = UserModel.query.filter(UserModel.openid == openid).first()
    if LikeModel.query.filter(LikeModel.user_id == user.id, LikeModel.article_id == id).first():
        return 1
    else:
        return 0


# 主页面
@bp.route('/index/<page>/')
def index(page):
    try:
        data = []
        articles = ArticleModel.query.order_by(ArticleModel.id).limit(page).all()
        for article in articles:
            data.append({
                'id': article.id,
                'title': article.title,
                'image_url': article.image_url,
                'outline': article.outline,
                'tag': article.tag,
            })
        return jsonify({
            'code': 200,
            'data': data
        })
    except:
        return jsonify({
            'code': 401,
            'message': '传参方式错误'
        })


# 主页面文章数据
@bp.route('/art_detail/', methods=['POST'])
def art_detail():
    if request.method == 'POST':
        id = request.form.get('id')
        openid = request.form.get('openid')
        article = ArticleModel.query.filter(ArticleModel.id == id).first()
        status = check_status(openid, id)
        return jsonify({
            'id': article.id,
            'title': article.title,
            'source': article.source,
            'image_url': article.image_url,
            'content': article.content,
            'hot': article.hot,
            'status': status
        })
    else:
        return jsonify({
            'code': 500,
            'message': "内部错误"
        })


# 汉服图鉴主页面
@bp.route('/atlas_page/')
def atlas_page():
    data = []
    Atlas = AtlasModel.query.order_by(AtlasModel.id).all()
    for Atla in Atlas:
        data.append({
            'id': Atla.id,
            'name': Atla.name,
            'dynasty': Atla.dynasty,
            'picture': Atla.picture,
            'tag': Atla.tag
        })
    return jsonify({
        'code': 200,
        'Atlas': data
    })


# 汉服图鉴详情
@bp.route('/atlas_detail/<id>/')
def atlas_detail(id):
    try:
        Atlas = AtlasModel.query.filter(AtlasModel.id == id).first()
        return jsonify({
            'code': 200,
            'id': Atlas.id,
            'name': Atlas.name,
            'annals': Atlas.annals,
            'dynasty': Atlas.dynasty,
            'picture': Atlas.picture,
            'detail': Atlas.detail,
            'tag': Atlas.tag
        })
    except:
        return jsonify({
            'code': 401,
            'message': '传参方式错误'
        })


# 各朝代信息
@bp.route('/dynasty/<id>/')
def dynasty(id):
    try:
        Dynasty = DynastyModel.query.filter(DynastyModel.id == id).first()
        return jsonify({
            'code': 200,
            'id': Dynasty.id,
            'name': Dynasty.name,
            'pinyin': Dynasty.pinyin,
            'image_url': Dynasty.image_url,
            'content': Dynasty.content
        })
    except:
        return jsonify({
            'code': 500,
            'message': "内部错误"
        })


# 汉服分类
@bp.route('/atlas_class/<tag>/')
def atlas_class(tag):
    try:
        Atlas = AtlasModel.query.filter(AtlasModel.tag == tag).all()
        data = []
        for Atla in Atlas:
            data.append({
                'id': Atla.id,
                'name': Atla.name,
                'picture': Atla.picture,
                'tag': Atla.tag
            })
        return jsonify({
            'code': 200,
            'data': data
        })
    except:
        return jsonify({
            'code': 401,
            'message': '传参方式错误'
        })


# 登录
@bp.route('/login/', methods=['POST'])
def login():
    if request.method == 'POST':
        code = request.form.get('code')
        url = 'https://api.weixin.qq.com/sns/jscode2session?appid={}&secret={}&js_code={}&grant_type=authorization_code'.format(config.APPID, config.APPSECRET, code)
        r = requests.get(url)
        # print(r)
        openid = eval(r.text)['openid']
        return jsonify({
            'code': 200,
            'openid': openid
        })


# 登录存入数据
@bp.route('/regist_login/', methods=['POST'])
def regist_login():
    if request.method == 'POST':
        openid = request.form.get('openid')
        username = request.form.get('username')
        avatar = request.form.get('avatar')
        if openid and username and avatar:
            user = UserModel.query.filter(UserModel.openid == openid).first()
            if user:
                return jsonify({
                    'code': 402,
                    'message': '已注册过，请勿重复注册'
                })
            else:
                new_user = UserModel(openid=openid, username=username, avatar=avatar)
                db.session.add(new_user)
                db.session.commit()
                return jsonify({
                    'code': 200,
                    'message': '存入成功'
                })
        return jsonify({
            'code': 400,
            'message': '存入失败！openid、用户名或者avatar未填写'
        })
    return jsonify({
        'code': 401,
        'message': '传参方式错误'
    })


# 返回用户的个人信息，包括头像、昵称
@bp.route("/information/", methods=['POST'])
def information():
    if request.method == 'POST':
        openid = request.form.get('openid')
        user = UserModel.query.filter(UserModel.openid == openid).first()
        if user:
            return jsonify({
                'code': 200,
                'username': user.username,
                'avatar': user.avatar
            })
    else:
        jsonify({
            'code': 401,
            'message': '传输方式错误'
        })


# 对文章进行收藏操作的处理
@bp.route('/favor/', methods=['POST'])
def favor():
    if request.method == 'POST':
        openid = request.form.get('openid')
        id = request.form.get('id')
        user = UserModel.query.filter(UserModel.openid == openid).first()
        article = ArticleModel.query.filter(ArticleModel.id == id).first()
        Like_arts = LikeModel.query.filter(LikeModel.user_id == user.id).all()
        for Like_art in Like_arts:
            if Like_art.article_id == article.id:
                db.session.delete(Like_art)
                db.session.commit()
                return jsonify({
                    "code": 200,
                    'message': "取消收藏成功"
                })
        Favor = LikeModel(user_id=user.id, article_id=article.id)
        db.session.add(Favor)
        db.session.commit()
        return jsonify({
            'code': 200,
            'message': "添加收藏成功"
        })
    else:
        return jsonify({
            'code': 400,
            'message': "请求方式错误"
        })


# 个人收藏页面
@bp.route('/collection/<openid>/')
def collection(openid):
    try:
        user = UserModel.query.filter(UserModel.openid == openid).first()
        likes = LikeModel.query.filter(LikeModel.user_id == user.id).all()
        articles = []
        for like in likes:
            article = ArticleModel.query.filter(ArticleModel.id == like.article_id).first()
            articles.append({
                'id': article.id,
                'title': article.title,
                'image_url': article.image_url,
                'outline': article.outline,
                'tag': article.tag,
            })
        return jsonify({
            'code': 200,
            'articles': articles
        })
    except:
        return jsonify({
            'code': 500,
            'message': '内部错误'
        })


# 搜索图鉴功能
@bp.route('/search/', methods=['POST'])
def search():
    if request.method == 'POST':
        try:
            search = request.form.get('search')
            names = AtlasModel.query.order_by(AtlasModel.id).with_entities(AtlasModel.name).all()
            dynasties = AtlasModel.query.order_by(AtlasModel.id).with_entities(AtlasModel.dynasty).all()
            atlas = []
            atlas2 = []

            for name in names:
                if similar(name[0], search) > 0.35:
                    for i in AtlasModel.query.filter(AtlasModel.name == name[0]):
                        atlas.append(i)
            for dy in dynasties:
                if similar(dy[0], search) > 0.55:
                    for i in AtlasModel.query.filter(AtlasModel.dynasty == dy[0]):
                        atlas2.append(i)
                    break
            atlas.extend(atlas2)
            atlas = list(set(atlas))
            data = []

            for atla in atlas:
                data.append({
                    'id': atla.id,
                    'name': atla.name,
                    'picture': atla.picture,
                    'detail': atla.detail,
                    'dynasty': atla.dynasty,
                    'tag': atla.tag
                })

            return jsonify({
                'code': 200,
                'data': data,
            })
        except:
            return jsonify({
                'code': 401,
                'message': "传参方式错误"
            })


# 图像识别功能
@bp.route('/publish/', methods=['POST', 'GET'])
def publish():
    if request.method == 'POST':
        f = request.files.get('file')
        path = basedir + r"/static" + "/"
        file_path = path + f.filename
        f.save(file_path)
        # print("publish" + file_path)
        # /srv/HanFu/static/tmpxxxxxxx
        result = predict(file_path)
        # print(type(res))
        return jsonify({
            'code': 200,
            'result': result
        })
    else:
        return jsonify({
            'code': 401,
            'message': "传参方式错误"
        })


@bp.route('/static/<filename>/', methods=['GET'])
def show_photo(filename):
    # file_dir = os.path.join(basedir, app.config['UPLOAD_FOLDER'])
    if request.method == 'GET':
        if filename is None:
            pass
        else:
            image_data = open(os.path.join('sources/%s' % filename), "rb").read()
            response = make_response(image_data)
            response.headers['Content-Type'] = 'image/png'
            return response
    else:
        pass

# @bp.route('/image/<name>/<filename>/', methods=['GET'])
# def show_photo(name, filename):
#     # file_dir = os.path.join(basedir, app.config['UPLOAD_FOLDER'])
#     if request.method == 'GET':
#         if filename is None:
#             pass
#         else:
#             image_data = open(os.path.join('image/%s/%s'% name % filename), "rb").read()
#             response = make_response(image_data)
#             response.headers['Content-Type'] = 'image/png'
#             return response
#     else:
#         pass


# 前端所用图片传入
@bp.route('/image/')
def image():
    return jsonify({
        'code': 200,
        'Carousel_map': ['https://img1.baidu.com/it/u=3043900425,3074084211&fm=26&fmt=auto',
                         'https://img1.baidu.com/it/u=2602252559,1367415754&fm=26&fmt=auto',
                         'https://img0.baidu.com/it/u=3187101090,3873001983&fm=26&fmt=auto'
                         ],
        'index':['xxxx',
                 'xxxxx',
                 'xxxxxx'],
        'dailywork':['xxx',
                     'xxxx',
                     'xxxxx'],

    })


@bp.route('/signup/', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('name')
        telephone = request.form.get('phoneNumber')
        template = {
            'username': username
        }
        send_sms(template, telephone)
        return jsonify({
            'code': 200,
            'message': "报名成功"
        })
    else:
        return jsonify({
            'code': 400,
            'message': "出错！"
        })
