# _*_ coding:utf-8 _*_
"""
Module Description:
Date:
Author: Yfh
"""
from django.db.models import Q
from django.db import transaction

from tone.models import Product, Project, Repo, RepoBranch, ProjectBranchRelation, Baseline, FuncBaselineDetail, \
    PerfBaselineDetail, Workspace
from tone.core.common.services import CommonService
from tone.core.common.expection_handler.error_code import ErrorCode
from tone.core.common.expection_handler.custom_error import ProductException


class ProductService(CommonService):
    @staticmethod
    def filter(queryset, data):
        q = Q()
        q &= Q(name=data.get('name')) if data.get('name') else q
        q &= Q(id=data.get('prd_id')) if data.get('prd_id') else q
        q &= Q(ws_id=data.get('ws_id')) if data.get('ws_id') else q
        return queryset.filter(q)

    def update(self, data, operator):
        prd_id = data.get('prd_id')
        assert prd_id, ProductException(ErrorCode.PRODUCT_ID_NEED)
        obj = Product.objects.get(id=prd_id)
        for key, value in data.items():
            if key == 'name':
                if value != obj.name:
                    self.check_name(value, obj.ws_id)
            if hasattr(obj, key):
                setattr(obj, key, value)
            else:
                pass
        obj.save()

    def create(self, data, operator):
        name = data.get('name')
        description = data.get('description')
        ws_id = data.get('ws_id')
        command = data.get('command')
        assert name, ProductException(ErrorCode.NAME_NEED)
        assert ws_id, ProductException(ErrorCode.WS_NEED)
        self.check_name(name, ws_id)
        Product.objects.create(name=name, description=description, ws_id=ws_id, command=command)

    @staticmethod
    def delete(data, operator):
        prd_id = data.get('prd_id')
        assert prd_id, ProductException(ErrorCode.PRODUCT_ID_NEED)
        if Product.objects.filter(id=prd_id, is_default=True).exists():
            raise ProductException(ErrorCode.DEFAULT_PRODUCT_CAN_NOT_DELETE)
        with transaction.atomic():
            Product.objects.filter(id=prd_id).delete()
            Project.objects.filter(product_id=prd_id).delete()

    @staticmethod
    def check_name(name, ws_id):
        obj = Product.objects.filter(name=name, ws_id=ws_id)
        if obj.exists():
            if name in obj.values_list('name', flat=True):
                raise ProductException(ErrorCode.PRODUCT_DUPLICATION)


class ProjectService(CommonService):
    @staticmethod
    def filter(queryset, data):
        q = Q()
        q &= Q(name__icontains=data.get('name')) if data.get('name') else q
        q &= Q(id=data.get('project_id')) if data.get('project_id') else q
        q &= Q(ws_id=data.get('ws_id')) if data.get('ws_id') else q
        q &= Q(product_id=data.get('product_id')) if data.get('product_id') else q
        q &= Q(product_version=data.get('product_version')) if data.get('product_version') else q
        return queryset.filter(q)

    def update(self, data, operator):
        project_id = data.get('project_id')
        assert project_id, ProductException(ErrorCode.PROJECT_ID_NEED)
        obj = Project.objects.get(id=project_id)
        for key, value in data.items():
            if key == 'name':
                if value != obj.name:
                    self.check_name(value)
            if key == 'is_default':
                self.check_default(value, obj.ws_id, obj.product_id)
            # if key == 'product_version':
            #     if value != obj.product_version:
            #         self.check_product_version(value, obj.ws_id)
            if hasattr(obj, key):
                setattr(obj, key, value)
            else:
                pass
        obj.save()

    def create(self, data, operator):
        name = data.get('name')
        description = data.get('description')
        ws_id = data.get('ws_id')
        product_id = data.get('product_id')
        product_version = data.get('product_version')
        assert name, ProductException(ErrorCode.NAME_NEED)
        assert ws_id, ProductException(ErrorCode.WS_NEED)
        assert product_id, ProductException(ErrorCode.PRODUCT_NEED)
        self.check_name(name)
        # self.check_product_version(product_version, ws_id)
        Project.objects.create(name=name, description=description, ws_id=ws_id, product_version=product_version,
                               product_id=product_id)

    @staticmethod
    def delete(data, operator):
        project_id = data.get('project_id')
        assert project_id, ProductException(ErrorCode.PROJECT_ID_NEED)
        if Project.objects.filter(id=project_id, is_default=True).exists():
            raise ProductException(ErrorCode.DEFAULT_PROJECT_CAN_NOT_DELETE)
        with transaction.atomic():
            project_obj = Project.objects.get(id=project_id)
            baseline_queryset = Baseline.objects.filter(ws_id=project_obj.ws_id, version=project_obj.product_version)
            baseline_id_list = baseline_queryset.values_list('id')
            FuncBaselineDetail.objects.filter(baseline_id__in=baseline_id_list).delete()
            PerfBaselineDetail.objects.filter(baseline_id__in=baseline_id_list).delete()
            baseline_queryset.delete()
            Project.objects.filter(id=project_id).delete()

    @staticmethod
    def check_product_version(product_version, ws_id):
        if product_version:
            if Project.objects.filter(product_version=product_version, ws_id=ws_id).exists():
                raise ProductException(ErrorCode.PRODUCT_VERSION_DUPLICATION)

    @staticmethod
    def check_name(name):
        obj = Project.objects.filter(name=name)
        if obj.exists():
            for tmp_obj in obj:
                if tmp_obj.name == name:
                    workspace = Workspace.objects.filter(id=tmp_obj.ws_id).first()
                    if workspace is not None:
                        raise ProductException((ErrorCode.PROJECT_DUPLICATION[0],
                                                'Workspace: {} 下{}'.format(workspace.show_name,
                                                                           ErrorCode.PROJECT_DUPLICATION[1])))

    @staticmethod
    def check_default(is_default, ws_id, product_id):
        if not is_default:
            return
        with transaction.atomic():
            Project.objects.filter(is_default=True, ws_id=ws_id).update(is_default=False)
            Product.objects.filter(is_default=True, ws_id=ws_id).update(is_default=False)
            Product.objects.filter(id=product_id).update(is_default=True)


