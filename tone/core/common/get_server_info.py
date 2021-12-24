
# def do_get_full(info):
#     sn = info['sn']
#     command = "{}=SERVER_INFO_SCRIPT".format(constant.SCRIPT_FLAG)
#     success, result = do_exec(command=command, sn_list=[sn], sync='true')
#     if success:
#         try:
#             data = json.loads(result['JOBRESULT'])
#             info.update(data)
#         except Exception:
#             pass
#     return info
#
#
# def do_get_simple(info):
#     sn = info['sn']
#     command = "{}=SERVER_INFO_SCRIPT".format(constant.SCRIPT_FLAG)
#     success, result = do_exec(command=command, sn_list=[sn], args="-s", sync='true')
#     if success:
#         data = json.loads(result['JOBRESULT'])
#         info.update(data)
#     return info


def get_server_info_skyline(items, item_type='dns_ip', all_info=True):
    result = []
    if len(items) == 0:
        return result

    def get_result(request, n):
        result.append(n)

    # pool = threadpool.ThreadPool(10)
    return
    # return select_info_skyline(items, item_type)
    # if all_info:
    #     request = threadpool.makeRequests(do_get_full, servers, get_result)
    # else:
    #     request = threadpool.makeRequests(do_get_simple, servers, get_result)
    # [pool.putRequest(req) for req in request]
    # pool.wait()
    # return result


# def get_server_gcc(sn_list):
#     command = 'gcc -v', r'gcc version (\S+) \d+'
#     value = ''
#     success, result = do_exec(command=command, sn_list=sn_list, args="", sync='true')
#     if success:
#         target = re.search(r'gcc version (\S+) \d+', result.get('JOBRESULT', ''))
#         if target:
#             value = target.groups()[0]
#     return value
