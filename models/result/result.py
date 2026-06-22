from typing import Any, Optional

from models.result.result_enum import ResultCode, ResultMessage


class Result:
    """统一返回结果类"""

    def __init__(
        self,
        code: ResultCode,
        message: ResultMessage,
        message_args: tuple = (),
        data: Optional[Any] = None,
        http_status: Optional[int] = None,
    ):
        """
        code: ResultCode 枚举成员
         message: ResultMessage 枚举成员
         message_args: 消息格式化参数（用于带 {} 占位符的消息）
        data: 返回的数据
        http_status: HTTP 状态码，默认与 code.value 一致
        """
        self.code = code.value
        self.message = ResultMessage.format(message, *message_args)
        self.data = data
        self.http_status = http_status or code.value

    def to_dict(self) -> dict:
        """转为字典"""
        result = {"code": self.code, "message": self.message}
        if self.data is not None:
            result["data"] = self.data
        return result

    def to_response(self):
        """转为 Flask JSON 响应元组 (response_body, http_status)"""
        from flask import jsonify

        return jsonify(self.to_dict()), self.http_status

    # ---------- 快捷工厂方法 ----------

    @classmethod
    def success(cls, message: ResultMessage = ResultMessage.SUCCESS_QUERY, data: Any = None):
        """200 成功"""
        return cls(ResultCode.SUCCESS, message, data=data)

    @classmethod
    def bad_request(cls, message: ResultMessage, *args):
        """400 参数错误"""
        return cls(ResultCode.BAD_REQUEST, message, message_args=args)

    @classmethod
    def not_found(cls, message: ResultMessage, *args):
        """404 未找到"""
        return cls(ResultCode.NOT_FOUND, message, message_args=args)

    @classmethod
    def internal_error(cls, message: ResultMessage = ResultMessage.SERVER_ERROR, *args):
        """500 服务器错误"""
        return cls(ResultCode.INTERNAL_ERROR, message, message_args=args)
