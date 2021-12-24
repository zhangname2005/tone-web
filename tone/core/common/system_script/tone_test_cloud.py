TONE_TEST_CLOUD = """
#!/bin/bash

oss_bucket=t-one
oss_id=${ACCESS_ID}
oss_key=${ACCESS_KEY}
oss_host=oss-cn-beijing.aliyuncs.com
TONE_PATH=$1
TONE_BIN=/usr/local/bin/tone
TEST_SUITE=$2
TEST_CONF=$3
REPEAT=$4
OSS_RESULT_FOLDER=$5
TONE_RESULT_PATH=$TONE_PATH/result/$TEST_SUITE/$TEST_CONF
TONE_RESULT_PATH_LEN=$((${#TONE_RESULT_PATH}+1))
CONTENT_TYPE=--meta=Content-Type:text/plain
OSS_COMMON_ARGS="-i $oss_id -k $oss_key -e $oss_host -f $CONTENT_TYPE"
LOG=/tmp/tone_${TEST_SUITE}_${TEST_CONF}.log
ALL_LOG=/tmp/tone.log
remote_ssh="ssh -o StrictHostKeyChecking=no"
SERVICE_HOSTS=${SERVICE_HOSTS:-""}
rm -Rf $LOG > /dev/null 2>&1
rm -Rf $ALL_LOG > /dev/null 2>&1
date > $LOG


if [ ! -d $TONE_PATH ];then
  echo "$TONE_PATH not a directory"
  exit 1
fi

if [ ! -x "$TONE_BIN" ];then
  echo "$TONE_BIN not found"
  exit 1
fi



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


prepare_suite(){
  #install suite
  echo -e "\n##CMD: tone fetch $TEST_SUITE && tone install $TEST_SUITE && tone list $TEST_SUITE" >> $LOG
  cd $TONE_PATH
  tone fetch $TEST_SUITE >> $LOG 2>&1
  tone install $TEST_SUITE >> $LOG 2>&1
  tone list $TEST_SUITE >> $LOG 2>&1
  if [ $? -ne 0 ];then
    echo "tone install $TEST_SUITE error"
    upload_file $LOG tone.log $OSS_RESULT_FOLDER no_echo
    exit 1
  fi
}


function upload_file(){
    file=$1
    new_file=$2
    folder=$3
    echo_sw=$4
    if [[ ! -e $file ]];then
        return
    fi
    if [ "$new_file" == "" ];then
        file_name=$(date +%s)"_$1"
    else
        file_name=$new_file
    fi
    if [[ -z $oss_host ]];then
        return
    fi

    if [ "$folder" == "" ];then
        echo ossutil $OSS_COMMON_ARGS cp $file oss://$oss_bucket/${TONE_JOB_ID}/$file_name --retry-times 5 >> $ALL_LOG
        ossutil $OSS_COMMON_ARGS cp $file oss://$oss_bucket/${TONE_JOB_ID}/$file_name --retry-times 5 >> $ALL_LOG 2>&1
    else
        echo ossutil $OSS_COMMON_ARGS cp $file oss://$oss_bucket/${TONE_JOB_ID}/$file_name --retry-times 5 >> $ALL_LOG
        ossutil $OSS_COMMON_ARGS cp $file oss://$oss_bucket/${TONE_JOB_ID}/$folder/$file_name --retry-times 5 
        >> $ALL_LOG 2>&1
    fi

    if [[ $? != "0" ]];then
        return
    fi

    if [ "$folder" == "" ];then
        oss_url="$oss_host/${TONE_JOB_ID}/$file_name"
    else
        oss_url="http://$oss_host/${TONE_JOB_ID}/$folder/$file_name"
    fi
    if [ "$echo_sw" == "" ];then
        echo $oss_url
    fi
}


function upload_dir(){
    dir=$1
    if [[ -z $dir ]];then
        echo "upload dir not exists"
        exit 2
    fi

    echo ossutil $OSS_COMMON_ARGS cp -r $dir oss://$oss_bucket/${TONE_JOB_ID}/$OSS_RESULT_FOLDER >> $ALL_LOG
    ossutil $OSS_COMMON_ARGS cp -r $dir oss://$oss_bucket/${TONE_JOB_ID}/$OSS_RESULT_FOLDER >> $ALL_LOG 2>&1
    if [[ $? != "0" ]];then
        echo "upload result to oss error"
        exit 2
    fi
    oss_url="http://$oss_host/${TONE_JOB_ID}/$OSS_RESULT_FOLDER/"
    echo $oss_url >> $LOG
    echo $oss_url
}


list_file(){
    for i in `ls $1`
    do
      son="$1/$i"
      if [ -d $son ] && [ $son != "." ] && [ $son != ".." ];then
        list_file $son
      else
        echo ${son:$TONE_RESULT_PATH_LEN} >> $LOG
        echo ${son:$TONE_RESULT_PATH_LEN}
      fi
    done
}

check_ossutil

if [ -z ${CLUSTER_SERVERS+x} ];then
    echo "##standalone test .." >> $LOG
    prepare_suite $TONE_PATH $TEST_SUITE
else
    echo "##cluster test, prepare suite for all cluster servers: $CLUSTER_SERVERS" >> $LOG
    for ip in $CLUSTER_SERVERS
    do
    if [[ "$SERVICE_HOSTS" == *"$ip"* ]]; then
        echo "## service host: $ip skip.."
    else
        echo "##tone install $TEST_SUITE on $ip" >> $LOG
        $remote_ssh root@$ip "cd $TONE_PATH && tone fetch $TEST_SUITE && 
        tone install $TEST_SUITE && tone list $TEST_SUITE" >> $LOG 2>&1
        if [ $? -ne 0 ];then
        echo "tone install $TEST_SUITE error on $ip"
        upload_file $LOG tone.log $OSS_RESULT_FOLDER no_echo
        exit 1
        fi
        fi
    done
fi


for i in `seq $REPEAT`
do
    echo -e "\n##CMD: tone run $TEST_SUITE:$TEST_CONF, repeat:$i" >> $LOG
    $TONE_BIN run $TEST_SUITE:$TEST_CONF >> $LOG 2>&1
done
run_ret=$?


if [ $run_ret -ne 0 ];then
  echo "tone run $TEST_SUITE:$TEST_CONF failed"
  upload_file $LOG tone.log $OSS_RESULT_FOLDER no_echo
  exit 1
fi
sleep 5
sync


if [ -f "/tmp/prepare_tone.log" ];then
  echo "#####################################################
###################tone prepare log###################
#####################################################" > $ALL_LOG
  echo "" >> $ALL_LOG
  cat /tmp/prepare_tone.log >> $ALL_LOG
  upload_file /tmp/prepare_tone.log prepare_tone.log $OSS_RESULT_FOLDER no_echo
fi
if [ -f "$LOG" ];then
  echo "" >> $ALL_LOG
  echo "#####################################################
###################tone install && run################
#####################################################" >> $ALL_LOG
  echo "" >> $ALL_LOG
  cat $LOG >> $ALL_LOG
  upload_file $LOG tone_run.log $OSS_RESULT_FOLDER no_echo
fi
upload_dir $TONE_RESULT_PATH
if [ -f "$ALL_LOG" ];then
  echo list_file $TONE_RESULT_PATH >> $ALL_LOG
  echo upload_file $ALL_LOG tone.log $OSS_RESULT_FOLDER >> $ALL_LOG
  upload_file $ALL_LOG tone.log $OSS_RESULT_FOLDER no_echo
fi

list_file $TONE_RESULT_PATH"""
