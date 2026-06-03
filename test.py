import tensorflow as tf
import glob
import numpy as np
model = tf.keras.models.load_model('han_style')


# imgs_path = glob.glob('pages/*/*.jpg')
# # print(imgs_path)
# # print(len(imgs_path))
# all_labels_name = [imgs_p.split('\\')[1] for imgs_p in imgs_path]
# # print(all_labels_name)
# label_names = np.unique(all_labels_name)
# # print(label_names)
# label_to_index = dict((name,i) for i,name in enumerate(label_names))
# # print(label_to_index)
# index_to_label = dict((v,k) for k,v in label_to_index.items())


# index_to_label = {0: '圆领袍衫', 1: '曲裾', 2: '直裾', 3: '褙子', 4: '襦裙'}
index_to_label = {0: '其他', 1: '圆领袍衫', 2: '曲裾', 3: '直裾', 4: '褙子', 5: '襦裙'}


def load_and_preprocess_image(path):
    image = tf.io.read_file(path)
    image = tf.image.decode_jpeg(image, channels=3)
    image = tf.image.resize(image, [256, 256])
    image = tf.cast(image, tf.float32)
    image = image/255.0
    return image


def predict(path):
    test_tensor = load_and_preprocess_image(path)
    test_tensor = tf.expand_dims(test_tensor, axis=0)
    result = model.predict(test_tensor)
    # print(result)
    return index_to_label.get(np.argmax(result))
