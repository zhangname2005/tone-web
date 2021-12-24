TONE_UPLOAD_NEW = """

#!/bin/bash

function upload_file(){
    file=$1
    new_file=$2
    folder=$3
    echo_sw=$4
    #file_name=$(date +%s)"_$1"
    if [[ ! -e $file ]];then
        return
    fi
    if [ "$new_file" == "" ];then
        file_name=$(date +%s)"_$1"
    else
        file_name=$new_file
    fi
    oss_id="${ACCESS_ID}"
    oss_key="${ACCESS_KEY}"
    for i in oss-cn-hangzhou-zmf.aliyuncs.com oss-cn-hangzhou-am101.aliyuncs.com;do
        if nc -w 2 -i 1 $i 80 >/dev/null 2>&1 || nc -w 2 -i 1 $i 80 2>&1|grep -q "Idle timeout expired";then
            oss_host=$i
            break
        fi
    done
    if [[ -z $oss_host ]];then
        return
    fi

    if [ "$folder" == "" ];then
        osscmd --id=$oss_id --key=$oss_key --host=$oss_host upload $file oss://sam-autotest/$file_name  >/dev/null 2>&1
    else
        osscmd --id=$oss_id --key=$oss_key --host=$oss_host upload $file oss://sam-autotest/$folder/$file_name  
        >/dev/null 2>&1
    fi

    if [[ $? != "0" ]];then
        return
    fi

    if [ "$folder" == "" ];then
        oss_url="http://sam-autotest.oss-cn-hangzhou-zmf.aliyuncs.com/$file_name"
    else
        oss_url="http://sam-autotest.oss-cn-hangzhou-zmf.aliyuncs.com/$folder/$file_name"
    fi
    if [ "$echo_sw" == "" ];then
        echo $oss_url
    fi
}

ALL_LOG="/tmp/lkp.log"
LOG="/tmp/$1_$2.error.log"
LOG2="/tmp/$2.error.log"
RESULT_FOLDER=$3

if [ -f "/tmp/papare_lkp.log" ];then
  echo "#####################################################
###################lkp prepare log###################
#####################################################" > $ALL_LOG
  echo "
" >> $ALL_LOG
  cat /tmp/papare_lkp.log >> $ALL_LOG
  upload_file /tmp/papare_lkp.log lkp_papare.log $RESULT_FOLDER no_echo
fi
if [ -f "$LOG" ];then
  echo "#####################################################
###################lkp running log###################
#####################################################" >> $ALL_LOG
  echo "
" >> $ALL_LOG
  cat $LOG >> $ALL_LOG
  upload_file $LOG lkp_run.log $RESULT_FOLDER no_echo
fi
if [ -f "$LOG2" ];then
  echo "#####################################################
###################lkp running log###################
#####################################################" >> $ALL_LOG
  echo "
" >> $ALL_LOG
  cat $LOG2 >> $ALL_LOG
  upload_file $LOG2 lkp_run.log $RESULT_FOLDER no_echo
fi
if [ -f "$ALL_LOG" ];then
  upload_file $ALL_LOG lkp.log $RESULT_FOLDER no_echo
fi
"""
