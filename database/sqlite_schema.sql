-- プロジェクト管理ツール SQLite データベーススキーマ

-- 案件テーブル
CREATE TABLE IF NOT EXISTS projects (
    project_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_name VARCHAR(255) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    budget_amount DECIMAL(15,2) NOT NULL DEFAULT 0,
    actual_amount DECIMAL(15,2) NOT NULL DEFAULT 0,
    progress_rate DECIMAL(5,2) NOT NULL DEFAULT 0 CHECK (progress_rate >= 0 AND progress_rate <= 100),
    responsible_person VARCHAR(255),
    related_persons TEXT,
    accounting_type VARCHAR(20) NOT NULL DEFAULT 'expense' CHECK (accounting_type IN ('software', 'expense')),
    cost_category VARCHAR(20) NOT NULL DEFAULT 'cost' CHECK (cost_category IN ('sales', 'cost')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 担当者テーブル
CREATE TABLE IF NOT EXISTS members (
    member_id INTEGER PRIMARY KEY AUTOINCREMENT,
    member_name VARCHAR(255) NOT NULL,
    job_type VARCHAR(100),
    unit_price DECIMAL(10,2) NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 月次アサインテーブル
CREATE TABLE IF NOT EXISTS monthly_assignments (
    assignment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    member_id INTEGER NOT NULL,
    project_id INTEGER NOT NULL,
    year_month VARCHAR(7) NOT NULL, -- YYYY-MM形式
    assignment_ratio DECIMAL(5,2) NOT NULL DEFAULT 0 CHECK (assignment_ratio >= 0 AND assignment_ratio <= 100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (member_id) REFERENCES members(member_id) ON DELETE CASCADE,
    FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE,
    UNIQUE(member_id, project_id, year_month)
);

-- 月次実績テーブル
CREATE TABLE IF NOT EXISTS monthly_actuals (
    actual_id INTEGER PRIMARY KEY AUTOINCREMENT,
    member_id INTEGER NOT NULL,
    project_id INTEGER NOT NULL,
    year_month VARCHAR(7) NOT NULL, -- YYYY-MM形式
    actual_hours DECIMAL(8,2) NOT NULL DEFAULT 0,
    actual_amount DECIMAL(15,2) NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (member_id) REFERENCES members(member_id) ON DELETE CASCADE,
    FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE,
    UNIQUE(member_id, project_id, year_month)
);

-- インデックスの作成
CREATE INDEX IF NOT EXISTS idx_projects_dates ON projects(start_date, end_date);
CREATE INDEX IF NOT EXISTS idx_monthly_assignments_month ON monthly_assignments(year_month);
CREATE INDEX IF NOT EXISTS idx_monthly_actuals_month ON monthly_actuals(year_month);
CREATE INDEX IF NOT EXISTS idx_members_job_type ON members(job_type);

-- サンプルデータの挿入
INSERT OR IGNORE INTO members (member_name, job_type, unit_price) VALUES
('田中太郎', 'ディレクター', 8000.00),
('佐藤花子', 'エンジニア', 6000.00),
('鈴木一郎', 'デザイナー', 5500.00),
('高橋美咲', 'エンジニア', 6500.00),
('伊藤健太', 'コンサルタント', 7500.00);

INSERT OR IGNORE INTO projects (project_name, start_date, end_date, budget_amount, responsible_person, accounting_type, cost_category) VALUES
('Webサイトリニューアル', '2024-01-01', '2024-03-31', 5000000.00, '田中太郎', 'software', 'cost'),
('モバイルアプリ開発', '2024-02-01', '2024-06-30', 8000000.00, '佐藤花子', 'software', 'cost'),
('システム保守運用', '2024-01-01', '2024-12-31', 3000000.00, '鈴木一郎', 'expense', 'sales'),
('データ分析基盤構築', '2024-04-01', '2024-09-30', 6500000.00, '高橋美咲', 'software', 'cost'),
('セキュリティ監査', '2024-03-01', '2024-05-31', 2500000.00, '伊藤健太', 'expense', 'sales');

-- 月次アサインのサンプルデータ
INSERT OR IGNORE INTO monthly_assignments (member_id, project_id, year_month, assignment_ratio) VALUES
(1, 1, '2024-01', 60.0),
(1, 3, '2024-01', 30.0),
(2, 1, '2024-01', 40.0),
(2, 2, '2024-01', 50.0),
(3, 1, '2024-01', 30.0),
(3, 3, '2024-01', 60.0),
(4, 2, '2024-01', 70.0),
(4, 4, '2024-01', 25.0),
(5, 4, '2024-01', 45.0),
(5, 5, '2024-01', 40.0);

-- 月次実績のサンプルデータ
INSERT OR IGNORE INTO monthly_actuals (member_id, project_id, year_month, actual_hours, actual_amount) VALUES
(1, 1, '2024-01', 96.0, 768000.00),  -- 田中太郎: 96時間 × 8000円
(1, 3, '2024-01', 48.0, 384000.00),  -- 田中太郎: 48時間 × 8000円
(2, 1, '2024-01', 64.0, 384000.00),  -- 佐藤花子: 64時間 × 6000円
(2, 2, '2024-01', 80.0, 480000.00),  -- 佐藤花子: 80時間 × 6000円
(3, 1, '2024-01', 48.0, 264000.00),  -- 鈴木一郎: 48時間 × 5500円
(3, 3, '2024-01', 96.0, 528000.00),  -- 鈴木一郎: 96時間 × 5500円
(4, 2, '2024-01', 112.0, 728000.00), -- 高橋美咲: 112時間 × 6500円
(4, 4, '2024-01', 40.0, 260000.00),  -- 高橋美咲: 40時間 × 6500円
(5, 4, '2024-01', 72.0, 540000.00),  -- 伊藤健太: 72時間 × 7500円
(5, 5, '2024-01', 64.0, 480000.00);  -- 伊藤健太: 64時間 × 7500円