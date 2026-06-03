from aliyunsdkcore.client import AcsClient
from aliyunsdkcore.request import CommonRequest


def send_sms(template, phoneNumber):
    client = AcsClient('你的accessKeyId', '你的accessSecret', 'default')
    request = CommonRequest()
    request.set_accept_format('json')
    request.set_domain('dysmsapi.aliyuncs.com')
    request.set_method('POST')
    request.set_protocol_type('https')  # https | http
    request.set_version('2017-05-25')
    # 以上部分是公用的不变
    request.set_action_name('SendSms')
    # set_action_name 这个是选择你调用的接口的名称，如：SendSms，SendBatchSms等
    request.add_query_param('RegionId', "default")
    # 这个参数也是固定的

    # request.add_query_param('PhoneNumbers', "15185697146")  # 发给谁
    request.add_query_param('PhoneNumbers', f"{phoneNumber}")
    request.add_query_param('SignName', "testing")  # 签名
    request.add_query_param('TemplateCode', "SMS_254815677")  # 模板编号
    request.add_query_param('TemplateParam', f"{template}")  # 发送验证码内容
    response = client.do_action_with_exception(request)
    print(str(response, encoding='utf-8'))