class RepoService(CommonService):
    @staticmethod
    def filter(queryset, data):
        q = Q()
        q &= Q(name=data.get('name')) if data.get('name') else q
        q &= Q(id=data.get('repo_id')) if data.get('repo_id') else q
        q &= Q(git_url=data.get('git_url')) if data.get('git_url') else q
        q &= Q(ws_id=data.get('ws_id')) if data.get('ws_id') else q
        return queryset.filter(q)

    def update(self, data, operator):
        repo_id = data.get('repo_id')
        ws_id = data.get('ws_id')
        assert repo_id, ProductException(ErrorCode.REPOSITORY_ID_NEED)
        assert ws_id, ProductException(ErrorCode.WS_NEED)
        with transaction.atomic():
            obj = Repo.objects.get(id=repo_id)
            for key, value in data.items():
                if key == 'name':
                    if value != obj.name:
                        self.check_name(value, ws_id)
                if key == 'git_url':
                    self.check_repo(value)
                    value == obj.git_url or RepoBranch.objects.filter(repo_id=repo_id).delete()
                if hasattr(obj, key):
                    setattr(obj, key, value)
                else:
                    pass
            obj.save()

    def create(self, data, operator):
        name = data.get('name')
        description = data.get('description')
        git_url = data.get('git_url')
        ws_id = data.get('ws_id')
        assert name, ProductException(ErrorCode.NAME_NEED)
        assert git_url, ProductException(ErrorCode.PRODUCT_NEED)
        assert ws_id, ProductException(ErrorCode.WS_NEED)
        self.check_name(name, ws_id)
        self.check_repo(git_url)
        Repo.objects.create(name=name, description=description, git_url=git_url, ws_id=ws_id)

    @staticmethod
    def delete(data, operator):
        repo_id = data.get('repo_id')
        assert repo_id, ProductException(ErrorCode.REPOSITORY_ID_NEED)
        with transaction.atomic():
            Repo.objects.filter(id=repo_id).delete()
            RepoBranch.objects.filter(repo_id=repo_id).delete()
            ProjectBranchRelation.objects.filter(repo_id=repo_id).delete()

    @staticmethod
    def check_name(name, ws_id):
        obj = Repo.objects.filter(name=name, ws_id=ws_id)
        if obj.exists():
            raise ProductException(ErrorCode.PROJECT_DUPLICATION)

    @staticmethod
    def check_repo(repo):
        pass
        # resp, msg = GitlabWrapper.is_valid_repo(repo, repo_pat='^http://.*\.git$')
        # if not resp:
        #     result = ErrorCode.REPO_CHECK_FAIL
        #     raise ProductException((result[0], result[1] + msg))


