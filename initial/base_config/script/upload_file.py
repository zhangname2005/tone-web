# flake8: noqa

UPLOAD_FILE = """#!/bin/bash

#--------------------------------------------
# 该脚本用来上传准备阶段的执行日志。如 install log、prepare log 等
#--------------------------------------------

SOURCE_FILE=$1
SOURCE_FILE_NAME=$2
NEW_FILE_NAME=$3

TONE_STORAGE_HOST={tone_storage_host}
TONE_STORAGE_SFTP_PORT={tone_storage_sftp_port}
TONE_STORAGE_PROXY_PORT={tone_storage_proxy_port}
TONE_STORAGE_USER={tone_storage_user}
TONE_STORAGE_PASSWORD={tone_storage_password}
TONE_STORAGE_BUCKET=${{7:-results}}

function install_utils()
{{
    if command -v yum > /dev/null 2>&1; then
        yum install -y lftp
    elif command -v apt > /dev/null 2>&1; then
        apt update
        apt install -y lftp
    elif command -v apt-get > /dev/null 2>&1; then
        apt-get update
        apt-get install -y lftp
    else
        echo "Unsupported package manager." >&2
        exit 1
    fi
}}

function upload_file()
{{
    lftp -u ${{TONE_STORAGE_USER}},${{TONE_STORAGE_PASSWORD}} -e "set sftp:auto-confirm yes" sftp://${{TONE_STORAGE_HOST}}:${{TONE_STORAGE_SFTP_PORT}} <<EOF
    cd ${{TONE_STORAGE_BUCKET}}
    mkdir -p $TONE_JOB_ID
    cd $TONE_JOB_ID
    mput $SOURCE_FILE
    mv $SOURCE_FILE_NAME $NEW_FILE_NAME
    by
EOF
}}

install_utils
upload_file
"""
