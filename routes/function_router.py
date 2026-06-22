import json
from flask import request
from routes.app import app
from flask_cors import CORS
from flasgger import swag_from
from function.common_func import parse_json_file, parse_excel_file
from models.dao.DhConversation import DhConversation
from models.result.result import Result
from models.result.result_enum import ResultMessage
from client.db_client import get_client, init_db
from utils.swagger import get_swagger_dir, init_swagger

"""
初始化App，设置CORS
"""

CORS(app, resources={r"/*": {
    "origins": "*",
    "methods": ["GET", "POST", "OPTIONS"],
    "allow_headers": "*",
    "max_age": 3600
}})

# 初始化数据库（绑定 app）
init_db(app)
db = get_client()

# 初始化 Swagger
init_swagger()


"""
上传文件(0表示json，1表示excel)
"""
@app.route('/upload_file/<int:file_type>', methods=['POST'])
@swag_from(str(get_swagger_dir() / "upload_file.yml"))
def upload_file(file_type):
    try:
        if file_type is None:
            return Result.bad_request(ResultMessage.MISSING_TYPE).to_response()

        file_type = int(file_type)
        file = request.files.get('file_content')
        if not file:
            return Result.bad_request(ResultMessage.MISSING_FILE).to_response()

        file_name = file.filename

        # 根据 type 解析文件
        if file_type == 0:
            conversations = parse_json_file(file)
        elif file_type == 1:
            conversations = parse_excel_file(file)
        else:
            return Result.bad_request(ResultMessage.UNSUPPORTED_FILE_TYPE, file_type).to_response()

        if not conversations:
            return Result.bad_request(ResultMessage.NO_VALID_DATA).to_response()

        # 批量插入数据库
        records = [
            DhConversation(
                question=item['question'],
                answer=item['answer'],
                file_name=file_name,
                file_type=file_type
            )
            for item in conversations
        ]
        db.session.bulk_save_objects(records)
        db.session.commit()

        return Result.success(
            ResultMessage.SUCCESS_UPLOAD,
            data={
                'count': len(records),
                'file_name': file_name,
                'file_type': file_type
            }
        ).to_response()

    except json.JSONDecodeError:
        return Result.bad_request(ResultMessage.INVALID_JSON_FORMAT).to_response()
    except Exception as e:
        db.session.rollback()
        return Result.internal_error(ResultMessage.SERVER_ERROR, str(e)).to_response()


"""
获取所有问答对话
"""
@app.route('/get_all_conversation', methods=['GET'])
@swag_from(str(get_swagger_dir() / "get_all_conversation.yml"))
def get_all_conversation():
    try:
        conversations = DhConversation.query.filter(
            DhConversation.delete_flag == 0
        ).order_by(DhConversation.id.desc()).all()
        return Result.success(
            ResultMessage.SUCCESS_QUERY,
            data={
                'total': len(conversations),
                'conversation_data': [conv.to_dict() for conv in conversations]
            }
        ).to_response()
    except Exception as e:
        return Result.internal_error(ResultMessage.SERVER_ERROR, str(e)).to_response()




"""
逻辑删除单条记录
"""
@app.route('/delete_by_id/<int:id>', methods=['POST'])
@swag_from(str(get_swagger_dir() / "delete_by_id.yml"))
def delete_by_id(id):
    try:
        count = DhConversation.query.filter(
            DhConversation.id == id,
            DhConversation.delete_flag == 0
        ).update({'delete_flag': 1})
        db.session.commit()

        if count == 0:
            return Result.not_found(ResultMessage.RECORD_NOT_FOUND_OR_DELETED).to_response()

        return Result.success(ResultMessage.SUCCESS_DELETE).to_response()
    except Exception as e:
        db.session.rollback()
        return Result.internal_error(ResultMessage.SERVER_ERROR, str(e)).to_response()


