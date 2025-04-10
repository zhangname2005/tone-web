# flake8: noqa

PREPARE_DEBIAN = """#!/bin/bash

#--------------------------------------------
# 该脚本用来 clone tone 仓库代码、安装 tone 及其依赖（针对Debian系统）
# 使用场景：运行测试用例之前的准备步骤
# 主要操作是：
#   1.安装依赖
#   2.clone tone
#   3.安装 tone
#--------------------------------------------

if [ $# -lt 1 ];then
  echo "usage:$0 INSTALL_PATH"
  exit 1
fi

# Note that the default location to run tests is "/tmp/tone". The loaction will
# be changed if variable TONE_PATH is set by user (e.g. TONE_PATH="/opt/tone"),
# which is pretty helpful if dir "/tmp" doesn't have enough space.
tone_install=${TONE_PATH:-"$1"}
provider=$2
logfile=/tmp/prepare_tone.log
tone_branch=${TONE_DEBUG_BRANCH:-master}
tone_git_url_default=https://gitee.com/anolis/tone-cli
tone_git_url=${TONE_CLI_GIT_URL:-"$tone_git_url_default"}

rm -rf $logfile && date > $logfile


# record the command and result to logfile
run_cmd()
{
    cmd="$@"
    {
        echo -e "
##CMD: $cmd"
        $cmd
    } >> $logfile 2>&1
}

clone_tone()
{
  ret=1
  # try 5 times
  for i in $(seq 1 5); do
    rm -Rf $tone_install
    run_cmd git clone --single-branch --branch $tone_branch $tone_git_url $tone_install
    if [ $? -ne 0 ]; then
      echo git clone fail >> $logfile
      sleep 5
      continue
    else
      ret=0
      break
    fi
  done

  return $ret
}


prepare()
{
  #clone tone
  run_cmd apt-get update
  run_cmd apt-get install -y git make
  run_cmd apt-get install -y python-dev python-pip python3-dev python3-pip
  clone_tone $tone_install
  if [ $? -ne 0 ]; then
    echo "clone tone from $tone_git_url failed."
    exit 1
  fi

  # tone make install
  run_cmd cd $tone_install
  run_cmd rm -f /usr/local/bin/tone
  run_cmd "make install"
  if [ $? -ne 0 ];then
    echo "tone make install error"
    exit 1
  fi

  sudo ln -fs /bin/bash /bin/sh
}


#pre_cleanup()
#{
  # remove authconfig which conflicts with lkp installation
  # yum -y erase authconfig &> /dev/null
  # install vmcore-collect
  # run_cmd "yum -y install -b current vmcore-collect"
#}

#pre_cleanup
prepare
echo 'prepare done'

"""
