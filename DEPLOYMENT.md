# AI-NET-Guard 部署指南

本文档提供 AI-NET-Guard 的详细部署说明，包括开发环境、生产环境和容器化部署。

---

## 📋 目录

- [开发环境部署](#开发环境部署)
- [生产环境部署](#生产环境部署)
- [Docker部署](#docker部署)
- [性能优化](#性能优化)
- [安全加固](#安全加固)
- [监控与日志](#监控与日志)
- [备份与恢复](#备份与恢复)
- [故障排查](#故障排查)

---

## 🛠️ 开发环境部署

### 快速启动

#### Windows系统

1. 双击运行 `start.bat` 脚本
2. 脚本会自动：
   - 检查Python环境
   - 创建虚拟环境
   - 安装依赖
   - 创建配置文件
   - 启动应用
3. 访问 http://localhost:5000

#### Linux/macOS系统

```bash
# 添加执行权限
chmod +x start.sh

# 运行启动脚本
./start.sh
```

### 手动部署步骤

#### 1. 环境准备

```bash
# 检查Python版本（需要3.9+）
python --version
# 或
python3 --version

# 克隆项目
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
# 升级pip
pip install --upgrade pip

# 安装项目依赖
pip install -r requirements.txt
```

#### 4. 配置环境变量

```bash
# 复制配置模板
cp .env.example .env

# 编辑配置文件（至少配置SECRET_KEY和AI API密钥）
vim .env  # 或使用其他编辑器
```

**必须配置的项**：
```bash
SECRET_KEY=生成一个随机字符串
SILICONFLOW_API_KEY=你的硅基流动API密钥
```

#### 5. 初始化数据库

```bash
# 运行应用时会自动创建数据库
python app.py
```

#### 6. 访问应用

打开浏览器访问：http://localhost:5000

---

## 🚀 生产环境部署

### 使用 Gunicorn + Nginx

#### 1. 安装生产服务器

```bash
# 安装Gunicorn（WSGI服务器）
pip install gunicorn gevent

# 安装Nginx（反向代理）
# Ubuntu/Debian
sudo apt-get install nginx

# CentOS/RHEL
sudo yum install nginx
```

#### 2. 创建Gunicorn配置

创建 `gunicorn_config.py`：

```python
# -*- coding: utf-8 -*-
"""Gunicorn配置文件"""

# 绑定地址和端口
bind = "127.0.0.1:5000"

# 工作进程数（推荐：CPU核心数 * 2 + 1）
workers = 5

# 工作模式（gevent支持WebSocket）
worker_class = "gevent"

# 每个worker的协程数
worker_connections = 1000

# 超时时间（秒）
timeout = 120

# 守护进程
daemon = False

# 日志文件
accesslog = "logs/gunicorn_access.log"
errorlog = "logs/gunicorn_error.log"
loglevel = "info"

# PID文件
pidfile = "gunicorn.pid"
```

#### 3. 启动Gunicorn

```bash
# 前台运行
gunicorn -c gunicorn_config.py "app:socketio"

# 后台运行
gunicorn -c gunicorn_config.py "app:socketio" --daemon

# 停止服务
kill $(cat gunicorn.pid)
```

#### 4. 配置Nginx反向代理

创建 `/etc/nginx/sites-available/ai-net-guard`：

```nginx
upstream ai_net_guard {
    server 127.0.0.1:5000;
}

server {
    listen 80;
    server_name your-domain.com;  # 修改为你的域名

    # SSL配置（可选，推荐）
    # listen 443 ssl;
    # ssl_certificate /path/to/cert.pem;
    # ssl_certificate_key /path/to/key.pem;

    # 访问日志
    access_log /var/log/nginx/ai-net-guard-access.log;
    error_log /var/log/nginx/ai-net-guard-error.log;

    # 静态文件
    location /static {
        alias /path/to/ai-net-guard/static;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # WebSocket支持
    location /socket.io {
        proxy_pass http://ai_net_guard;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # 应用代理
    location / {
        proxy_pass http://ai_net_guard;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # 超时设置
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
}
```

#### 5. 启用Nginx配置

```bash
# 创建软链接
sudo ln -s /etc/nginx/sites-available/ai-net-guard /etc/nginx/sites-enabled/

# 测试配置
sudo nginx -t

# 重启Nginx
sudo systemctl restart nginx
```

#### 6. 设置系统服务（Systemd）

创建 `/etc/systemd/system/ai-net-guard.service`：

```ini
[Unit]
Description=AI-NET-Guard Network Monitoring Platform
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/path/to/ai-net-guard
Environment="PATH=/path/to/ai-net-guard/venv/bin"
ExecStart=/path/to/ai-net-guard/venv/bin/gunicorn -c gunicorn_config.py "app:socketio"
ExecReload=/bin/kill -s HUP $MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
# 重新加载systemd配置
sudo systemctl daemon-reload

# 启动服务
sudo systemctl start ai-net-guard

# 设置开机自启
sudo systemctl enable ai-net-guard

# 查看服务状态
sudo systemctl status ai-net-guard
```

---

## 🐳 Docker部署

### 创建Dockerfile

创建 `Dockerfile`：

```dockerfile
FROM python:3.9-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目文件
COPY . .

# 创建必要的目录
RUN mkdir -p data logs reports config

# 暴露端口
EXPOSE 5000

# 启动命令
CMD ["gunicorn", "-c", "gunicorn_config.py", "app:socketio"]
```

### 创建docker-compose.yml

```yaml
version: '3.8'

services:
  ai-net-guard:
    build: .
    container_name: ai-net-guard
    restart: unless-stopped
    ports:
      - "5000:5000"
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
      - ./reports:/app/reports
      - ./config:/app/config
    environment:
      - FLASK_ENV=production
      - SECRET_KEY=${SECRET_KEY}
      - SILICONFLOW_API_KEY=${SILICONFLOW_API_KEY}
    env_file:
      - .env
```

### 启动Docker容器

```bash
# 构建镜像
docker-compose build

# 启动容器
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止容器
docker-compose down
```

---

## ⚡ 性能优化

### 1. 数据库优化

```python
# 定期清理旧数据
# 创建定时任务清理30天前的监控数据
from datetime import datetime, timedelta

cutoff_date = datetime.utcnow() - timedelta(days=30)
MonitoringData.query.filter(MonitoringData.collected_at < cutoff_date).delete()
db.session.commit()
```

### 2. 缓存优化

```bash
# 安装Redis缓存
pip install redis flask-caching

# 配置Flask-Caching
# 在config.py中添加：
CACHE_TYPE = "redis"
CACHE_REDIS_URL = "redis://localhost:6379/0"
```

### 3. 并发优化

```python
# 在config.py中调整并发参数
MAX_CONCURRENT_CONNECTIONS = 100  # 增加并发连接数
```

---

## 🔒 安全加固

### 1. 修改默认密钥

```bash
# 生成随机SECRET_KEY
python -c "import secrets; print(secrets.token_hex(32))"

# 将生成的密钥填入.env文件
SECRET_KEY=生成的随机密钥
```

### 2. 启用HTTPS

```bash
# 使用Let's Encrypt免费SSL证书
sudo apt-get install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### 3. 防火墙配置

```bash
# Ubuntu/Debian
sudo ufw allow 22/tcp   # SSH
sudo ufw allow 80/tcp   # HTTP
sudo ufw allow 443/tcp  # HTTPS
sudo ufw enable

# CentOS/RHEL
sudo firewall-cmd --permanent --add-service=ssh
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https
sudo firewall-cmd --reload
```

### 4. 限制访问IP（可选）

在Nginx配置中添加：

```nginx
location / {
    # 只允许特定IP访问
    allow 192.168.1.0/24;
    deny all;

    proxy_pass http://ai_net_guard;
    # ... 其他配置
}
```

---

## 📊 监控与日志

### 日志配置

日志文件位置：
- 应用日志：`logs/ai_net_guard.log`
- Gunicorn访问日志：`logs/gunicorn_access.log`
- Gunicorn错误日志：`logs/gunicorn_error.log`
- Nginx访问日志：`/var/log/nginx/ai-net-guard-access.log`
- Nginx错误日志：`/var/log/nginx/ai-net-guard-error.log`

### 日志轮转

创建 `/etc/logrotate.d/ai-net-guard`：

```
/path/to/ai-net-guard/logs/*.log {
    daily
    rotate 7
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
    postrotate
        systemctl reload ai-net-guard > /dev/null
    endscript
}
```

---

## 💾 备份与恢复

### 备份策略

```bash
#!/bin/bash
# backup.sh - 备份脚本

BACKUP_DIR="/backup/ai-net-guard"
DATE=$(date +%Y%m%d_%H%M%S)

# 创建备份目录
mkdir -p $BACKUP_DIR

# 备份数据库
cp data/ai_net_guard.db $BACKUP_DIR/ai_net_guard_$DATE.db

# 备份配置文件
cp .env $BACKUP_DIR/.env_$DATE
cp config/encryption.key $BACKUP_DIR/encryption_$DATE.key

# 备份报告文件
tar -czf $BACKUP_DIR/reports_$DATE.tar.gz reports/

# 删除30天前的备份
find $BACKUP_DIR -name "*.db" -mtime +30 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete

echo "备份完成: $DATE"
```

### 设置定时备份

```bash
# 添加到crontab
crontab -e

# 每天凌晨2点执行备份
0 2 * * * /path/to/ai-net-guard/backup.sh
```

### 恢复数据

```bash
# 停止服务
sudo systemctl stop ai-net-guard

# 恢复数据库
cp /backup/ai-net-guard/ai_net_guard_20250115_020000.db data/ai_net_guard.db

# 恢复配置
cp /backup/ai-net-guard/.env_20250115_020000 .env
cp /backup/ai-net-guard/encryption_20250115_020000.key config/encryption.key

# 启动服务
sudo systemctl start ai-net-guard
```

---

## 🐛 故障排查

### 检查服务状态

```bash
# 检查Gunicorn进程
ps aux | grep gunicorn

# 检查Nginx状态
sudo systemctl status nginx

# 检查应用日志
tail -f logs/ai_net_guard.log

# 检查错误日志
tail -f logs/gunicorn_error.log
```

### 常见问题

1. **端口被占用**
```bash
# 查看端口占用
sudo netstat -tlnp | grep 5000
# 或
sudo lsof -i :5000

# 杀死占用进程
sudo kill -9 <PID>
```

2. **权限问题**
```bash
# 修改文件所有者
sudo chown -R www-data:www-data /path/to/ai-net-guard

# 修改文件权限
chmod 755 /path/to/ai-net-guard
chmod 640 .env
chmod 600 config/encryption.key
```

3. **数据库锁定**
```bash
# 检查数据库文件
ls -lh data/ai_net_guard.db

# 删除数据库锁
rm -f data/ai_net_guard.db-journal
```

---

## 📞 技术支持

如需帮助，请：
- 查看 [README.md](README.md) 文档
- 提交 [Issue](https://github.com/your-repo/ai-net-guard/issues)
- 发送邮件至 support@ai-net-guard.com

---

**把网络交给AI，把周末留给自己！**