"""
批量逻辑删除记录
"""
@app.route('/delete_by_ids', methods=['POST'])
@swag_from(str(get_swagger_dir() / "delete_by_ids.yml"))
def delete_by_ids():
    try:
        data = request.get_json()
        if not data or 'ids' not in data:
            return Result.bad_request(ResultMessage.MISSING_IDS).to_response()

        ids = data['ids']
        if not isinstance(ids, list) or len(ids) == 0:
            return Result.bad_request(ResultMessage.IDS_MUST_BE_NON_EMPTY_ARRAY).to_response()

        count = DhConversation.query.filter(
            DhConversation.id.in_(ids),
            DhConversation.delete_flag == 0
        ).update({'delete_flag': 1}, synchronize_session='fetch')
        db.session.commit()

        return Result.success(
            ResultMessage.SUCCESS_DELETE,
            data={'deleted_count': count}
        ).to_response()
    except Exception as e:
        db.session.rollback()
        return Result.internal_error(ResultMessage.SERVER_ERROR, str(e)).to_response()



"""
根据id编辑记录
"""
@app.route('/modify_by_id', methods=['POST'])
@swag_from(str(get_swagger_dir() / "modify_by_id.yml"))
def modify_by_id():
    try:
        data = request.get_json()
        if not data or 'id' not in data:
            return Result.bad_request(ResultMessage.MISSING_ID).to_response()

        record_id = data['id']
        new_question = data.get('question')
        new_answer = data.get('answer')

        # 先根据id查询记录
        record = DhConversation.query.filter(DhConversation.id == record_id).first()
        if not record:
            return Result.not_found(ResultMessage.RECORD_NOT_FOUND).to_response()
        if record.delete_flag == 1:
            return Result.not_found(ResultMessage.RECORD_NOT_FOUND).to_response()

        if not new_question and not new_answer:
            return Result.bad_request(ResultMessage.AT_LEAST_QUESTION_OR_ANSWER).to_response()

        if new_question is not None:
            record.question = new_question
        if new_answer is not None:
            record.answer = new_answer
        db.session.commit()

        return Result.success(ResultMessage.SUCCESS_MODIFY).to_response()
    except Exception as e:
        db.session.rollback()
        return Result.internal_error(ResultMessage.SERVER_ERROR, str(e)).to_response()




"""
新增对话记录
"""
@app.route('/insert_conversation', methods=['POST'])
@swag_from(str(get_swagger_dir() / "insert_conversation.yml"))
def insert_conversation():
    try:
        data = request.get_json()
        # 判断是否有数据，没有数据返回错误信息
        if not data:
            return Result.bad_request(ResultMessage.MISSING_BODY).to_response()
        question = data.get('question', '').strip()
        answer = data.get('answer', '').strip()
        if not question:
            return Result.bad_request(ResultMessage.MISSING_QUESTION).to_response()
        if not answer:
            return Result.bad_request(ResultMessage.MISSING_ANSWER).to_response()
        record = DhConversation(question=question, answer=answer,file_name="界面单条上传")
        # 新增这个记录并进行提交
        db.session.add(record)
        db.session.commit()
        # 成功的话返回成功信息
        return Result.success(ResultMessage.SUCCESS_INSERT,data={'id': record.id}).to_response()
    except Exception as e:
        db.session.rollback()
        # 失败的话返回错误信息
        return Result.internal_error(ResultMessage.SERVER_ERROR, str(e)).to_response()




"""
模糊查询对话记录（根据关键词搜索 question）
"""
@app.route('/search_for_fuzzy_query', methods=['POST'])
@swag_from(str(get_swagger_dir() / "search_for_fuzzy_query.yml"))
def search_for_fuzzy_query():
    try:
        data = request.get_json()
        # 进行健壮性判断
        if not data or 'keyword' not in data:
            return Result.bad_request(ResultMessage.MISSING_KEYWORD).to_response()

        keyword = data['keyword'].strip()
        if not keyword:
            return Result.bad_request(ResultMessage.MISSING_KEYWORD).to_response()
        # 进行模糊查询
        pattern = f'%{keyword}%'
        conversations = DhConversation.query.filter(DhConversation.delete_flag == 0, DhConversation.question.like(pattern)).order_by(DhConversation.id.desc()).all()

        return Result.success( ResultMessage.SUCCESS_QUERY, data={ 'total': len(conversations), 'conversation_data': [conv.to_dict() for conv in conversations] }).to_response()
    except Exception as e:
        return Result.internal_error(ResultMessage.SERVER_ERROR, str(e)).to_response()











