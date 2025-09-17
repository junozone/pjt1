# プロジェクト管理ツール

複数プロジェクトを管轄する管理者が、個人で複数プロジェクトの予算と実績を管理するためのWebアプリケーションです。担当者の工数管理と連携した実績計算機能を持つ、会計的観点を含む本格的なプロジェクト管理ツールです。

## 主な機能

- **案件管理**: 案件の基本情報（名称、期間、予算、進捗等）の管理
- **担当者管理**: 担当者情報と単価設定
- **月次アサイン管理**: 各担当者の月次案件アサイン割合設定
- **実績工数入力**: 月末の各担当者の各案件への実績工数入力
- **実績計算**: 担当者の実績工数 × 単価による案件実績額の自動計算
- **レポート機能**: 月次サマリーや案件詳細レポートの表示

## 技術スタック

- **フロントエンド**: HTML/CSS/JavaScript（シンプルな管理UI）
- **バックエンド**: Python（Flask）
- **データベース**: MySQL
- **要件**: エンジニアでないメンバーでも管理運用可能な構成

## システム要件

- Python 3.8以上
- MySQL 5.7以上 または MariaDB 10.2以上
- ブラウザ（Chrome、Firefox、Safari等の最新版）

## インストール・セットアップ

### 1. リポジトリのクローン

```bash
git clone <repository-url>
cd project-management-tool
```

### 2. 環境設定

`.env.example`を`.env`にコピーし、データベース接続情報を設定してください：

```bash
cp .env.example .env
```

`.env`ファイルを編集：

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=project_management
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here
```

### 3. 自動セットアップ

Python依存関係のインストールとデータベースのセットアップを自動で行います：

```bash
python setup.py
```

### 4. 手動セットアップ（必要に応じて）

#### Python依存関係のインストール

```bash
pip install -r requirements.txt
```

#### データベースの作成

MySQLにログインしてデータベースを作成：

```sql
CREATE DATABASE project_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

#### スキーマの実行

```bash
mysql -u root -p project_management < database/schema.sql
```

## アプリケーションの起動

```bash
python app.py
```

ブラウザで `http://localhost:5000` にアクセスしてください。

## 使用方法

### 基本的な運用フロー

1. **初期設定**
   - 担当者マスタの登録（担当者管理画面）
   - 案件マスタの登録（案件管理画面）

2. **月次運用**
   - 月初：各担当者の案件アサイン割合を設定（月次アサイン画面）
   - 月末：各担当者の各案件への実績工数を入力（実績工数画面）
   - 実績額の自動計算実行（ダッシュボードから）

3. **レポート確認**
   - 月次レポートで予実状況を確認（レポート画面）
   - 案件詳細レポートで個別案件の状況を確認

### 各画面の説明

#### ダッシュボード
- 全体サマリー統計の表示
- 月次実績推移の表示
- 実績額再計算機能

#### 案件管理
- 案件の新規登録、編集、削除
- 案件一覧の表示

#### 担当者管理
- 担当者の新規登録、編集、削除
- 担当者一覧と単価設定

#### 月次アサイン
- 月次の担当者別案件アサイン割合設定
- 担当者別のアサイン状況表示

#### 実績工数
- 月次の実績工数入力
- 実績額の自動計算（工数 × 単価）

#### レポート
- 月次レポート（予実サマリー、案件別詳細）
- 案件詳細レポート（月別推移）

## API仕様

### エンドポイント一覧

#### 案件管理
- `GET /api/projects` - 案件一覧取得
- `POST /api/projects` - 案件新規作成
- `GET /api/projects/{id}` - 案件詳細取得
- `PUT /api/projects/{id}` - 案件更新
- `DELETE /api/projects/{id}` - 案件削除

#### 担当者管理
- `GET /api/members` - 担当者一覧取得
- `POST /api/members` - 担当者新規作成
- `GET /api/members/{id}` - 担当者詳細取得
- `PUT /api/members/{id}` - 担当者更新
- `DELETE /api/members/{id}` - 担当者削除

#### 月次アサイン
- `GET /api/assignments` - アサイン一覧取得
- `POST /api/assignments` - アサイン新規作成
- `PUT /api/assignments/{id}` - アサイン更新
- `DELETE /api/assignments/{id}` - アサイン削除

#### 実績工数
- `GET /api/actuals` - 実績一覧取得
- `POST /api/actuals` - 実績新規作成
- `PUT /api/actuals/{id}` - 実績更新
- `DELETE /api/actuals/{id}` - 実績削除

#### 計算・レポート
- `POST /api/calculation/calculate-actuals` - 実績額計算
- `GET /api/calculation/project-summary/{id}` - 案件サマリー取得
- `GET /api/calculation/monthly-summary/{year_month}` - 月次サマリー取得
- `GET /api/calculation/dashboard` - ダッシュボード情報取得

## データベース構成

### 主要テーブル

#### projects（案件テーブル）
- 案件の基本情報を管理
- 予算額、実績額、進捗率等

#### members（担当者テーブル）
- 担当者の基本情報と単価を管理

#### monthly_assignments（月次アサインテーブル）
- 担当者の月次案件アサイン割合を管理

#### monthly_actuals（月次実績テーブル）
- 担当者の月次実績工数と実績額を管理

## トラブルシューティング

### よくある問題

#### データベース接続エラー
- `.env`ファイルの設定を確認
- MySQLサーバが起動しているか確認
- ユーザー権限の確認

#### 実績計算が正しく動作しない
- 担当者の単価が設定されているか確認
- 実績工数データが正しく入力されているか確認

#### 画面が正常に表示されない
- ブラウザのキャッシュをクリア
- 開発者ツールでJavaScriptエラーを確認

## 開発・カスタマイズ

### ディレクトリ構成

```
pjt1/
├── app.py                      # メインアプリケーション
├── requirements.txt            # Python依存関係
├── setup.py                   # セットアップスクリプト
├── .env.example               # 環境設定テンプレート
├── backend/                   # バックエンドコード
│   ├── app/                   # Flask アプリケーション設定
│   ├── config/                # データベース設定
│   ├── models/                # データモデル
│   ├── routes/                # APIルート定義
│   └── utils/                 # ユーティリティ関数
├── frontend/                  # フロントエンドファイル
│   ├── static/                # CSS, JavaScript
│   └── templates/             # HTMLテンプレート
└── database/                  # データベースファイル
    └── schema.sql             # データベーススキーマ
```

### カスタマイズポイント

- **職種**: `members.html`の職種選択肢を追加・変更
- **計上区分・費用分類**: `projects.html`の選択肢を追加・変更
- **レポート**: `calculation.py`でカスタムレポート機能を追加
- **UI**: CSSファイルでデザインをカスタマイズ

## ライセンス

このプロジェクトは個人利用を想定したツールです。商用利用する場合は適切なライセンス確認を行ってください。

## サポート

問題や質問がある場合は、プロジェクトのIssueトラッカーを使用してください。