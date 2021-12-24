# from django.http import HttpResponse
#
#
# def data_init(request):
#     """
#     数据初始化
#     :param request:
#     :return:
#     """
#     from tone.models import BaseConfig
#     # if BaseConfig.objects.all().count() > 0:
#     #     return HttpResponse('initial data already exist')
#     if request.GET.get('scope') == 'all':
#         from tone.models import WorkspaceMember, Workspace, User, Product, Project, WorkspaceAccessHistory
#         User.objects.all(query_scope='all').delete(really_delete=True)
#         Workspace.objects.all(query_scope='all').delete(really_delete=True)
#         WorkspaceMember.objects.all(query_scope='all').delete(really_delete=True)
#         WorkspaceAccessHistory.objects.all(query_scope='all').delete(really_delete=True)
#         Product.objects.all(query_scope='all').delete(really_delete=True)
#         Project.objects.all(query_scope='all').delete(really_delete=True)
#
#         from initial.main import initialize_all
#         initialize_all()
#         return HttpResponse('ok')
#     return HttpResponse('...')
#
#
# def add_sys_admin(request):
#     """
#     部署后初始化第一个系统管理员
#     :param request:
#     :return:
#     """
#     from tone.models import RoleMember, Role
#     sys_admin_role = Role.objects.get(title='sys_admin')
#     if RoleMember.objects.filter(role_id=sys_admin_role.id).exists():
#         return HttpResponse('sys admin already exist')
#     RoleMember.objects.filter(user_id=request.GET.get('user_id')).update(role_id=sys_admin_role.id)
#     return HttpResponse('ok')
