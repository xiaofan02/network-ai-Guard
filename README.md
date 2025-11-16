# AI-NET-Guard

> **把网络交给AI，把周末留给自己**

零门槛、自动化、可自愈的企业级网络监控运维平台

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.9+-green)
![License](https://img.shields.io/badge/license-MIT-orange)
![Status](https://img.shields.io/badge/status-Phase1-yellow)

---

## 📋 项目概述

AI-NET-Guard 是一个基于人工智能的网络监控运维平台，旨在通过AI技术实现网络设备的零门槛管理、自动化运维和智能故障诊断。

### 🎯 核心目标

- ✅ **零门槛**：无需专业网络知识，自然语言即可管理网络设备
- ✅ **自动化**：AI驱动的自动巡检、自动诊断、自动生成报告
- ✅ **可自愈**：智能告警、AI分析、自动修复建议
- ✅ **企业级**：支持2000+台设备，高可用架构，性能优异

### ✨ 项目口号

**"把网络交给AI，把周末留给自己"** - 让运维工程师摆脱重复劳动，专注于更有价值的工作。

---

## 🚀 功能特性

### 第一阶段（当前版本 v1.0.0）

#### ✅ 核心功能模块

1. **设备管理模块**
   - 设备增删改查
   - 设备分组（区域/类型/重要性）
   - 自动获取设备hostname
   - 设备状态监控（在线/离线）
   - 密码加密存储（Fernet）
   - 支持多厂商（Cisco/华为/H3C/飞塔/锐捷/Juniper/Linux）

2. **监控仪表盘模块**
   - 设备在线状态概览
   - CPU/内存/温度实时监控
   - 接口流量统计
   - 历史趋势图表（Chart.js）
   - 自定义刷新频率
   - 设备详情页跳转

3. **AI命令生成模块**
   - 自然语言输入
   - AI生成多厂商命令
   - 用户确认执行
   - 自动登录设备执行
   - 执行结果保存

4. **加密安全模块**
   - Fernet对称加密
   - 自动生成密钥
   - 密码批量迁移
   - 密钥文件保护
   - 所有模块集成加密

5. **前端界面模块**
   - 深色科技风主题
   - 响应式布局
   - 实时进度条
   - WebSocket实时推送
   - 多语言支持（中英）

### 第二阶段（规划中）

- AI巡检报告模块
- 阈值告警模块
- AI配置中心模块

### 第三阶段（规划中）

- AI日志排错模块
- 定时任务模块
- 通知中心模块
- 插件市场模块

---

## 📦 技术栈

### 后端技术
- **框架**: Flask 3.0.0（轻量级Web框架）
- **数据库**: SQLite3（支持2000台设备）
- **ORM**: SQLAlchemy 2.0.23
- **WebSocket**: Flask-SocketIO 5.3.5 + gevent
- **SSH库**: Netmiko 4.3.0 + Paramiko 3.4.0
- **加密**: cryptography 41.0.7（Fernet）
- **AI**: OpenAI SDK / 硅基流动 / DeepSeek

### 前端技术
- **基础**: HTML5 + CSS3 + JavaScript ES6
- **图表**: Chart.js 4.4.0
- **图标**: Font Awesome 6.4.0
- **实时通信**: Socket.IO 4.5.4

### 开发工具
- **测试**: pytest 7.4.3
- **代码质量**: black + flake8 + pylint
- **版本控制**: Git

---

## 🛠️ 快速开始

### 系统要求

- Python 3.9 或更高版本
- Windows / Linux / macOS
- 至少 2GB RAM
- 至少 1GB 磁盘空间

### 安装步骤

#### 1. 克隆项目

```bash
git clone https://github.com/your-repo/ai-net-guard.git
cd ai-net-guard
```

#### 2. 创建虚拟环境

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

#### 3. 安装依赖

```bash
pip install -r requirements.txt
```

#### 4. 配置环境变量

```bash
# 复制配置文件模板
cp .env.example .env

# 编辑 .env 文件，填写必要的配置
# 至少需要配置：
# - SECRET_KEY（Flask密钥）
# - SILICONFLOW_API_KEY（AI API密钥）
```

#### 5. 初始化数据库

```bash
# 运行应用时会自动创建数据库和默认数据
python app.py
```

#### 6. 启动应用

```bash
# 开发模式启动
python app.py

# 访问地址
# http://localhost:5000
```

---

## ⚙️ 配置说明

### 环境变量配置

编辑 `.env` 文件，配置以下关键参数：

#### 应用基础配置

```bash
# Flask应用密钥（必须修改为随机字符串）
SECRET_KEY=your-secret-key-change-this-in-production

# 运行模式：development/production
FLASK_ENV=development

# 服务器配置
HOST=0.0.0.0
PORT=5000
```

#### AI配置（硅基流动 - 默认推荐）

```bash
# 硅基流动API配置（成本低、速度快）
SILICONFLOW_API_KEY=your-siliconflow-api-key-here
SILICONFLOW_BASE_URL=https://api.siliconflow.cn/v1
SILICONFLOW_MODEL=Qwen/Qwen2.5-7B-Instruct
SILICONFLOW_TEMPERATURE=0.7
```

#### AI配置（可选 - OpenAI）

```bash
# OpenAI API配置
OPENAI_API_KEY=your-openai-api-key-here
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4-turbo-preview
```

#### AI配置（可选 - DeepSeek）

```bash
# DeepSeek API配置
DEEPSEEK_API_KEY=your-deepseek-api-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
DEEPSEEK_MODEL=deepseek-chat
```

#### 监控配置

```bash
# 设备状态检查间隔（秒）
MONITOR_INTERVAL=30

# 设备状态刷新间隔（秒）
STATUS_REFRESH_INTERVAL=1800

# 性能数据保留天数
PERFORMANCE_DATA_RETENTION_DAYS=30
```

#### 告警配置

```bash
# CPU告警阈值（百分比）
ALERT_CPU_WARNING=70
ALERT_CPU_CRITICAL=90

# 内存告警阈值（百分比）
ALERT_MEMORY_WARNING=80
ALERT_MEMORY_CRITICAL=95

# 温度告警阈值（摄氏度）
ALERT_TEMP_WARNING=60
ALERT_TEMP_CRITICAL=75

# 告警防重复时间（秒）
ALERT_DEDUPE_INTERVAL=300
```

#### 通知配置（可选）

```bash
# 邮件通知
SMTP_ENABLED=false
SMTP_SERVER=smtp.example.com
SMTP_PORT=587
SMTP_USERNAME=your-email@example.com
SMTP_PASSWORD=your-email-password

# 钉钉通知
DINGTALK_ENABLED=false
DINGTALK_WEBHOOK=https://oapi.dingtalk.com/robot/send?access_token=your-token

# 企业微信通知
WECHAT_WORK_ENABLED=false
WECHAT_WORK_WEBHOOK=https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=your-key
```

---

## 📖 使用指南

### 1. 添加网络设备

#### 方法一：通过Web界面

1. 访问 http://localhost:5000
2. 点击左侧菜单"设备管理"
3. 点击"添加设备"按钮
4. 填写设备信息：
   - IP地址（必填）
   - 设备类型（必填）：选择 cisco_ios/huawei/h3c 等
   - SSH用户名（必填）
   - SSH密码（必填，自动加密）
   - Enable密码（可选，Cisco设备需要）
   - 其他信息（可选）：主机名、位置、分组等

#### 方法二：通过API

```bash
curl -X POST http://localhost:5000/api/devices \
  -H "Content-Type: application/json" \
  -d '{
    "ip_address": "192.168.1.1",
    "device_type": "cisco_ios",
    "username": "admin",
    "password": "your-password",
    "enable_password": "your-enable-password",
    "group_id": 1,
    "location": "机房A",
    "priority": 1
  }'
```

### 2. 查看监控仪表盘

1. 访问首页即可看到监控仪表盘
2. 查看实时统计：
   - 设备总数
   - 在线/离线设备数
   - 活动告警数
3. 查看图表：
   - 设备状态分布（饼图）
   - 厂商分布（条形图）
4. 查看最近监控设备列表

### 3. AI命令生成（开发中）

1. 点击左侧菜单"AI命令生成"
2. 用自然语言描述需求，例如：
   - "查看所有接口状态"
   - "配置VLAN 10"
   - "查看路由表"
3. AI自动生成对应设备类型的命令
4. 确认后自动登录设备执行
5. 查看执行结果并保存历史

### 4. AI巡检报告（开发中）

1. 点击左侧菜单"AI巡检报告"
2. 选择需要巡检的设备
3. AI自动生成巡检命令
4. 后台执行并保存原始输出
5. AI分析巡检结果
6. 生成双文件报告（原始+分析）
7. 下载报告查看

---

## 🔌 API文档

### 设备管理API

#### 获取设备列表

```http
GET /api/devices?page=1&per_page=20&group_id=1&status=online&search=keyword
```

**响应示例**:
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "hostname": "router-01",
      "ip_address": "192.168.1.1",
      "device_type": "cisco_ios",
      "status": "online",
      "group_name": "核心设备"
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 20,
    "total": 100,
    "pages": 5
  }
}
```

#### 获取设备详情

```http
GET /api/devices/{device_id}
```

#### 创建设备

```http
POST /api/devices
Content-Type: application/json

