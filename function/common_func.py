import csv
import io
import json

import openpyxl


"""
解析 JSON 文件，返回问答对列表
"""
def parse_json_file(file_stream):
    data = json.loads(file_stream.read().decode('utf-8'))
    conversations = []

    if isinstance(data, list):
        conversations = data
    elif isinstance(data, dict):
        # 支持 {"conversations": [...]} 格式
        conversations = data.get('conversations', [])
        if not conversations:
            # 也支持单条 {"question": "...", "answer": "..."}
            if 'question' in data and 'answer' in data:
                conversations = [data]

    result = []
    for item in conversations:
        q = item.get('question', '').strip()
        a = item.get('answer', '').strip()
        if q and a:
            result.append({'question': q, 'answer': a})
    return result


"""
解析 CSV 文件，返回问答对列表
"""
def parse_csv_file(file_stream):
    stream = io.StringIO(file_stream.read().decode('utf-8-sig'))
    reader = csv.DictReader(stream)
    result = []
    for row in reader:
        q = row.get('question', '').strip()
        a = row.get('answer', '').strip()
        if q and a:
            result.append({'question': q, 'answer': a})
    return result


"""
解析 Excel 文件，返回问答对列表
表头需包含 question 和 answer
"""
def parse_excel_file(file_stream):
    wb = openpyxl.load_workbook(file_stream, read_only=True)
    ws = wb.active
    result = []

    headers = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1))]
    try:
        q_idx = headers.index('question')
        a_idx = headers.index('answer')
    except ValueError:
        wb.close()
        raise ValueError('Excel 表头必须包含 question 和 answer')

    for row in ws.iter_rows(min_row=2, values_only=True):
        q = str(row[q_idx] or '').strip()
        a = str(row[a_idx] or '').strip()
        if q and a:
            result.append({'question': q, 'answer': a})

    wb.close()
    return result