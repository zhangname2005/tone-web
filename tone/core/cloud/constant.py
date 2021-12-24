from django.conf import settings

from tone.core.utils.helper import ObjectDict

DEFAULT_VPC_CIDR_BLOCK = '172.16.0.0/16'
DEFAULT_VSWITCH_CIDR = '172.16.0.0/24'
DEFAULT_VPC_NAME = 'OSTestDefaultVPC'
DEFAULT_VSWITCH_NAME = 'OSTestDefaultVSWITCH'
DEFAULT_EIP_NAME = 'OSTestDefaultEIP'


WORK_ACCESS_CIDR_BLOCK_LIST = [
    '0.0.0.0/0',
    '42.120.0.0/16',
    '106.11.0.0/16',
    '116.251.0.0/16',
    '103.52.0.0/16',
    '11.163.0.0/16',
    '140.205.0.0/16',
    '11.222.0.0/16',
    '11.223.0.0/16',
]

SECURITY_GROUP_DROP_CIDR_BLOCK_LIST = []


class CloudServerStatus(object):
    NORMAL = 0
    RELEASE = 1


# ECS_DEFAULT_AK = ObjectDict(access_id=settings.ALG_OSS_ACCESS_KEY,
#                             access_key=settings.ALG_OSS_ACCESS_SECRET,
#                             region='cn-shanghai',
#                             zone='cn-shanghai-b')
#
# ECI_DEFAULT_AK = ObjectDict(access_id=settings.ALG_OSS_ACCESS_KEY,
#                             access_key=settings.ALG_OSS_ACCESS_SECRET,
#                             region='cn-beijing',
#                             zone='cn-beijing-g')
#
#
# ALIYUN_ILLEGAL_CHAR_LIST = ['_', '*']
