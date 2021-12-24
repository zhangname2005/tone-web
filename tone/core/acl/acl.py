from .base import UserBaseAPI


class ACL(UserBaseAPI):
    def check_permission(self, userId, *permission_names):
        '''
        used to check user's permission

        :param userId: user's id
        :param permission_names: permission names
        :return: the original HTTP API return value:
        {u'code': 0, u'msg': u'OK', u'checkPermissionResults': [{u'accessible': False,
        u'permissionName': u'create_data_item'},
        {u'accessible': False, u'permissionName': u'create_data_entry'}], u'success': True}

        NOTICE: if pass a permission name which doesn't exist, the result will ignore the permission name
        '''

        # construct a two-dimension tuple as `data`
        result = self.get('/acl/accessControlService/checkPermissions.do',
                          [('userId', userId)] + [('permissionNames', pn) for pn in permission_names]
                          )

        permission_dict = {}
        success = result['success']

        if success:
            permission_json = result.get('checkPermissionResults', [])
            for dct in permission_json:
                permission_dict[dct['permissionName']] = dct['accessible']

        return permission_dict, success

    def check_action(self, userId, *patterns):
        '''
        :param userId: user's Id
        :param patterns: url list
        :return:
        '''
        result = self.get('/acl/accessControlService/checkActions.do',
                          [('userId', userId)] + [('patterns', patt) for patt in patterns]
                          )

        action_dict = {}
        success = result['success']

        if success:
            permission_json = result.get('checkActionResults', [])
            for dct in permission_json:
                action_dict[dct['url']] = dct['accessible']

        return action_dict, success

    def create_permission(self, **kwargs):
        result = self.get('/acl/permissionService/createPermission.do', kwargs)
        return result

    def get_permission(self, permission_name):
        result = self.get('/acl/permissionService/getPermission.do', {
            'permissionName': permission_name
        })
        return result

    def delete_permission(self, permission_name):
        result = self.get('/acl/permissionService/deletePermission.do', {
            'name': permission_name,
        })
        return result
