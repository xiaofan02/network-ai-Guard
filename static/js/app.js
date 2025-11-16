// ========================================
// AI-NET-Guard 前端应用脚本
// ========================================

// 全局变量
let socket = null;  // WebSocket连接实例
let dashboardCharts = {};  // 图表实例对象

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    console.log('[App] 应用初始化开始');  // 输出日志
    initWebSocket();  // 初始化WebSocket
    initNavigation();  // 初始化导航
    loadDashboard();  // 加载仪表盘数据
    initCharts();  // 初始化图表
});

// ==================== WebSocket连接管理 ====================

/**
 * 初始化WebSocket连接
 */
function initWebSocket() {
    console.log('[WebSocket] 正在连接...');  // 输出日志
    socket = io();  // 连接到服务器

    // 连接成功事件
    socket.on('connect', function() {
        console.log('[WebSocket] 连接成功');  // 输出日志
        updateWSStatus('已连接', true);  // 更新连接状态
    });

    // 连接断开事件
    socket.on('disconnect', function() {
        console.log('[WebSocket] 连接断开');  // 输出日志
        updateWSStatus('未连接', false);  // 更新连接状态
    });

    // 接收实时数据更新
    socket.on('device_update', function(data) {
        console.log('[WebSocket] 收到设备更新:', data);  // 输出日志
        // TODO: 处理设备数据更新
    });

    // 接收告警通知
    socket.on('alert', function(data) {
        console.log('[WebSocket] 收到告警:', data);  // 输出日志
        playAlertSound();  // 播放告警声音
        // TODO: 显示告警通知
    });
}

/**
 * 更新WebSocket连接状态显示
 * @param {string} status - 状态文本
 * @param {boolean} connected - 是否已连接
 */
function updateWSStatus(status, connected) {
    const statusEl = document.getElementById('ws-status');  // 获取状态元素
    const iconEl = document.getElementById('ws-icon');  // 获取图标元素

    if (statusEl) statusEl.textContent = status;  // 更新状态文本

    if (iconEl) {  // 如果图标元素存在
        iconEl.className = connected ? 'fas fa-wifi' : 'fas fa-wifi-slash';  // 更新图标
        iconEl.style.color = connected ? '#2ecc71' : '#e74c3c';  // 更新颜色
    }
}

// ==================== 导航管理 ====================

/**
 * 初始化导航菜单
 */
function initNavigation() {
    const navItems = document.querySelectorAll('.nav-item');  // 获取所有导航项

    navItems.forEach(item => {  // 遍历导航项
        item.addEventListener('click', function(e) {  // 添加点击事件
            e.preventDefault();  // 阻止默认行为

            // 移除所有激活状态
            navItems.forEach(nav => nav.classList.remove('active'));  // 移除激活类

            // 添加当前激活状态
            this.classList.add('active');  // 添加激活类

            // 获取页面ID
            const pageName = this.getAttribute('data-page');  // 获取页面名称
            loadPage(pageName);  // 加载页面
        });
    });
}

/**
 * 加载页面内容
 * @param {string} pageName - 页面名称
 */
function loadPage(pageName) {
    console.log(`[Navigation] 加载页面: ${pageName}`);  // 输出日志

    // 隐藏所有页面
    const pages = document.querySelectorAll('.page-content');  // 获取所有页面
    pages.forEach(page => page.classList.remove('active'));  // 移除激活类

    // 显示目标页面
    const targetPage = document.getElementById(`${pageName}-page`);  // 获取目标页面
    if (targetPage) {  // 如果页面存在
        targetPage.classList.add('active');  // 添加激活类

        // 更新页面标题
        const titles = {  // 页面标题映射
            'dashboard': '监控仪表盘',
            'devices': '设备管理',
            'ai-command': 'AI命令生成',
            'inspection': 'AI巡检报告',
            'alerts': '告警管理',
            'ai-config': 'AI配置中心'
        };
        document.getElementById('page-title').textContent = titles[pageName] || '未知页面';  // 更新标题

        // 根据页面加载相应数据
        switch(pageName) {  // 页面切换
            case 'dashboard':  // 仪表盘
                loadDashboard();  // 加载仪表盘
                break;
            case 'devices':  // 设备管理
                loadDevices();  // 加载设备列表
                break;
            // 其他页面...
        }
    }
}

// ==================== 仪表盘数据加载 ====================

/**
 * 加载仪表盘数据
 */
function loadDashboard() {
    console.log('[Dashboard] 加载仪表盘数据');  // 输出日志

    // 加载设备统计
    fetch('/api/monitor/dashboard')  // 发送API请求
        .then(response => response.json())  // 解析JSON
        .then(data => {  // 处理响应数据
            if (data.success) {  // 如果请求成功
                updateDashboardStats(data.data);  // 更新统计数据
                updateCharts(data.data);  // 更新图表
            } else {  // 请求失败
                console.error('[Dashboard] 加载失败:', data.message);  // 输出错误
            }
        })
        .catch(error => {  // 捕获异常
            console.error('[Dashboard] 请求异常:', error);  // 输出错误
        });

    // 加载设备列表
    loadDeviceList();  // 加载设备列表
}

/**
 * 更新仪表盘统计数据
 * @param {object} data - 统计数据
 */
function updateDashboardStats(data) {
    const devices = data.devices || {};  // 获取设备统计

    // 更新统计卡片
    document.getElementById('total-devices').textContent = devices.total || 0;  // 总设备数
    document.getElementById('online-devices').textContent = devices.online || 0;  // 在线设备数
    document.getElementById('offline-devices').textContent = devices.offline || 0;  // 离线设备数

    // TODO: 更新活动告警数
    document.getElementById('active-alerts').textContent = 0;  // 活动告警数（占位）
}

