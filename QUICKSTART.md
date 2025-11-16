# AI-NET-Guard 快速启动指南

欢迎使用 **AI-NET-Guard** - 把网络交给AI，把周末留给自己！

---

## 🚀 5分钟快速启动

### Windows用户

1. **双击启动**
   ```
   双击运行 start.bat 文件
   ```

2. **访问应用**
   ```
   打开浏览器访问: http://localhost:5000
   ```

3. **完成！**
   - 系统会自动完成所有初始化
   - 创建虚拟环境
   - 安装依赖包
   - 创建数据库
   - 启动服务器

### Linux/macOS用户

1. **运行启动脚本**
   ```bash
   chmod +x start.sh
   ./start.sh
   ```

2. **访问应用**
   ```
   打开浏览器访问: http://localhost:5000
   ```

---

## ⚙️ 必要配置

首次启动后，请配置以下内容：

### 1. 配置AI API密钥

编辑 `.env` 文件：

```bash
# 硅基流动API密钥（推荐，成本低）
SILICONFLOW_API_KEY=sk-your-api-key-here
```

**获取API密钥**：
- 硅基流动：https://siliconflow.cn （推荐，国内访问快）
- OpenAI：https://platform.openai.com
- DeepSeek：https://platform.deepseek.com

### 2. 修改密钥（生产环境必须）

```bash
# 生成随机SECRET_KEY
python -c "import secrets; print(secrets.token_hex(32))"

# 将生成的密钥填入.env文件
SECRET_KEY=生成的随机密钥
```

---

## 📝 第一次使用

### 1. 添加第一台网络设备

1. 点击左侧菜单"设备管理"
2. 点击"添加设备"按钮
3. 填写设备信息：
   ```
   IP地址: 192.168.1.1
   设备类型: cisco_ios (或 huawei/h3c/fortinet等)
   SSH用户名: admin
   SSH密码: ******
   ```
4. 点击"保存"

**支持的设备类型**：
- `cisco_ios` - Cisco IOS设备
- `huawei` - 华为设备
- `h3c` - H3C设备
- `fortinet` - 飞塔防火墙
- `ruijie` - 锐捷设备
- `juniper` - Juniper设备
- `linux` - Linux服务器

### 2. 查看监控仪表盘

- 首页自动显示监控仪表盘
- 实时查看设备状态
- 查看CPU/内存/温度
- 查看告警信息

### 3. 使用AI功能（配置API密钥后）

1. **AI命令生成**
   - 用自然语言描述需求："查看所有接口状态"
   - AI自动生成对应设备命令
   - 确认后自动执行

2. **AI巡检报告**
   - 选择需要巡检的设备
   - AI自动执行巡检
   - 生成分析报告

3. **AI日志诊断**
   - 上传设备日志
   - AI自动分析问题
   - 提供解决方案

---

## 🎯 常用功能

### 设备分组管理

```
1. 点击"设备管理" > "设备分组"
2. 创建分组：核心设备/接入设备/机房A/机房B
3. 将设备分配到对应分组
```

### 设置告警阈值

编辑 `.env` 文件：

```bash
# CPU告警阈值（百分比）
ALERT_CPU_WARNING=70      # 警告阈值
ALERT_CPU_CRITICAL=90     # 严重阈值

# 内存告警阈值
ALERT_MEMORY_WARNING=80
ALERT_MEMORY_CRITICAL=95

# 温度告警阈值（摄氏度）
ALERT_TEMP_WARNING=60
ALERT_TEMP_CRITICAL=75
```

### 配置通知方式

```bash
# 邮件通知
SMTP_ENABLED=true
SMTP_SERVER=smtp.example.com
SMTP_PORT=587
SMTP_USERNAME=your-email@example.com
SMTP_PASSWORD=your-password
SMTP_TO=admin@example.com

# 钉钉机器人
DINGTALK_ENABLED=true
DINGTALK_WEBHOOK=https://oapi.dingtalk.com/robot/send?access_token=xxx

# 企业微信机器人
WECHAT_WORK_ENABLED=true
WECHAT_WORK_WEBHOOK=https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxx
```

---

## 🐛 常见问题

### Q1: 启动时提示"端口5000已被占用"

**解决方法**：

**Windows**:
```cmd
netstat -ano | findstr :5000
taskkill /PID <进程ID> /F
```

**Linux/macOS**:
```bash
lsof -ti:5000 | xargs kill -9
```

或修改端口：
```bash
# 在.env文件中修改
PORT=8000
```

### Q2: 无法连接设备（SSH超时）

**检查清单**：
- [ ] 设备IP是否可达：`ping 192.168.1.1`
- [ ] SSH端口是否正确（默认22）
- [ ] 用户名密码是否正确
- [ ] 设备是否开启SSH服务
- [ ] 防火墙是否允许连接

### Q3: AI功能无法使用

**解决方法**：
1. 检查.env文件中的API密钥是否配置
2. 检查网络连接是否正常
3. 访问"AI配置中心"测试连接
4. 查看日志：`logs/ai_net_guard.log`

### Q4: 数据库错误

**解决方法**：
```bash
# 删除旧数据库重新初始化
rm data/ai_net_guard.db
python app.py
```

---

## 📚 更多文档

- **完整文档**: 查看 [README.md](README.md)
- **部署指南**: 查看 [DEPLOYMENT.md](DEPLOYMENT.md)
- **API文档**: 访问 http://localhost:5000/api/health

---

## 🆘 获取帮助

- **GitHub Issues**: https://github.com/your-repo/ai-net-guard/issues
- **邮件支持**: support@ai-net-guard.com
- **在线文档**: https://docs.ai-net-guard.com

---

## ✅ 核心架构原则

**请严格遵守（100%）**：

1. ✅ **一行代码一行注释** - 无注释即删除
2. ✅ **每个功能单独文件/文件夹** - 禁止代码臃肿
3. ✅ **所有敏感信息必须加密存储**
4. ✅ **单文件代码量<300行**
5. ✅ **默认支持硅基流动，预留OpenAI/DeepSeek接口**
6. ✅ **页面加载≤800ms，接口响应≤200ms**
7. ✅ **向后兼容：升级只增文件，不改旧文件主逻辑**

---

## 🎉 开始你的AI运维之旅

现在你已经准备好了！开始体验AI驱动的网络运维吧！

**记住我们的口号**：

> **把网络交给AI，把周末留给自己！** 🎊

---

<div align="center">

Made with ❤️ by AI-NET-Guard Team

Version 1.0.0 | Phase1-CoreFeatures

</div>