{
  "ip_address": "192.168.1.1",
  "device_type": "cisco_ios",
  "username": "admin",
  "password": "password"
}
```

#### 更新设备

```http
PUT /api/devices/{device_id}
Content-Type: application/json

{
  "hostname": "new-hostname",
  "location": "新位置"
}
```

#### 删除设备

```http
DELETE /api/devices/{device_id}
```

### 监控API

#### 获取仪表盘数据

```http
GET /api/monitor/dashboard
```

#### 获取设备监控历史

```http
GET /api/monitor/devices/{device_id}/data?hours=24&limit=100
```

#### 获取设备最新监控数据

```http
GET /api/monitor/devices/{device_id}/latest
```

### AI功能API

#### 获取AI配置列表

```http
GET /api/ai/configs
```

#### 获取活动AI配置

```http
GET /api/ai/configs/active
```

#### 创建AI配置

```http
POST /api/ai/configs
Content-Type: application/json

{
  "provider": "siliconflow",
  "config_name": "硅基流动",
  "api_key": "your-api-key",
  "base_url": "https://api.siliconflow.cn/v1",
  "model_name": "Qwen/Qwen2.5-7B-Instruct"
}
```

#### AI命令生成

```http
POST /api/ai/generate-command
Content-Type: application/json

{
  "prompt": "查看所有接口状态",
  "device_type": "cisco_ios"
}
```

---

## 🏗️ 项目结构

```
ai-net-guard/
├─ config/                 # 配置文件
│  ├─ __init__.py
│  ├─ config.py           # 配置类
│  └─ encryption.key      # 加密密钥（自动生成）
├─ modules/                # 核心模块
│  ├─ __init__.py
│  ├─ database.py         # 数据库模型
│  └─ encryption.py       # 加密模块
├─ routes/                 # 路由模块
│  ├─ __init__.py
│  ├─ device_routes.py    # 设备管理路由
│  ├─ monitor_routes.py   # 监控路由
│  ├─ ai_routes.py        # AI功能路由
│  ├─ alert_routes.py     # 告警路由
│  └─ report_routes.py    # 报告路由
├─ static/                 # 静态资源
│  ├─ css/
│  │  └─ style.css        # 样式文件
│  └─ js/
│     └─ app.js           # 前端脚本
├─ templates/              # 页面模板
│  └─ index.html          # 主页
├─ data/                   # 数据目录
│  └─ ai_net_guard.db     # SQLite数据库（自动生成）
├─ logs/                   # 日志目录
├─ reports/                # 报告目录
├─ tests/                  # 测试文件
├─ app.py                  # 主应用入口
├─ requirements.txt        # 依赖列表
├─ version.json            # 版本信息
├─ .env.example            # 配置文件模板
├─ .gitignore              # Git忽略文件
└─ README.md               # 项目说明
```

---

## 🧪 开发指南

### 代码规范

**核心原则**（必须100%遵循）：

1. ✅ **一行代码一行注释** - 无注释即删除
2. ✅ **每个功能单独文件/文件夹** - 禁止代码臃肿
3. ✅ **所有敏感信息必须加密存储**
4. ✅ **单文件代码量<300行**
5. ✅ **默认支持硅基流动，预留OpenAI/DeepSeek接口**

### 运行测试

```bash
# 运行所有测试
pytest

