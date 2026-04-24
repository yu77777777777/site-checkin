# 设置功能实现计划 v2

## 当前状态

设置页面 UI 已完成，但设置数据只存储在本地（`uni.getStorageSync`），部分设置项无实际功能。

## 设置项调整

### 删除
- **考勤异常通知** - 规则不明确，工地场景不需要复杂考勤规则

### 改造
- **打卡提醒** → **上班提醒** - 改为下拉选择：提前5/10/15/30分钟提醒
- **自动定位** - 改为本地存储，无需后端同步

### 新增
- **紧急联系人** - 姓名+电话，安全场景需要

### 保留（需实现后端）
- AI安全提醒 - 打卡失败时自动触发
- 检查更新 - 对接后端版本接口

---

## 最终设置项清单

### 通知设置
| 设置项 | 类型 | 存储 | 功能说明 |
|--------|------|------|----------|
| 上班提醒 | 下拉选择 | 后端 | 提前X分钟提醒打卡 |
| AI安全提醒 | 开关 | 后端 | 安全帽未佩戴时弹AI |

### 通用设置
| 设置项 | 类型 | 存储 | 功能说明 |
|--------|------|------|----------|
| 自动定位 | 开关 | 本地 | 打卡时自动获取GPS |
| 紧急联系人 | 输入框 | 后端 | 紧急情况联系 |

### 关于
| 设置项 | 类型 | 功能说明 |
|--------|------|----------|
| 检查更新 | 点击 | 调用后端版本接口对比 |
| 清除缓存 | 点击 | 前端本地清理 |

---

## 阶段一：后端 API 实现

### 1.1 数据库模型
**文件**: `backend/app/models/settings.py` (新建)

```python
class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)

    # 通知设置
    checkin_reminder_minutes = Column(Integer, default=15)  # 提前多少分钟提醒
    ai_reminder = Column(Boolean, default=True)             # AI安全提醒

    # 通用设置
    emergency_contact_name = Column(String(50))              # 紧急联系人姓名
    emergency_contact_phone = Column(String(20))             # 紧急联系人电话

    # 版本管理（后端控制）
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
```

### 1.2 用户路由
**文件**: `backend/app/routes/user.py`

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | `/api/user/settings` | 获取用户设置 |
| PUT | `/api/user/settings` | 更新用户设置 |
| GET | `/api/app/version` | 获取最新版本号（新增） |

**版本接口返回**:
```json
{
  "version": "1.0.1",
  "updateUrl": "https://example.com/app",
  "forceUpdate": false
}
```

### 1.3 数据初始化
用户注册时自动创建默认设置

---

## 阶段二：前端实现

### 2.1 设置页面改造

**通知设置**:
```vue
<!-- 上班提醒 - 改为下拉选择 -->
<picker mode="selector" :value="reminderIndex" :range="reminderOptions" @change="onReminderChange">
  <view class="setting-item">
    <text>上班提醒</text>
    <text>{{ reminderOptions[reminderIndex] }}</text>
  </view>
</picker>

<!-- AI安全提醒 - 保留开关 -->
<switch :checked="settings.aiReminder" @change="..." />
```

**通用设置**:
```vue
<!-- 新增紧急联系人 -->
<input v-model="settings.emergencyContactName" placeholder="紧急联系人姓名" />
<input v-model="settings.emergencyContactPhone" placeholder="紧急联系人电话" />
```

### 2.2 打卡提醒实现逻辑
```javascript
// 打卡页面 onLoad 时检查是否需要提醒
checkReminder() {
  const settings = uni.getStorageSync('appSettings')
  const minutes = settings.checkinReminderMinutes || 15

  // 获取上班时间（假设8:00，可配置）
  const workStart = '08:00'
  const reminderTime = new Date()
  reminderTime.setHours(8, 0 - minutes, 0)

  // 如果当前时间接近提醒时间，弹出本地通知
  if (now >= reminderTime && now < workStart) {
    uni.showToast({ title: '还有${minutes}分钟上班，记得打卡！', icon: 'none' })
  }
}
```

### 2.3 检查更新实现
```javascript
async checkUpdate() {
  try {
    const res = await request.get('/app/version')
    const currentVersion = '1.0.0'

    if (compareVersion(res.version, currentVersion) > 0) {
      uni.showModal({
        title: '发现新版本',
        content: `最新版本：${res.version}`,
        confirmText: '立即更新',
        success: () => {
          // 打开更新链接
          plus.runtime.openURL(res.updateUrl)
        }
      })
    } else {
      uni.showToast({ title: '已是最新版本', icon: 'success' })
    }
  } catch (e) {
    uni.showToast({ title: '检查更新失败', icon: 'none' })
  }
}
```

---

## 阶段三：功能生效逻辑

### 上班提醒
- 用户打开APP时检查时间
- 如果在上班前X分钟内，显示提醒Toast
- 需配合后端推送可实现更精准提醒（可选）

### AI安全提醒
- 用户打卡但安全帽检测失败时
- 自动弹出AI安全助手对话
- 由打卡页面的检测逻辑触发

### 紧急联系人
- 后端记录
- 考勤异常时可查看（管理员视角）

---

## 文件清单

### 后端
```
backend/app/models/settings.py    # 新建
backend/app/models/user.py        # 修改：关联设置
backend/app/routes/user.py        # 修改：新增settings接口
backend/app/main.py               # 修改：注册settings路由
```

### 前端
```
frontend/src/pages/settings/index.vue    # 大改
frontend/src/api/request.js             # 修改：getSettings/updateSettings
```

---

## 实施顺序

1. 后端：UserSettings 模型
2. 后端：GET/PUT `/api/user/settings` + GET `/api/app/version`
3. 前端：settings/index.vue 改造
4. 前端：request.js API对接
5. 前端：打卡提醒逻辑
6. 测试验证
