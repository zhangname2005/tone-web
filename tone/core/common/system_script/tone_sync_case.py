TONE_SYNC_CASE = """
username=ali_containeros
password=Test\(12\)
git_branch=master
work_dir=/tmp/tone_work_dir
tone_file=/usr/local/bin/tone
log=/tmp/sync_case.log
clone_retries=3
gitlab_list="gitlab-sp gitlab-sc gitlab"

clone_code(){
  ret=1
  for ((i=0; i<$clone_retries; ++i)); do
    flag='false'
    for item in $(echo $gitlab_list)
    do
        git clone http://$username:$password@${item}.codeup.aliyun.com/os-quality/$1.git --branch 
        $git_branch $2 > $log 2>&1
        if [ $? -ne 0 ]; then
            sleep 3
            continue
        else
            ret=0
            flag='true'
            break
        fi
    done
    [ "$flag" == 'true' ] && break
  done
  return $ret
}


rm -Rf $work_dir && rm -Rf $tone_file

clone_code "tone" $work_dir/tone
if [ $? -ne 0 ];then
    echo "git clone tone error"
    exit 1
fi

clone_code "tone-matrix" $work_dir/tone/matrics
if [ $? -ne 0 ];then
    echo "git clone tone-matrix error"
    exit 1
fi

cd $work_dir/tone && make install > $log 2>&1
if [ $? -ne 0 ];then
    echo "tone make install error"
    exit 1
fi

tone_list_output=$(tone list)

suite_list=(${tone_list_output// / })
for(( i=0;i<${#suite_list[@]};i++))
do
    if [ $(($i%2)) == 0 ] ; then
       echo suite:${suite_list[$i]}
       case_info=`tone list ${suite_list[$i]}`
    else
       echo type:${suite_list[$i]}
       echo "$case_info"
       echo "-------------------------------"
    fi
done
"""