/**
 * 加载设备列表（仪表盘预览）
 */
function loadDeviceList() {
    fetch('/api/devices?per_page=5')  // 获取前5台设备
        .then(response => response.json())  // 解析JSON
        .then(data => {  // 处理响应
            if (data.success) {  // 如果成功
                displayDeviceList(data.data);  // 显示设备列表
            }
        })
        .catch(error => {  // 捕获异常
            console.error('[DeviceList] 加载失败:', error);  // 输出错误
        });
}

/**
 * 显示设备列表
 * @param {array} devices - 设备数组
 */
function displayDeviceList(devices) {
    const tbody = document.getElementById('device-list');  // 获取表格主体

    if (!devices || devices.length === 0) {  // 如果没有设备
        tbody.innerHTML = '<tr><td colspan="7" class="text-center">暂无设备数据</td></tr>';  // 显示提示
        return;  // 返回
    }

    // 生成表格行
    tbody.innerHTML = devices.map(device => `  // 生成HTML
        <tr>
            <td>${device.hostname || '未知'}</td>
            <td>${device.ip_address}</td>
            <td>${device.device_type}</td>
            <td><span class="status-badge status-${device.status}">${device.status}</span></td>
            <td>--</td>
            <td>--</td>
            <td>${formatDate(device.updated_at)}</td>
        </tr>
    `).join('');  // 拼接HTML
}

// ==================== 图表初始化 ====================

/**
 * 初始化图表
 */
function initCharts() {
    // 设备状态分布图（饼图）
    const statusCtx = document.getElementById('deviceStatusChart');  // 获取画布
    if (statusCtx) {  // 如果画布存在
        dashboardCharts.deviceStatus = new Chart(statusCtx, {  // 创建图表
            type: 'doughnut',  // 圆环图
            data: {  // 数据
                labels: ['在线', '离线', '未知'],  // 标签
                datasets: [{  // 数据集
                    data: [0, 0, 0],  // 初始数据
                    backgroundColor: ['#2ecc71', '#e74c3c', '#9fa6bc'],  // 背景色
                }]
            },
            options: {  // 配置选项
                responsive: true,  // 响应式
                plugins: {  // 插件配置
                    legend: {  // 图例
                        position: 'bottom',  // 位置：底部
                        labels: { color: '#e4e9f7' }  // 标签颜色
                    }
                }
            }
        });
    }

    // 厂商分布图（条形图）
    const vendorCtx = document.getElementById('vendorChart');  // 获取画布
    if (vendorCtx) {  // 如果画布存在
        dashboardCharts.vendor = new Chart(vendorCtx, {  // 创建图表
            type: 'bar',  // 条形图
            data: {  // 数据
                labels: [],  // 标签（空）
                datasets: [{  // 数据集
                    label: '设备数量',  // 标签
                    data: [],  // 数据（空）
                    backgroundColor: '#4a9eff',  // 背景色
                }]
            },
            options: {  // 配置选项
                responsive: true,  // 响应式
                plugins: {  // 插件配置
                    legend: { display: false }  // 隐藏图例
                },
                scales: {  // 坐标轴配置
                    x: { ticks: { color: '#e4e9f7' } },  // X轴
                    y: { ticks: { color: '#e4e9f7' } }  // Y轴
                }
            }
        });
    }
}

/**
 * 更新图表数据
 * @param {object} data - 仪表盘数据
 */
function updateCharts(data) {
    // 更新设备状态图
    if (dashboardCharts.deviceStatus && data.devices) {  // 如果图表存在
        dashboardCharts.deviceStatus.data.datasets[0].data = [  // 更新数据
            data.devices.online || 0,  // 在线数
            data.devices.offline || 0,  // 离线数
            data.devices.unknown || 0  // 未知数
        ];
        dashboardCharts.deviceStatus.update();  // 更新图表
    }

    // 更新厂商分布图
    if (dashboardCharts.vendor && data.vendor_stats) {  // 如果图表和数据存在
        dashboardCharts.vendor.data.labels = data.vendor_stats.map(v => v.vendor || '未知');  // 更新标签
        dashboardCharts.vendor.data.datasets[0].data = data.vendor_stats.map(v => v.count);  // 更新数据
        dashboardCharts.vendor.update();  // 更新图表
    }
}

// ==================== 设备管理 ====================

/**
 * 加载设备列表（完整页面）
 */
function loadDevices() {
    console.log('[Devices] 加载设备列表');  // 输出日志
    // TODO: 实现完整的设备管理页面
}

// ==================== 工具函数 ====================

/**
 * 格式化日期时间
 * @param {string} dateString - ISO日期字符串
 * @returns {string} 格式化后的日期
 */
function formatDate(dateString) {
    if (!dateString) return '--';  // 如果日期为空
    const date = new Date(dateString);  // 创建日期对象
    return date.toLocaleString('zh-CN');  // 转换为本地时间字符串
}

/**
 * 播放告警声音
 */
function playAlertSound() {
    // TODO: 添加告警声音文件
    console.log('[Alert] 播放告警声音');  // 输出日志
}

/**
 * 显示通知消息
 * @param {string} message - 消息内容
 * @param {string} type - 消息类型（success/error/warning/info）
 */
function showNotification(message, type = 'info') {
    console.log(`[Notification] ${type.toUpperCase()}: ${message}`);  // 输出日志
    // TODO: 实现通知UI组件
}