import base64
import bisect
import datetime
import hashlib
import hmac
import logging
import random
import socket
import time
from urllib.parse import urlparse

import requests
from uuid import getnode as get_mac

from requests.compat import basestring

logger = logging.getLogger('acl')


class BaseAPI(object):
    def __init__(self, API_KEY, SECRET_KEY, API_SERVER, API_VERSION='1.0'):
        self.API_KEY = API_KEY
        self.SECRET_KEY = SECRET_KEY
        self.API_VERSION = API_VERSION
        self.API_SERVER = API_SERVER

    def _get_mac_address(self):
        '''http://stackoverflow.com/questions/159137/getting-mac-address'''
        _mac = get_mac()
        mac = ':'.join(("%012X" % _mac)[i:i + 2] for i in range(0, 12, 2))
        return mac

    def _get_ip_address(self):
        myname = socket.getfqdn(socket.gethostname())  # 获取本机电脑名
        try:
            myaddr = socket.gethostbyname(myname)  # 获取本机ip
        except socket.gaierror:
            # fix error on Mac OSX http://stackoverflow.com/a/1267524/2714931
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(('8.8.8.8', 1))
            myaddr = s.getsockname()[0]
            s.close()

        return myaddr

    def _get_signature(self, **kwargs):
        bytes_to_sign = '{method}\n{timestamp}\n{nonce}\n{uri}\n{params}'.format(
            method=kwargs['method'],
            timestamp=kwargs['timestamp'],
            nonce=kwargs['nonce'],
            uri=kwargs['uri'],
            params=kwargs['params']
        )

        dig = hmac.new(self.SECRET_KEY.encode('utf-8'), bytes_to_sign.encode('utf-8'),
                       digestmod=hashlib.sha256).digest()
        return base64.b64encode(dig)

    def _ordered_urlencode(self, kwargs):
        '''
        convert kwargs to ordered url params
        '''
        kwList = []
        for k, w in self.__get_items(kwargs):
            bisect.insort_right(kwList, (k, w))
        return '&'.join('%s=%s' % (k, w) for k, w in kwList)

    def __get_items(self, dct_or_tuple):
        if isinstance(dct_or_tuple, dict):
            return dct_or_tuple.items()
        return dct_or_tuple

    def post(self, url, data):
        return self.request_api(url, data, method='POST')

    def get(self, url, data):
        return self.request_api(url, data, method='GET')

    def request_api(self, url, data, method='GET'):
        logger.debug('data: {0}'.format(data))

        if not url.startswith(('http://', 'https://')):
            url = self.API_SERVER + url

        url = '{URL}?{PARAM}'.format(
            URL=url,
            PARAM=self._ordered_urlencode(data)
        )
        urlinfo = urlparse(url)
        timestamp = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S.%f+08:00")
        nonce = '%s%s' % (int(time.time() * 1000), random.randint(1000, 9999))

        signature = self._get_signature(
            method=method.upper(),
            timestamp=timestamp,
            nonce=nonce,
            uri=urlinfo.path,
            params=urlinfo.query
        )

        if data is not None:
            url = url.split('?')[0]

        if method == 'GET':
            request = requests.get
        else:
            request = requests.post
        req = request(url, data=data, headers={
            'X-Hmac-Auth-Timestamp': timestamp,
            'X-Hmac-Auth-Version': self.API_VERSION,
            'X-Hmac-Auth-Nonce': nonce,
            'apiKey': self.API_KEY,
            'X-Hmac-Auth-Signature': signature,
            'X-Hmac-Auth-IP': '1.1.1.1',
            'X-Hmac-Auth-MAC': self._get_mac_address()
        })
        logger.debug('request api: %s' % url)
        result = req.json()
        return result


class UserBaseAPI(BaseAPI):
    def get_user(self, **kw):
        '''
        empId: 工号
        nickNameCn: 花名
        loginName：登陆名
        三者必须填写一个，且只能填写一个

        return `User object`
        '''

        url_dict = {
            'empId': '/rpc/enhancedUserQuery/getUserByEmpId.json',
            'nickNameCn': ['/rpc/enhancedUserQuery/getUserByNickNameCn.json', 'post'],
            'loginName': ['/rpc/enhancedUserQuery/getUserByLoginName.json', 'post'],
        }

        key = kw.keys()[0]
        assert key in url_dict, '`empId`, `nickNameCn` or `loginName`, choose one!'

        val = url_dict[key]
        if isinstance(val, basestring):
            _url, method = val, 'get'
        else:
            _url, method = val

        url = self.API_SERVER + _url
        logger.debug('kw: {0}'.format(kw))
        result = self.request_api(url, kw, method=method)
        return result

    def get_user_id(self, **kwargs):
        '''
        used to get user's userId, userId cound be used to operate permission, such as create a permission.
        '''
        user_data = self.get_user(**kwargs)
        if user_data is not None:
            return str(user_data['content']['id'])

    def get_users(self, key=None):
        url = '/rpc/enhancedUserQuery/findUsers/byKeyWord.json'
        data = {
            'keyWord': key,
            'searchType': 'fuzzy',
            'accountType': '0',
            'hrStatus': 'A',
            'page': '1',
            'sizePerPage': '100'
        }
        return self.post(url, data)

    def get_user_by_empid(self, empid):
        url = '/rpc/enhancedUserQuery/findUsers/byKeyWord.json'
        data = {
            'keyWord': empid,
            'searchType': 'fuzzy',
            'accountType': '0',
            'hrStatus': 'A',
            'page': '1',
            'sizePerPage': '100'
        }
        return self.post(url, data)
