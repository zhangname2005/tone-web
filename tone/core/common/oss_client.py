# # -*- coding: utf-8 -*-
# import oss2
# from django.conf import settings
# from oss2.exceptions import NoSuchKey
#
#
# class OSSClient(object):
#     LINK_VALID_TIME = 7200
#     READABLE_FILE_LIST = ['log', 'json', 'txt', 'text', 'sh', 'yaml', 'time', 'output', 'task', 'fs', 'cvs']
#
#     def __init__(self,
#                  access_id=settings.ALG_OSS_ACCESS_KEY,
#                  access_key=settings.ALG_OSS_ACCESS_SECRET,
#                  bucket_name=settings.ALG_OSS_BUCKET,
#                  endpoint=settings.ALG_OSS_ENDPOINT):
#         self.access_id = access_id
#         self.access_key = access_key
#         self.endpoint = endpoint
#         self.bucket_name = bucket_name
#         auth = oss2.Auth(self.access_id, self.access_key)
#         self.bucket = oss2.Bucket(auth, self.endpoint, self.bucket_name)
#
#     def file_exists(self, file_name):
#         return self.bucket.object_exists(file_name)
#
#     def put_file(self, file_name):
#         with open(file_name, 'rb') as file_handle:
#             return self.bucket.put_object(file_name, file_handle)
#
#     def put_object_from_file(self, object_name, local_file):
#         return self.bucket.put_object_from_file(object_name, local_file)
#
#     def put_object_from_bytes(self, object_name, file_bytes):
#         return self.bucket.put_object(object_name, file_bytes)
#
#     def get_object(self, object_name, params=None):
#         try:
#             return self.bucket.get_object(object_name, params=params)
#         except NoSuchKey:
#             return None
#
#     def get_object_to_file(self, object_name, local_file):
#         try:
#             return self.bucket.get_object_to_file(object_name, local_file)
#         except NoSuchKey:
#             return None
#
#     def get_sign_url(self, object_name, expires=7200):
#         object_name = object_name.strip('/')
#         if self.bucket.object_exists(object_name):
#             sign_url = self.bucket.sign_url('GET', object_name, expires)
#             if isinstance(sign_url, str):
#                 sign_url = sign_url.replace('http://', 'https://')
#                 sign_url = sign_url.replace('%2F', '/')
#             return sign_url
#         else:
#             raise RuntimeError('object:%s not exist in oss bucket:%s' % (object_name, self.bucket))
#
#     def update_file_content_type(self, object_name, content_type='text/plain'):
#         object_name = object_name.strip('/')
#         result = self.bucket.update_object_meta(object_name, {'Content-Type': content_type})
#         return result.status == 200
#
#     def get_file_content_type(self, file):
#         file_headers = self.bucket.head_object(file)
#         return file_headers.headers.get('Content-Type')
#
#
# alg_oss = OSSClient(access_id=settings.ALY_OSS_ACCESS_KEY, access_key=settings.ALY_OSS_ACCESS_SECRET,
#                     bucket_name=settings.ALY_OSS_BUCKET, endpoint=settings.ALY_OSS_ENDPOINT)
# aly_oss = OSSClient(access_id=settings.ALY_OSS_ACCESS_KEY, access_key=settings.ALY_OSS_ACCESS_SECRET,
#                     bucket_name=settings.ALY_OSS_BUCKET, endpoint=settings.ALY_OSS_ENDPOINT)
