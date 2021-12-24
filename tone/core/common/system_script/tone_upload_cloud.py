TONE_UPLOAD_CLOUD = """
#!/bin/bash


TEST_SUITE=$1
TEST_CONF=$2
RESULT_FOLDER=$3
LOG=/tmp/tone_${TEST_SUITE}_${TEST_CONF}.log
ALL_LOG=/tmp/tone.log
oss_bucket=t-one
oss_id=${ACCESS_ID}
oss_key=${ACCESS_KEY}
oss_host=oss-cn-beijing.aliyuncs.com
CONTENT_TYPE=--meta=Content-Type:text/plain
OSS_COMMON_ARGS="-i $oss_id -k $oss_key -e $oss_host -f $CONTENT_TYPE"


check_ossutil()
{
  echo $PATH | grep -q '/usr/local/bin' || \
  export PATH=/usr/local/bin:$PATH

  # try install ossutil from yum repo
  type ossutil &>/dev/null || wget -O ossutil http://gosspublic.alicdn.com/ossutil/1.6.5/ossutil64 >/dev/null 2>&1
  [ -f ossutil ] && cp ossutil /usr/local/bin/ && chmod 755 /usr/local/bin/ossutil
  type ossutil &>/dev/null && return 0
  echo "Failed to install ossutil"
  return 1
}


function upload_file(){
    file=$1
    new_file=$2
    folder=$3

    if [[ ! -e $file ]];then
        return
    fi

    if [ "$folder" == "" ];then
        echo ossutil $OSS_COMMON_ARGS cp $file oss://$oss_bucket/${TONE_JOB_ID}/$file_name --retry-times 5 >> $ALL_LOG
        ossutil $OSS_COMMON_ARGS cp $file oss://$oss_bucket/${TONE_JOB_ID}/$file_name --retry-times 5 >> $ALL_LOG 2>&1
    else
        echo ossutil $OSS_COMMON_ARGS cp $file oss://$oss_bucket/${TONE_JOB_ID}/$folder/$file_name --retry-times 5 
        >> $ALL_LOG
        ossutil $OSS_COMMON_ARGS cp $file oss://$oss_bucket/${TONE_JOB_ID}/$folder/$file_name --retry-times 5 
        >> $ALL_LOG 2>&1
    fi
}

check_ossutil

if [ -f "/tmp/prepare_tone.log" ];then
  echo "#####################################################
###################tone prepare log###################
#####################################################" > $ALL_LOG
  echo "
" >> $ALL_LOG
  cat /tmp/prepare_tone.log >> $ALL_LOG
  upload_file /tmp/prepare_tone.log tone_prepare.log $RESULT_FOLDER no_echo
fi

if [ -f "$LOG" ];then
  echo "#####################################################
###################tone running log###################
#####################################################" >> $ALL_LOG
  echo "
" >> $ALL_LOG
  cat $LOG >> $ALL_LOG
  echo upload_file $LOG tone_run.log $RESULT_FOLDER >> $ALL_LOG
  upload_file $LOG tone_run.log $RESULT_FOLDER
fi

if [ -f "$ALL_LOG" ];then
  echo upload_file $ALL_LOG tone.log $RESULT_FOLDER >> $ALL_LOG
  upload_file $ALL_LOG tone.log $RESULT_FOLDER
fi
"""
