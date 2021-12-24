from tone.settings import cp

# ALG_OSS_ACCESS_KEY = cp.get('oss_access_key')
# ALG_OSS_ACCESS_SECRET = cp.get('oss_secret_key')
# ALG_OSS_BUCKET = cp.get('oss_bucket')
# ALG_OSS_ENDPOINT = cp.get('oss_endpoint')
#
# ALY_OSS_ACCESS_KEY = cp.get('oss_access_key')
# ALY_OSS_ACCESS_SECRET = cp.get('oss_secret_key')
# ALY_OSS_BUCKET = cp.get('oss_bucket')
# ALY_OSS_ENDPOINT = cp.get('oss_endpoint')

TONE_STORAGE_HOST = cp.get('tone_storage_host')
TONE_STORAGE_PROXY_PORT = cp.get('tone_storage_proxy_port')
TONE_STORAGE_SFTP_PORT = cp.getint('tone_storage_sftp_port')
TONE_STORAGE_BUCKET = cp.get('tone_storage_bucket')
TONE_STORAGE_USER = cp.get('tone_storage_user')
TONE_STORAGE_PASSWORD = cp.get('tone_storage_password')
