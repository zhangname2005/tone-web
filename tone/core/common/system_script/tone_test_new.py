TONE_TEST_NEW = """
#!/bin/bash
umask 0022
echo $PATH | grep -q '/usr/local/bin' || export PATH=/usr/local/bin:$PATH
script_path=$(readlink -f `dirname $0`)
TONE_BIN=/usr/local/bin/tone
TONE_PATH=$1
TEST_SUITE=$2
TEST_CONF=$3
REPEAT=$4
RESULT_FOLDER=$5
TONE_RESULT_PATH=$TONE_PATH/result/$TEST_SUITE/$TEST_CONF
TONE_RESULT_PATH_LEN=$((${#TONE_RESULT_PATH}+1))
CONTENT_TYPE=--meta=Content-Type:text/plain
oss_bucket=sam-autotest
oss_id=${ACCESS_ID}
oss_key=${ACCESS_KEY}
oss_host=oss-cn-hangzhou-zmf.aliyuncs.com
OSS_COMMON_ARGS="-i $oss_id -k $oss_key -e $oss_host -f"
if [[ $TONE_OSS_PROXY == 1 ]];then
    OSS_COMMON_ARGS="$OSS_COMMON_ARGS --proxy-host=http://100.81.240.46:3128"
fi
LOG=/tmp/tone_${TEST_SUITE}_${TEST_CONF}.log
ALL_LOG=/tmp/tone.log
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

check_ossutil () {
    local arch=$(uname -m)

    if [ $arch = x86_64 ]; then
        echo which ossutil64 >> $LOG
        which ossutil64 >> $LOG
        if [[ $? != "0" ]];then
            install_ossutil ossutil64
        else
            ossutil=ossutil64
        fi
    elif [ $arch = aarch64 ]; then
        echo which ossutilarm64 >> $LOG
        which ossutilarm64 >> $LOG
        if [[ $? != "0" ]];then
            install_ossutil ossutilarm64
        else
            ossutil=ossutilarm64
        fi
    else
        echo which ossutil >> $LOG
        which ossutil >> $LOG
        if [[ $? != "0" ]];then
            install_ossutil ossutil
        else
            ossutil=ossutil
        fi
    fi
}

log_cmd()
{
local cmd="$@"
[ -z "$logfile" ] && logfile="/tmp/$(basename $0 | cut -d. -f1).log"
[ -f "$logfile" ] || touch $logfile
{
echo "[$(date '+%F %T')] $cmd"
$cmd
} >> $logfile 2>&1
}

install_ossutil()
{
ossutil=$1
# try install ossutil from yum repo
log_cmd which $ossutil || log_cmd yum -y install -b current $ossutil
log_cmd which $ossutil && return 0
# try to install pre-downloaded ossutil if yum install failed
ossutil_dir=$(readlink -f `dirname $0`/../../ossutil)
cp $ossutil_dir/$ossutil /usr/local/bin || return 1
chmod +x /usr/local/bin/$ossutil
log_cmd which $ossutil && return 0
echo "Failed to install $ossutil"
return 1
}

prepare_suite(){
  echo -e "\n##CMD: tone fetch $TEST_SUITE && tone install $TEST_SUITE && tone list $TEST_SUITE" >> $LOG
  cd $TONE_PATH
  tone fetch $TEST_SUITE >> $LOG 2>&1
  tone install $TEST_SUITE >> $LOG 2>&1
  tone list $TEST_SUITE >> $LOG 2>&1
  if [ $? -ne 0 ];then
    echo "tone install $TEST_SUITE error"
    upload_file $LOG tone.log $RESULT_FOLDER no_echo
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
   if [ "$folder" == "" ];then
        if [ -n "$ossutil" ]; then
            echo $ossutil $OSS_COMMON_ARGS cp $file oss://$oss_bucket/${TONE_JOB_ID}/$file_name --retry-times 5 >> $LOG
            $ossutil $OSS_COMMON_ARGS cp $file oss://$oss_bucket/${TONE_JOB_ID}/$file_name --retry-times 5 >> $LOG 2>&1
        else
            echo "not have \$ossutil command!" && exit 2
        fi
    else
        if [ -n "$ossutil" ]; then
            echo $ossutil $OSS_COMMON_ARGS cp $file oss://$oss_bucket/${TONE_JOB_ID}/$folder/$file_name --retry-times 5
             >> $LOG
            $ossutil $OSS_COMMON_ARGS cp $file oss://$oss_bucket/${TONE_JOB_ID}/$folder/$file_name --retry-times 5 
            >> $LOG 2>&1
        else
            echo "not have \$ossutil command!" && exit 2
        fi
    fi
    if [[ $? != "0" ]];then
        return
    fi
    if [ "$folder" == "" ];then
        oss_url="http://$oss_host/${TONE_JOB_ID}/$file_name"
    else
        oss_url="http://$oss_host/${TONE_JOB_ID}/$folder/$file_name"
    fi
    if [ "$echo_sw" == "" ];then
        echo $oss_url
    fi
     echo $oss_url >> $LOG
}

function upload_dir(){
    dir=$1
    dir_name=$RESULT_FOLDER
    if [[ -z $dir ]];then
        echo "upload dir not exists"
        exit 2
    fi
    if [ -n "$ossutil" ]; then
        echo $ossutil $OSS_COMMON_ARGS cp -r $dir oss://$oss_bucket/${TONE_JOB_ID}/$dir_name --retry-times 5 >> $LOG
        $ossutil $OSS_COMMON_ARGS cp -r $dir oss://$oss_bucket/${TONE_JOB_ID}/$dir_name --retry-times 5 >> $LOG 2>&1
    else
        echo "not have \$ossutil command!" && exit 2
    fi
    if [[ $? != "0" ]];then
        echo "upload result to oss error"
        exit 2
    fi
    oss_url="http://$oss_host/${TONE_JOB_ID}/$dir_name/"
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
        echo -e "list file for $1 is:\n" >> $LOG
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
        echo "##tone install $TEST_SUITE on $ip" >> $LOG
        ssh -o StrictHostKeyChecking=no $ip "cd $TONE_PATH && tone fetch $TEST_SUITE && 
        tone install $TEST_SUITE && tone list $TEST_SUITE" >> $LOG 2>&1
        if [ $? -ne 0 ];then
          echo "tone install $TEST_SUITE error on $ip"
          upload_file $LOG tone.log $RESULT_FOLDER no_echo
          exit 1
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
  upload_file $LOG tone.log $RESULT_FOLDER no_echo
  exit 1
fi

sleep 5
sync

if [ -f "/tmp/tone_prepare.log" ];then
  echo "###################tone prepare log###################" > $ALL_LOG
  echo "" >> $ALL_LOG
  cat /tmp/tone_prepare.log >> $ALL_LOG
  upload_file /tmp/tone_prepare.log tone_prepare.log $RESULT_FOLDER no_echo
fi

if [ -f "$LOG" ];then
  echo "" >> $ALL_LOG
  echo "###################tone install && run################" >> $ALL_LOG
  echo "" >> $ALL_LOG
  cat $LOG >> $ALL_LOG
  upload_file $LOG tone_run.log $RESULT_FOLDER no_echo
fi

upload_dir $TONE_RESULT_PATH

if [ -f "$ALL_LOG" ];then
  echo list_file $TONE_RESULT_PATH >> $ALL_LOG
  echo upload_file $ALL_LOG tone.log $OSS_RESULT_FOLDER >> $ALL_LOG
  upload_file $ALL_LOG tone.log $RESULT_FOLDER no_echo
fi
list_file $TONE_RESULT_PATH
"""