class RepoBranchService(CommonService):
    @staticmethod
    def filter(queryset, data):
        q = Q()
        q &= Q(name=data.get('name')) if data.get('name') else q
        q &= Q(id=data.get('branch_id')) if data.get('branch_id') else q
        q &= Q(repo_id=data.get('repo_id')) if data.get('repo_id') else q
        return queryset.filter(q)

    def update(self, data, operator):
        branch_id = data.get('branch_id')
        assert branch_id, ProductException(ErrorCode.BRANCH_ID_NEED)
        obj = RepoBranch.objects.get(id=branch_id)
        for key, value in data.items():
            if key == 'name':
                if value != obj.name:
                    self.check_name(value, obj.repo_id)
            if key == 'name':
                self.check_branch(Repo.objects.get(id=obj.repo_id).git_url, value)
            if hasattr(obj, key):
                setattr(obj, key, value)
            else:
                pass
        obj.save()

    def create(self, data, operator):
        name = data.get('name')
        description = data.get('description')
        repo_id = data.get('repo_id')
        assert name, ProductException(ErrorCode.NAME_NEED)
        assert repo_id, ProductException(ErrorCode.REPOSITORY_ID_NEED)
        self.check_name(name, repo_id)
        self.check_branch(Repo.objects.get(id=repo_id).git_url, name)
        RepoBranch.objects.create(name=name, description=description, repo_id=repo_id)

    @staticmethod
    def delete(data, operator):
        branch_id = data.get('branch_id')
        assert branch_id, ProductException(ErrorCode.BRANCH_ID_NEED)
        RepoBranch.objects.filter(id=branch_id).delete()

    @staticmethod
    def check_name(name, repo_id):
        obj = RepoBranch.objects.filter(name=name, repo_id=repo_id)
        if obj.exists():
            raise ProductException(ErrorCode.BRANCH_DUPLICATION)

    @staticmethod
    def check_branch(repo, branch):
        pass
        # gw = GitlabWrapper(repo, branch)
        # if not gw.is_branch_exist():
        #     raise ProductException(ErrorCode.BRANCH_CHECK_FAIL)


class CheckGitLabService(CommonService):

    @staticmethod
    def check_gitlab(data, operator):
        pass
        # check_name = data.get('check_name')
        # if check_name == 'repo':
        #     repo = data.get('repo')
        #     resp, msg = GitlabWrapper.is_valid_repo(repo, repo_pat='^http://.*\.git$')
        #     if not resp:
        #         result = ErrorCode.REPO_CHECK_FAIL
        #         raise ProductException((result[0], result[1] + msg))
        # elif check_name == 'branch':
        #     repo = data.get('repo')
        #     branch = data.get('branch')
        #     gw = GitlabWrapper(repo, branch)
        #     if not gw.is_branch_exist():
        #         raise ProductException(ErrorCode.BRANCH_CHECK_FAIL)
        # else:
        #     raise ProductException(ErrorCode.CHECK_NAME_FAIL)


class ProjectBranchService(CommonService):
    @staticmethod
    def filter(queryset, data):
        q = Q()
        q &= Q(project_id=data.get('project_id')) if data.get('project_id') else q
        return queryset.filter(q)

    @staticmethod
    def create(data, operator):
        project_id = data.get('project_id')
        repo_id = data.get('repo_id')
        branch_id = data.get('branch_id')
        is_master = data.get('is_master')
        assert project_id, ProductException(ErrorCode.PROJECT_ID_NEED)
        assert repo_id, ProductException(ErrorCode.REPOSITORY_ID_NEED)
        assert branch_id, ProductException(ErrorCode.BRANCH_ID_NEED)
        ProjectBranchRelation.objects.create(project_id=project_id, repo_id=repo_id, branch_id=branch_id,
                                             is_master=is_master)

    @staticmethod
    def delete(data, operator):
        relation_id = data.get('relation_id')
        assert relation_id, ProductException(ErrorCode.RELATION_ID_NEED)
        ProjectBranchRelation.objects.filter(id=relation_id).delete()

    @staticmethod
    def update(data, operator):
        relation_id = data.get('relation_id')
        assert relation_id, ProductException(ErrorCode.RELATION_ID_NEED)
        obj = ProjectBranchRelation.objects.get(id=relation_id)
        is_master = data.get('is_master', None)
        if is_master:
            ProjectBranchRelation.objects.filter(project_id=obj.project_id, is_master=True).update(is_master=False)
            obj.is_master = True
        obj.save()
