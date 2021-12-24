TONE_PREPARE_NEW = """
#!/bin/bash

if [ $# -lt 1 ];then
  echo "usage:$0 INSTALL_PATH"
  exit 1
fi

tone_install=$1
provider=$2
logfile=/tmp/prepare_tone.log
tone_branch=${TONE_DEBUG_BRANCH:-master}

if [[ -n $2 ]];then
    if [[ "$2" == "aliyun" ]];then
        git_account=ali_containeros:Test\(12\)
        tone_git_url=http://$git_account@codeup.aliyun.com/5f4e0dfe6207a1a8b17fa7cf/ali_containeros/tone.git
    tone_matrix_git_url=http://$git_account@codeup.aliyun.com/5f4e0dfe6207a1a8b17fa7cf/ali_containeros/tone-matrix.git
    else
        git_account=ktester:Test\(12\)
        tone_git_url=http://$git_account@gitlab-sp.alibaba-inc.com/os-quality/tone.git
        tone_matrix_git_url=http://$git_account@gitlab-sp.alibaba-inc.com/os-quality/tone-matrix.git
    fi
else
    git_account=ktester:Test\(12\)
    tone_git_url=http://$git_account@gitlab-sp.alibaba-inc.com/os-quality/tone.git
    tone_matrix_git_url=http://$git_account@gitlab-sp.alibaba-inc.com/os-quality/tone-matrix.git
fi
rm -rf $logfile && date > $logfile


# record the command and result to logfile
run_cmd()
{
    cmd="$@"
    {
        echo -e "\n##CMD: $cmd"
        $cmd
    } >> $logfile 2>&1
}

clone_tone()
{
  ret=1
  # try 5 times
  for ((i=0; i<5; ++i)); do
    rm -Rf $tone_install
    run_cmd git clone --single-branch --branch $tone_branch $tone_git_url $tone_install
    run_cmd git clone --single-branch --branch $tone_branch $tone_matrix_git_url $tone_install/matrics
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
  run_cmd yum install -y git make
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
}


pre_cleanup()
{
  # remove authconfig which conflicts with lkp installation
  yum -y erase authconfig &> /dev/null
  # install vmcore-collect
  run_cmd "yum -y install -b current vmcore-collect"
}

pre_cleanup
prepare
echo 'prepare done'
"""