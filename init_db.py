#!/usr/bin/env python3
"""
データベース初期化スクリプト
"""

from backend.app import create_app
from backend.config.database import db
from backend.models import Project, Member, MonthlyAssignment, MonthlyActual
from datetime import datetime, date
import sqlite3
import os

def init_database():
    """データベースとテーブルを初期化"""
    app = create_app()

    with app.app_context():
        # すべてのテーブルを作成
        db.create_all()
        print("✓ データベーステーブルが作成されました")

        # サンプルデータがあるかチェック
        if Member.query.count() == 0:
            print("サンプルデータを挿入中...")

            # サンプル担当者を追加
            members = [
                Member(member_name='田中太郎', job_type='ディレクター', unit_price=8000.00),
                Member(member_name='佐藤花子', job_type='エンジニア', unit_price=6000.00),
                Member(member_name='鈴木一郎', job_type='デザイナー', unit_price=5500.00),
                Member(member_name='高橋美咲', job_type='エンジニア', unit_price=6500.00),
                Member(member_name='伊藤健太', job_type='コンサルタント', unit_price=7500.00)
            ]

            for member in members:
                db.session.add(member)

            # サンプルプロジェクトを追加
            projects = [
                Project(project_name='Webサイトリニューアル', start_date=date(2024, 1, 1), end_date=date(2024, 3, 31),
                       budget_amount=5000000.00, responsible_person='田中太郎', accounting_type='software', cost_category='cost'),
                Project(project_name='モバイルアプリ開発', start_date=date(2024, 2, 1), end_date=date(2024, 6, 30),
                       budget_amount=8000000.00, responsible_person='佐藤花子', accounting_type='software', cost_category='cost'),
                Project(project_name='システム保守運用', start_date=date(2024, 1, 1), end_date=date(2024, 12, 31),
                       budget_amount=3000000.00, responsible_person='鈴木一郎', accounting_type='expense', cost_category='sales'),
                Project(project_name='データ分析基盤構築', start_date=date(2024, 4, 1), end_date=date(2024, 9, 30),
                       budget_amount=6500000.00, responsible_person='高橋美咲', accounting_type='software', cost_category='cost'),
                Project(project_name='セキュリティ監査', start_date=date(2024, 3, 1), end_date=date(2024, 5, 31),
                       budget_amount=2500000.00, responsible_person='伊藤健太', accounting_type='expense', cost_category='sales')
            ]

            for project in projects:
                db.session.add(project)

            db.session.commit()
            print("✓ サンプルデータが挿入されました")

        print(f"✓ 現在のデータ: {Project.query.count()}件のプロジェクト, {Member.query.count()}人の担当者")

if __name__ == '__main__':
    init_database()