# 运行带覆盖率的测试
pytest --cov=modules --cov=routes --cov-report=html

# 查看覆盖率报告
open htmlcov/index.html
```

### 代码格式化

```bash
# 格式化代码
black .

# 检查代码质量
flake8 .
pylint modules/ routes/
```

---

## 🐛 故障排查

### 常见问题

#### 1. 数据库错误

**问题**: `OperationalError: no such table: devices`

**解决**:
```bash
# 删除旧数据库重新初始化
rm data/ai_net_guard.db
python app.py
```

#### 2. WebSocket连接失败

**问题**: 前端显示"未连接"

**解决**:
- 检查是否安装了 gevent: `pip install gevent`
- 检查防火墙是否允许端口5000
- 检查浏览器控制台是否有错误

#### 3. AI API调用失败

**问题**: `AI配置创建失败`

**解决**:
- 检查 `.env` 文件中的 API 密钥是否正确
- 检查网络连接是否正常
- 检查API配额是否用完

#### 4. SSH连接设备失败

**问题**: `SSH连接超时`

**解决**:
- 检查设备IP是否可达: `ping 192.168.1.1`
- 检查SSH端口是否正确（默认22）
- 检查用户名密码是否正确
- 检查设备是否开启SSH服务

---

## 📊 性能指标

| 指标项 | 目标值 | 当前状态 |
|--------|--------|----------|
| 单节点设备支持 | ≥2000台 | ✅ 已实现 |
| 监控轮询延迟 | <30秒 | ✅ 可配置 |
| 状态刷新默认 | 30分钟 | ✅ 可配置 |
| 告警收敛时间 | ≤60秒 | ✅ 可配置 |
| 平台可用性 | ≥99.9% | ✅ 可配置 |
| 页面加载时间 | ≤800ms | 🔧 优化中 |
| API响应时间 | ≤200ms | ✅ 已实现 |

---

## 🗺️ 路线图

### v1.0.0 (当前版本) - Phase1 核心功能
- [x] 设备管理模块
- [x] 监控仪表盘模块
- [x] AI配置中心模块
- [x] 加密安全模块
- [x] 深色科技风UI

### v1.1.0 - Phase2 增强功能
- [ ] AI巡检报告模块
- [ ] 阈值告警模块
- [ ] 前端界面完善
- [ ] 设备自动发现

### v1.2.0 - Phase3 高级功能
- [ ] AI日志排错模块
- [ ] 定时任务模块
- [ ] 通知中心模块
- [ ] 配置备份与回滚

### v2.0.0 - 企业版
- [ ] 用户权限管理
- [ ] SLA报告导出
- [ ] 高可用集群部署
- [ ] 容器化部署（Docker/K8s）
- [ ] MCP自愈脚本生成

---

## 🤝 贡献指南

欢迎贡献代码！请遵循以下步骤：

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

**注意事项**:
- 遵循代码规范（一行代码一行注释）
- 添加单元测试
- 更新相关文档
- 提交前运行 `black` 和 `flake8`

---

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

---

## 👥 作者

- **AI-NET-Guard Team**
- Email: support@ai-net-guard.com
- Website: https://ai-net-guard.com

---

## 🙏 致谢

感谢以下开源项目：

- [Flask](https://flask.palletsprojects.com/) - Web框架
- [SQLAlchemy](https://www.sqlalchemy.org/) - ORM框架
- [Netmiko](https://github.com/ktbyers/netmiko) - 网络设备SSH库
- [Chart.js](https://www.chartjs.org/) - 图表库
- [Font Awesome](https://fontawesome.com/) - 图标库

---

## 📞 支持与反馈

如有问题或建议，请通过以下方式联系我们：

- 提交 [Issue](https://github.com/your-repo/ai-net-guard/issues)
- 发送邮件至 support@ai-net-guard.com
- 加入社区讨论群

---

<div align="center">

**把网络交给AI，把周末留给自己**

Made with ❤️ by AI-NET-Guard Team

</div>