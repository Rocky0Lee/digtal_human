from enum import Enum


class ResultCode(Enum):
    """返回状态码枚举"""
    SUCCESS = 200
    BAD_REQUEST = 400
    NOT_FOUND = 404
    INTERNAL_ERROR = 500


class ResultMessage(Enum):
    """返回消息枚举"""

    # 200 成功消息
    SUCCESS_UPLOAD = "上传成功"
    SUCCESS_QUERY = "查询成功"
    SUCCESS_DELETE = "删除成功"
    SUCCESS_MODIFY = "修改成功"
    SUCCESS_INSERT = "新增成功"

    # 400 参数错误消息
    MISSING_TYPE = "缺少 type 参数"
    MISSING_FILE = "缺少 file_content 文件"
    UNSUPPORTED_FILE_TYPE = "不支持的文件类型: {}"
    INVALID_JSON_FORMAT = "JSON 文件格式错误"
    NO_VALID_DATA = "文件中没有有效的问答对数据"
    MISSING_IDS = "缺少 ids 参数"
    IDS_MUST_BE_NON_EMPTY_ARRAY = "ids 必须是非空数组"
    MISSING_ID = "缺少 id 参数"
    AT_LEAST_QUESTION_OR_ANSWER = "至少需要提供 question 或 answer"
    MISSING_BODY = "请求体不能为空"
    MISSING_QUESTION = "缺少 question 参数"
    MISSING_ANSWER = "缺少 answer 参数"
    MISSING_KEYWORD = "缺少 keyword 参数"

    # 404 未找到消息
    RECORD_NOT_FOUND_OR_DELETED = "记录不存在或已删除"
    RECORD_NOT_FOUND = "记录不存在"

    # 500 服务器错误消息
    SERVER_ERROR = "服务器错误: {}"

    @classmethod
    def format(cls, enum_member, *args):
        """格式化消息，支持 {} 占位符"""
        return enum_member.value.format(*args) if args else enum_member.value


# 状态码与消息的映射
CODE_MESSAGE_MAP = {
    ResultCode.SUCCESS: {
        "upload": ResultMessage.SUCCESS_UPLOAD,
        "query": ResultMessage.SUCCESS_QUERY,
        "delete": ResultMessage.SUCCESS_DELETE,
        "modify": ResultMessage.SUCCESS_MODIFY,
        "insert": ResultMessage.SUCCESS_INSERT,
    },
    ResultCode.BAD_REQUEST: {
        "missing_type": ResultMessage.MISSING_TYPE,
        "missing_file": ResultMessage.MISSING_FILE,
        "unsupported_file_type": ResultMessage.UNSUPPORTED_FILE_TYPE,
        "invalid_json": ResultMessage.INVALID_JSON_FORMAT,
        "no_valid_data": ResultMessage.NO_VALID_DATA,
        "missing_ids": ResultMessage.MISSING_IDS,
        "ids_non_empty_array": ResultMessage.IDS_MUST_BE_NON_EMPTY_ARRAY,
        "missing_id": ResultMessage.MISSING_ID,
        "at_least_question_or_answer": ResultMessage.AT_LEAST_QUESTION_OR_ANSWER,
        "missing_body": ResultMessage.MISSING_BODY,
        "missing_question": ResultMessage.MISSING_QUESTION,
        "missing_answer": ResultMessage.MISSING_ANSWER,
        "missing_keyword": ResultMessage.MISSING_KEYWORD,
    },
    ResultCode.NOT_FOUND: {
        "record_not_found_or_deleted": ResultMessage.RECORD_NOT_FOUND_OR_DELETED,
        "record_not_found": ResultMessage.RECORD_NOT_FOUND,
    },
    ResultCode.INTERNAL_ERROR: {
        "server_error": ResultMessage.SERVER_ERROR,
    },
}
