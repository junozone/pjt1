#!/usr/bin/env python3
"""
プロジェクト管理ツール セットアップスクリプト
"""

import os
import sys
import subprocess
import pymysql
from dotenv import load_dotenv

def install_dependencies():
    """必要なPythonパッケージをインストール"""
    print("Installing Python dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install dependencies: {e}")
        return False
    return True

def setup_database():
    """データベースを設定"""
    load_dotenv()

    mysql_host = os.getenv('MYSQL_HOST', 'localhost')
    mysql_port = int(os.getenv('MYSQL_PORT', '3306'))
    mysql_user = os.getenv('MYSQL_USER', 'root')
    mysql_password = os.getenv('MYSQL_PASSWORD', 'password')
    mysql_database = os.getenv('MYSQL_DATABASE', 'project_management')

    print(f"Setting up database '{mysql_database}' on {mysql_host}:{mysql_port}...")

    try:
        # データベース接続（データベースが存在しない場合は作成される）
        connection = pymysql.connect(
            host=mysql_host,
            port=mysql_port,
            user=mysql_user,
            password=mysql_password,
            charset='utf8mb4'
        )

        with connection:
            with connection.cursor() as cursor:
                # データベースの存在確認と作成
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {mysql_database} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
                print(f"✓ Database '{mysql_database}' is ready")

        # スキーマの実行
        print("Executing database schema...")
        with open('database/schema.sql', 'r', encoding='utf-8') as f:
            schema_sql = f.read()

        connection = pymysql.connect(
            host=mysql_host,
            port=mysql_port,
            user=mysql_user,
            password=mysql_password,
            database=mysql_database,
            charset='utf8mb4'
        )

        with connection:
            # SQLを分割して実行
            statements = schema_sql.split(';')
            with connection.cursor() as cursor:
                for statement in statements:
                    statement = statement.strip()
                    if statement and not statement.startswith('--'):
                        cursor.execute(statement)
            connection.commit()

        print("✓ Database schema executed successfully")
        return True

    except Exception as e:
        print(f"✗ Failed to setup database: {e}")
        return False

def create_env_file():
    """環境設定ファイルを作成"""
    env_file = '.env'
    if os.path.exists(env_file):
        print(f"✓ Environment file '{env_file}' already exists")
        return True

    if os.path.exists('.env.example'):
        try:
            with open('.env.example', 'r') as example:
                content = example.read()

            with open(env_file, 'w') as env:
                env.write(content)

            print(f"✓ Environment file '{env_file}' created from .env.example")
            print("Please edit .env file with your actual configuration")
            return True
        except Exception as e:
            print(f"✗ Failed to create environment file: {e}")
            return False
    else:
        print("✗ .env.example file not found")
        return False

def main():
    """メインセットアップ処理"""
    print("=== プロジェクト管理ツール セットアップ ===\n")

    # 環境設定ファイルの作成
    if not create_env_file():
        print("Setup failed: Could not create environment file")
        sys.exit(1)

    # 依存関係のインストール
    if not install_dependencies():
        print("Setup failed: Could not install dependencies")
        sys.exit(1)

    # データベースのセットアップ
    if not setup_database():
        print("Setup failed: Could not setup database")
        print("Please check your database configuration in .env file")
        sys.exit(1)

    print("\n=== セットアップ完了 ===")
    print("アプリケーションを起動するには:")
    print("  python app.py")
    print("\nブラウザで http://localhost:5000 にアクセスしてください")

if __name__ == '__main__':
    main()