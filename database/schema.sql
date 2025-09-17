-- プロジェクト管理ツール データベーススキーマ

CREATE DATABASE IF NOT EXISTS project_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE project_management;

-- 案件テーブル
CREATE TABLE projects (
    project_id INT AUTO_INCREMENT PRIMARY KEY,
    project_name VARCHAR(255) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    budget_amount DECIMAL(15,2) NOT NULL DEFAULT 0,
    actual_amount DECIMAL(15,2) NOT NULL DEFAULT 0,
    progress_rate DECIMAL(5,2) NOT NULL DEFAULT 0 CHECK (progress_rate >= 0 AND progress_rate <= 100),
    responsible_person VARCHAR(255),
    related_persons TEXT,
    accounting_type ENUM('software', 'expense') NOT NULL DEFAULT 'expense',
    cost_category ENUM('sales', 'cost') NOT NULL DEFAULT 'cost',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 担当者テーブル
CREATE TABLE members (
    member_id INT AUTO_INCREMENT PRIMARY KEY,
    member_name VARCHAR(255) NOT NULL,
    job_type VARCHAR(100),
    unit_price DECIMAL(10,2) NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 月次アサインテーブル
CREATE TABLE monthly_assignments (
    assignment_id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    project_id INT NOT NULL,
    year_month VARCHAR(7) NOT NULL, -- YYYY-MM形式
    assignment_ratio DECIMAL(5,2) NOT NULL DEFAULT 0 CHECK (assignment_ratio >= 0 AND assignment_ratio <= 100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (member_id) REFERENCES members(member_id) ON DELETE CASCADE,
    FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE,
    UNIQUE KEY unique_member_project_month (member_id, project_id, year_month)
);

-- 月次実績テーブル
CREATE TABLE monthly_actuals (
    actual_id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    project_id INT NOT NULL,
    year_month VARCHAR(7) NOT NULL, -- YYYY-MM形式
    actual_hours DECIMAL(8,2) NOT NULL DEFAULT 0,
    actual_amount DECIMAL(15,2) NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (member_id) REFERENCES members(member_id) ON DELETE CASCADE,
    FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE,
    UNIQUE KEY unique_member_project_month (member_id, project_id, year_month)
);

-- インデックスの作成
CREATE INDEX idx_projects_dates ON projects(start_date, end_date);
CREATE INDEX idx_monthly_assignments_month ON monthly_assignments(year_month);
CREATE INDEX idx_monthly_actuals_month ON monthly_actuals(year_month);
CREATE INDEX idx_members_job_type ON members(job_type);

-- サンプルデータの挿入
INSERT INTO members (member_name, job_type, unit_price) VALUES
('田中太郎', 'ディレクター', 8000.00),
('佐藤花子', 'エンジニア', 6000.00),
('鈴木一郎', 'デザイナー', 5500.00);

INSERT INTO projects (project_name, start_date, end_date, budget_amount, responsible_person, accounting_type, cost_category) VALUES
('Webサイトリニューアル', '2024-01-01', '2024-03-31', 5000000.00, '田中太郎', 'software', 'cost'),
('モバイルアプリ開発', '2024-02-01', '2024-06-30', 8000000.00, '佐藤花子', 'software', 'cost'),
('システム保守運用', '2024-01-01', '2024-12-31', 3000000.00, '鈴木一郎', 'expense', 'sales');