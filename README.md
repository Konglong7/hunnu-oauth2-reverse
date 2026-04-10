# 湖南师范大学统一认证平台逆向分析

> 对湖南师范大学统一身份认证系统 (`oauth2.hunnu.edu.cn`) 的登录加密方式进行逆向分析与还原。

## 逆向结论

| 项目 | 结论 |
|------|------|
| **加密方式** | 纯 Base64 编码，无额外加密 |
| **密码处理** | 明文传输（包裹在 JSON 中 Base64 编码） |
| **认证方式** | JWT Bearer Token（登录前通过 `/token` 接口获取） |
| **请求格式** | `application/x-www-form-urlencoded`，参数 `e=Base64(JSON)` |

## 登录流程

```
Step 1: GET  https://oauth2.hunnu.edu.cn/token   → 获取 JWT Token
Step 2: 构造 JSON → Base64 编码
Step 3: POST https://oauth2.hunnu.edu.cn/login    → 携带 Token 登录
```

### 请求体构造

```
JSON对象 → JSON.stringify → Base64编码 → URL编码 → e=编码结果
```

JSON 结构：
```json
{
  "client_id": "65faa994-e78c-466e-be10-583795ed261d",
  "redirect_uri": "https://front.hunnu.edu.cn/oauth2/callback?redirect=%2Findex",
  "state": "portal",
  "mode": "password",
  "identity": "学号",
  "password": "明文密码"
}
```

### 关键请求头

```
Authorization: Bearer {Step1获取的JWT}
Content-Type: application/x-www-form-urlencoded
```

## 快速开始

### 1. 安装依赖

```bash
pip install requests
```

### 2. 运行验证

```bash
python hunnu_login.py
```

脚本会先执行本地编码验证（对比抓包数据），然后提示输入学号密码进行在线测试。

### 3. 在代码中调用

```python
from hunnu_login import HunnuLogin

client = HunnuLogin()
result = client.login("你的学号", "你的密码")
print(result)
```

登录成功返回：
```json
{"state": true, "data": {"transfer": "https://..."}}
```

登录失败返回：
```json
{"state": false, "code": "error", "message": "密码错误，请重新输入！"}
```

## 验证逆向是否成功

运行脚本后，观察输出：

```
==================================================
  湖南师范大学统一认证 - 逆向验证 & 模拟登录
==================================================

[验证] 本地编码 vs 抓包数据:
  [PASS] Case 1: identity=123123
  [PASS] Case 2: identity=123456789
[OK] 编码验证全部通过!
```

- **`[PASS]`** = 本地编码与浏览器抓包数据完全一致，逆向成功
- **`[FAIL]`** = 编码不匹配（正常情况不会出现）

在线测试时，如果返回 `密码错误` 等业务错误（而非网络/格式错误），也说明请求构造正确。

## 项目结构

```
├── hunnu_login.py   # 核心脚本：加密还原 + 模拟登录 + 验证
└── README.md        # 本文件
```

## 逆向分析过程

1. **获取前端 JS**：访问登录页 `login.hunnu.edu.cn`，提取 JS 文件 `login-Dh4nMFqf.js`
2. **定位登录逻辑**：在 `submitAsync()` 方法中找到明文密码组装 JSON 的代码
3. **追踪 HTTP 客户端**：在 `index-aGAOYiXc.js` 中找到 `xi.postAsync()` 方法
4. **确认编码方式**：发现使用 `js-base64` 库的 `Base64.encode(JSON.stringify(data))`
5. **Token 获取**：登录前先 GET `/token` 获取 JWT Bearer Token
6. **验证还原**：用两组抓包数据与本地编码对比，100% 匹配

## 声明

本项目仅供学习交流，请勿用于非法用途。
