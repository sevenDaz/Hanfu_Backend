from flask import Flask, render_template
from exts import db
from views import bp
import config

app = Flask(__name__)
app.config.from_object(config)
app.config['JSON_AS_ASCII'] = False
db.init_app(app)

app.register_blueprint(bp)


@app.route('/top/')
def top():
    return render_template('index.html')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
