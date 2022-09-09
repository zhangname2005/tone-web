import re
import shlex

from tone.core.common.expection_handler.custom_error import JobTestException
from tone.core.common.expection_handler.error_code import ErrorCode


def seplit_comma(value):
    """
    处理逗号分割的变量
    """
    env_infos = list()
    result = value.split(',')
    temp = list()
    for index in range(len(result)):
        if index == 0:
            continue
        if "=" in result[index]:
            if temp or result[index].endswith('"') or result[index].endswith("'"):
                if not temp:
                    env_infos.append(result[index - 1])
                    continue
                temp.append(result[index - 1])
                temp.append(result[index])
                result[index] = ','.join(temp)
                temp = list()
            else:
                env_infos.append(result[index - 1])
        else:
            temp.append(result[index - 1])
    env_infos.append(result[len(result) - 1])
    return env_infos


def list_shlex_data(shlex_data, list_shlex_data, env_data_list):
    if shlex_data.count('=') == 1:
        env_data_list.append(shlex_data)
    else:
        list_shlex_data.extend(seplit_comma(shlex_data))


def pack_env_infos(data):
    """
    组装env_info
    """
    list_shlex_data_list = []
    if not data:
        return dict()
    env_data = dict()
    env_data_list = []
    try:
        shlex_data_list = shlex.split(data)
        for shlex_data in shlex_data_list:
            list_shlex_data(shlex_data, list_shlex_data_list, env_data_list)
        env_data_list.extend(list_shlex_data_list)
        for env_data_l in env_data_list:
            item = env_data_l.split('=', 1)
            if ' ' in item[1] and "'" not in item[1]:
                env_data[item[0]] = "'" + item[1] + "'"
            elif ' ' in item[1] and '"' not in item[1]:
                env_data[item[0]] = '"' + item[1] + '"'
            else:
                env_data[item[0]] = item[1]
    except Exception:
         raise JobTestException(ErrorCode.GLOBAL_VARIABLES_ERROR)
    return env_data
