// 共通JavaScript関数

// 定数定義
const CONFIG = {
    BASE_URL: '/api',
    ALERT_TIMEOUT: 4000,
    MESSAGES: {
        CONFIRM_DELETE: '本当に削除しますか？',
        ERROR_GENERAL: 'エラーが発生しました',
        ERROR_NETWORK: 'ネットワークエラーが発生しました'
    }
};

class ProjectManager {
    constructor() {
        this.baseUrl = CONFIG.BASE_URL;
        this.activeAlerts = new Set(); // メモリリーク防止のためのアラート管理
        this.init();
    }

    init() {
        this.setActiveNavItem();
        this.setupEventListeners();
    }

    // ナビゲーションのアクティブ状態を設定
    setActiveNavItem() {
        const currentPath = window.location.pathname;
        const navLinks = document.querySelectorAll('.nav-link');

        navLinks.forEach(link => {
            link.classList.remove('active');
            if (link.getAttribute('href') === currentPath) {
                link.classList.add('active');
            }
        });
    }

    // 共通イベントリスナーの設定
    setupEventListeners() {
        // フォーム送信の共通処理
        document.addEventListener('submit', (e) => {
            if (e.target.classList.contains('ajax-form')) {
                e.preventDefault();
                this.handleFormSubmit(e.target);
            }
        });

        // 削除ボタンの確認
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('delete-btn')) {
                if (!confirm(CONFIG.MESSAGES.CONFIRM_DELETE)) {
                    e.preventDefault();
                }
            }
        });
    }

    // API リクエストの共通処理
    async apiRequest(endpoint, options = {}) {
        try {
            const response = await fetch(`${this.baseUrl}${endpoint}`, {
                headers: {
                    'Content-Type': 'application/json',
                    ...options.headers
                },
                ...options
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'APIリクエストが失敗しました');
            }

            return data;
        } catch (error) {
            console.error('API Error:', error);
            this.showAlert(error.message, 'error');
            throw error;
        }
    }

    // GET リクエスト
    async get(endpoint) {
        return await this.apiRequest(endpoint);
    }

    // POST リクエスト
    async post(endpoint, data) {
        return await this.apiRequest(endpoint, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }

    // PUT リクエスト
    async put(endpoint, data) {
        return await this.apiRequest(endpoint, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    }

    // DELETE リクエスト
    async delete(endpoint) {
        return await this.apiRequest(endpoint, {
            method: 'DELETE'
        });
    }

    // フォーム送信処理
    async handleFormSubmit(form) {
        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());
        const method = form.getAttribute('data-method') || 'POST';
        const endpoint = form.getAttribute('action');

        try {
            this.showLoading(true);

            let result;
            if (method === 'POST') {
                result = await this.post(endpoint, data);
            } else if (method === 'PUT') {
                result = await this.put(endpoint, data);
            }

            this.showAlert('操作が完了しました', 'success');

            // フォームをリセット（新規作成の場合）
            if (method === 'POST') {
                form.reset();
            }

            // 一覧を再読み込み
            if (typeof loadData === 'function') {
                loadData();
            }

        } catch (error) {
            // エラーは apiRequest で処理済み
        } finally {
            this.showLoading(false);
        }
    }

    // アラート表示 - Gifteeデザインシステム準拠
    showAlert(message, type = 'info') {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type}`;
        alertDiv.style.opacity = '0';
        alertDiv.style.transform = 'translateY(-10px)';
        alertDiv.style.transition = 'all 0.3s ease-in-out';

        // アイコンを追加
        const icon = this.getAlertIcon(type);
        alertDiv.innerHTML = `${icon} ${message}`;

        const container = document.querySelector('.main-content');
        container.insertBefore(alertDiv, container.firstChild);

        // フェードインアニメーション
        requestAnimationFrame(() => {
            alertDiv.style.opacity = '1';
            alertDiv.style.transform = 'translateY(0)';
        });

        // 4秒後に自動削除（フェードアウト付き）
        setTimeout(() => {
            alertDiv.style.opacity = '0';
            alertDiv.style.transform = 'translateY(-10px)';
            setTimeout(() => {
                alertDiv.remove();
            }, 300);
        }, 4000);
    }

    // アラートアイコン取得
    getAlertIcon(type) {
        const icons = {
            'success': '✅',
            'error': '❌',
            'warning': '⚠️',
            'info': '💡'
        };
        return icons[type] || icons.info;
    }

    // ローディング表示 - Gifteeデザインシステム準拠
    showLoading(show) {
        let loading = document.querySelector('.loading');

        if (show) {
            if (!loading) {
                loading = document.createElement('div');
                loading.className = 'loading';
                loading.innerHTML = `
                    <div style="display: flex; align-items: center; justify-content: center; gap: var(--ab-spacing-8);">
                        <div class="spinner"></div>
                        <span>処理中...</span>
                    </div>
                `;
                loading.style.opacity = '0';
                loading.style.transition = 'opacity 0.2s ease-in-out';
                document.querySelector('.main-content').appendChild(loading);

                // フェードイン
                requestAnimationFrame(() => {
                    loading.style.opacity = '1';
                });
            }
        } else {
            if (loading) {
                loading.style.opacity = '0';
                setTimeout(() => {
                    loading.remove();
                }, 200);
            }
        }
    }

    // テーブル作成ヘルパー
    createTable(data, columns, actions = []) {
        const table = document.createElement('table');
        table.className = 'table';

        // ヘッダー作成
        const thead = document.createElement('thead');
        const headerRow = document.createElement('tr');

        columns.forEach(column => {
            const th = document.createElement('th');
            th.textContent = column.label;
            headerRow.appendChild(th);
        });

        if (actions.length > 0) {
            const th = document.createElement('th');
            th.textContent = '操作';
            headerRow.appendChild(th);
        }

        thead.appendChild(headerRow);
        table.appendChild(thead);

        // ボディ作成
        const tbody = document.createElement('tbody');

        data.forEach(item => {
            const row = document.createElement('tr');

            columns.forEach(column => {
                const td = document.createElement('td');
                const value = this.getNestedValue(item, column.key);
                td.textContent = column.format ? column.format(value) : value;
                row.appendChild(td);
            });

            // アクション列
            if (actions.length > 0) {
                const td = document.createElement('td');
                actions.forEach(action => {
                    const btn = document.createElement('button');
                    btn.className = `btn btn-${action.type} ${action.class || ''}`;
                    btn.textContent = action.label;
                    btn.onclick = () => action.handler(item);
                    td.appendChild(btn);
                });
                row.appendChild(td);
            }

            tbody.appendChild(row);
        });

        table.appendChild(tbody);
        return table;
    }

    // ネストされたオブジェクトの値を取得
    getNestedValue(obj, key) {
        return key.split('.').reduce((o, k) => (o || {})[k], obj);
    }

    // 日付フォーマット
    formatDate(dateString) {
        if (!dateString) return '';
        const date = new Date(dateString);
        return date.toLocaleDateString('ja-JP');
    }

    // 数値フォーマット（カンマ区切り）
    formatNumber(number) {
        if (number == null) return '0';
        return Number(number).toLocaleString();
    }

    // 通貨フォーマット
    formatCurrency(amount) {
        if (amount == null) return '¥0';
        return `¥${this.formatNumber(amount)}`;
    }

    // 年月選択の現在値を取得
    getCurrentMonth() {
        const monthSelect = document.getElementById('monthSelect');
        if (monthSelect) {
            return monthSelect.value;
        }

        // デフォルトは現在の年月
        const now = new Date();
        const year = now.getFullYear();
        const month = String(now.getMonth() + 1).padStart(2, '0');
        return `${year}-${month}`;
    }

    // 年月選択オプションを生成
    generateMonthOptions(startYear = 2023, endYear = null) {
        if (!endYear) {
            endYear = new Date().getFullYear() + 1;
        }

        const options = [];
        for (let year = endYear; year >= startYear; year--) {
            for (let month = 12; month >= 1; month--) {
                const value = `${year}-${String(month).padStart(2, '0')}`;
                const label = `${year}年${month}月`;
                options.push({ value, label });
            }
        }

        return options;
    }

    // 年月選択セレクトボックスを作成
    createMonthSelect(containerId, selectedMonth = null) {
        const container = document.getElementById(containerId);
        if (!container) return;

        const select = document.createElement('select');
        select.id = 'monthSelect';
        select.className = 'form-select';

        const options = this.generateMonthOptions();
        const currentMonth = selectedMonth || this.getCurrentMonth();

        options.forEach(option => {
            const optionElement = document.createElement('option');
            optionElement.value = option.value;
            optionElement.textContent = option.label;
            if (option.value === currentMonth) {
                optionElement.selected = true;
            }
            select.appendChild(optionElement);
        });

        container.appendChild(select);
        return select;
    }

    // モーダルダイアログの表示
    showModal(title, content, buttons = []) {
        // 既存のモーダルを削除
        const existingModal = document.querySelector('.modal');
        if (existingModal) {
            existingModal.remove();
        }

        // モーダル作成
        const modal = document.createElement('div');
        modal.className = 'modal';
        modal.innerHTML = `
            <div class="modal-content">
                <div class="modal-header">
                    <h3>${title}</h3>
                    <button class="modal-close">&times;</button>
                </div>
                <div class="modal-body">
                    ${content}
                </div>
                <div class="modal-footer">
                    ${buttons.map(btn => `<button class="btn btn-${btn.type}" data-action="${btn.action}">${btn.label}</button>`).join('')}
                </div>
            </div>
        `;

        document.body.appendChild(modal);

        // イベントリスナー設定
        modal.querySelector('.modal-close').onclick = () => modal.remove();
        modal.onclick = (e) => {
            if (e.target === modal) modal.remove();
        };

        // ボタンのイベントリスナー
        buttons.forEach(btn => {
            const button = modal.querySelector(`[data-action="${btn.action}"]`);
            if (button && btn.handler) {
                button.onclick = btn.handler;
            }
        });

        return modal;
    }
}

// グローバルインスタンス作成
const projectManager = new ProjectManager();

// ユーティリティ関数をグローバルに公開
window.formatDate = (date) => projectManager.formatDate(date);
window.formatNumber = (number) => projectManager.formatNumber(number);
window.formatCurrency = (amount) => projectManager.formatCurrency(amount);
window.showAlert = (message, type) => projectManager.showAlert(message, type);
window.showLoading = (show) => projectManager.showLoading(show);