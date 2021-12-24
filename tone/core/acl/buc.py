#!/usr/bin/env python
# -*- coding: utf-8  -*-
from django.conf import settings

from .base import UserBaseAPI


class BUC(UserBaseAPI):
    def __init__(self, API_KEY, SECRET_KEY, API_SERVER, API_VERSION='1.0'):
        super().__init__(API_KEY, SECRET_KEY, API_SERVER, API_VERSION)

    def get_user(self, emp_id):
        data = self.get_user_by_empid(emp_id)
        if 'content' in data:
            data = data['content']
        if 'items' in data:
            data = data['items']
        if not data or len(data) < 1:
            return
        user_info = data[0]
        return {
            'emp_id': user_info['empId'],
            'username': user_info['emailPrefix'],
            'first_name': user_info['nickNameCn'] if 'nickNameCn' in user_info else '',
            'last_name': user_info['lastName'],
            'dep_desc': user_info['depDesc'],
            'job_desc': user_info['jobDesc'] if 'jobDesc' in user_info else '',
            'email': user_info['emailAddr']
        }

    def search_user(self, keyword):
        '''
        :keyword:员工旺旺名称,姓名以及拼音,邮箱地址以及前缀,工号
        '''
        user_list = list()
        data = self.get_users(keyword)
        if 'content' in data:
            data = data['content']
        if 'items' in data:
            data = data['items']
        else:
            return user_list
        for d in data:
            user_list.append({
                'emp_id': d['empId'],
                'username': d['emailPrefix'],
                'first_name': d['nickNameCn'] if 'nickNameCn' in d else '',
                'last_name': d['lastName'],
                'dep_desc': d['depDesc'],
                'job_desc': d['jobDesc'] if 'jobDesc' in d else '',
                'email': d['emailAddr'],
                'dep_group_desc': d['depDesc'].split('-')[0] if 'depDesc' in d and d['depDesc'].count('-') > 0 else ''})
        return user_list


buc = BUC(settings.ACL_ACCESS_KEY, settings.ACL_SECRET_KEY, settings.ACL_SERVER, settings.ACL_VERSION)
