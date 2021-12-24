# _*_ coding:utf-8 _*_
"""
Module Description:
Date:
Author: Yfh
"""
import logging

from tone import settings
from tone.core.utils.helper import CommResp

logger = logging.getLogger()


def get_path(request):
    resp = CommResp()
    path = request.GET.get('path')
    resp.data = f"http://{settings.TONE_STORAGE_HOST}:{settings.TONE_STORAGE_PROXY_PORT}{path}"
    return resp.json_resp()

# def get_path(request):
#     resp = CommResp()
#     path = request.GET.get('path')
#     job_id = request.GET.get('job_id')
#     download = request.GET.get('download')
#     if job_id:
#         provider = TestJob.objects.get_value(id=job_id).server_provider
#     else:
#         provider = 'aligroup'
#     oss_client = alg_oss if provider == 'aligroup' else aly_oss
#     try:
#         result_path = oss_client.get_sign_url(path)
#         resp.data = result_path
#     except Exception as err:
#         resp.msg = "获取oss文件失败：{}".format(err)
#     try:
#         download_file(path, download, oss_client)
#     except Exception as err:
#         logger.warning('update file content type failed! file name:{}, error:{}'.format(path, err))
#     return resp.json_resp()
#
#
# def download_file(path, download, oss_client):
#
#     if download == "1" or download == 1:
#         success = oss_client.update_file_content_type(path, content_type='application/octet-stream')
#         if not success:
#             logger.warning('update file content type failed! file name:{}'.format(path))
#     else:
#         if len(path.split('.')) < 2 or path.split('.')[-1] in OSSClient.READABLE_FILE_LIST:
#             success = oss_client.update_file_content_type(path)
#             if not success:
#                 logger.warning('update file content type failed! file name:{}'.format(path))
#         elif path.split('.')[-1] in ['html', 'htm']:
#             success = oss_client.update_file_content_type(path, 'text/html')
#             if not success:
#                 logger.warning('update file content type failed! file name:{}'.format(path))
