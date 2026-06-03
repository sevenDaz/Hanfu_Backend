from flask_migrate import Migrate, MigrateCommand
from models import UserModel, ArticleModel, AtlasModel, LikeModel, DynastyModel
from flask_script import Manager
from HanFu import app
from exts import db


db.init_app(app)
manage = Manager(app)

Migrate(app, db)
manage.add_command("db", MigrateCommand)


if __name__ == '__main__':
    manage.run()