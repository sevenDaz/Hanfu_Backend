# from test import predict
#
# print(predict('test2.jpeg'))

from datetime import datetime

# 获取当前时间
now = datetime.now()

# 使用strftime去除所有符号
time_without_symbols = now.strftime('%Y%m%d%H%M%S'+'.jpg')

print(time_without_symbols)