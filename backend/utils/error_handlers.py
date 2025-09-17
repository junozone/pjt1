"""
共通エラーハンドリング機能
"""
from functools import wraps
from flask import jsonify
import logging

logger = logging.getLogger(__name__)

def handle_api_errors(f):
    """API エンドポイント用の共通エラーハンドリングデコレータ"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except ValueError as e:
            logger.warning(f"バリデーションエラー: {str(e)}")
            return jsonify({'success': False, 'error': str(e)}), 400
        except KeyError as e:
            logger.warning(f"必須フィールドが不足: {str(e)}")
            return jsonify({'success': False, 'error': f'必須フィールドが不足: {str(e)}'}), 400
        except Exception as e:
            logger.error(f"予期しないエラー: {str(e)}", exc_info=True)
            return jsonify({'success': False, 'error': 'サーバーエラーが発生しました'}), 500
    return decorated_function

def validate_required_fields(data, required_fields):
    """必須フィールドの検証"""
    missing_fields = [field for field in required_fields if field not in data or data[field] is None]
    if missing_fields:
        raise ValueError(f"必須フィールドが不足しています: {', '.join(missing_fields)}")

def validate_date_format(date_string):
    """日付フォーマットの検証"""
    from datetime import datetime
    try:
        return datetime.strptime(date_string, '%Y-%m-%d').date()
    except ValueError:
        raise ValueError(f"日付フォーマットが無効です: {date_string} (YYYY-MM-DD形式で入力してください)")