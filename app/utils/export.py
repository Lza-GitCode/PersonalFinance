"""
数据导出工具
"""
import io
import csv
from flask import send_file
from datetime import datetime


def export_to_csv(transactions):
    """导出交易记录为 CSV"""
    output = io.StringIO()
    output.write('\ufeff')  # BOM for UTF-8
    
    writer = csv.writer(output)
    writer.writerow(['ID', '类型', '金额', '分类', '日期', '备注', '创建时间'])
    
    for t in transactions:
        writer.writerow([
            t.id,
            '收入' if t.type == 'income' else '支出',
            float(t.amount),
            t.category.name if t.category else '',
            t.date.strftime('%Y-%m-%d'),
            t.description or '',
            t.created_at.strftime('%Y-%m-%d %H:%M:%S') if t.created_at else ''
        ])
    
    output.seek(0)
    
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8')),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'transactions_{datetime.now().strftime("%Y%m%d")}.csv'
    )


def export_to_excel(transactions):
    """导出交易记录为 Excel"""
    try:
        import pandas as pd
    except ImportError:
        raise ImportError('请安装 pandas 和 openpyxl: pip install pandas openpyxl')
    
    # 准备数据
    data = []
    for t in transactions:
        data.append({
            'ID': t.id,
            '类型': '收入' if t.type == 'income' else '支出',
            '金额': float(t.amount),
            '分类': t.category.name if t.category else '',
            '日期': t.date.strftime('%Y-%m-%d'),
            '备注': t.description or '',
            '创建时间': t.created_at.strftime('%Y-%m-%d %H:%M:%S') if t.created_at else ''
        })
    
    # 创建 DataFrame
    df = pd.DataFrame(data)
    
    # 导出到 Excel
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='交易记录')
    
    output.seek(0)
    
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=f'transactions_{datetime.now().strftime("%Y%m%d")}.xlsx'
    )
