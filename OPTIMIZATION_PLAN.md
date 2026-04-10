# 工地打卡小程序优化计划

**制定日期**: 2026-04-10
**版本**: v1.0

---

## 目录

1. [需求总结](#需求总结)
2. [首页重构 - 免登录体验](#首页重构---免登录体验)
3. [登录弹窗组件化](#登录弹窗组件化)
4. [图标替换 - Lucide](#图标替换---lucide)
5. [个人中心页面丰富化](#个人中心页面丰富化)
6. [人脸识别界面优化](#人脸识别界面优化)
7. [操作路径优化](#操作路径优化)
8. [实施顺序与里程碑](#实施顺序与里程碑)
9. [文件修改清单](#文件修改清单)

---

## 需求总结

| # | 需求 | 优先级 | 状态 |
|---|------|--------|------|
| 1 | 保留配色和按钮质感 | P0 | 保持不变 |
| 2 | 解决页面空荡问题 | P0 | 待优化 |
| 3 | 免登录体验（首页→打卡→登录弹窗） | P0 | 待实现 |
| 4 | 替换图标（Lucide） | P1 | 待实现 |
| 5 | 学习大厂优化格局和反馈 | P1 | 待实现 |
| 6 | 人脸识别界面优化 | P1 | 待实现 |
| 7 | 创新想法 | P2 | 待定 |
| 8 | 优化操作路径 | P0 | 待优化 |

---

## 首页重构 - 免登录体验

### 目标
用户进入小程序直接看到打卡页，无需登录即可浏览。点击打卡时才弹出登录框。

### 新流程
```
用户进入小程序
    ↓
直接显示「打卡页」（无 Token 状态）
    ↓
用户点击「上班打卡」按钮
    ↓
检测到未登录 → 弹出「登录弹窗」
    ↓
登录成功后 → 自动执行打卡
```

### 修改文件
- `frontend/src/pages/checkin/index.vue` - 主逻辑修改
- `frontend/src/pages/index/index.vue` - 删除启动页或保留闪屏

### 关键代码变更

```javascript
// checkin/index.vue - handleCheckin 方法改造
handleCheckin() {
    // 检查登录状态
    const token = uni.getStorageSync('token');

    if (!token) {
        // 未登录 → 弹出登录弹窗
        this.showLoginModal = true;
        // 记住要执行的打卡类型
        this.pendingCheckType = this.buttonText === '上班打卡' ? 'in' : 'out';
        return;
    }

    // 已登录 → 执行原有打卡流程
    this.openFaceModal();
}
```

---

## 登录弹窗组件化

### 目标
将 `/pages/login/index.vue` 转换为一个可在任意页面弹出的 Modal 组件。

### 新组件
```
frontend/src/components/LoginModal.vue
```

### 组件接口
```javascript
// 组件属性
props: {
    show: Boolean,           // 是否显示
    mode: String,            // 'login' | 'register'
    successRedirect: String,  // 成功后的跳转路径（可选）
    autoCheckin: Boolean,    // 登录成功后是否触发打卡
    checkinType: String      // 'in' | 'out' 自动打卡的类型
}

// 组件事件
 emits: ['close', 'success']
```

### 登录成功后的逻辑
```javascript
// LoginModal.vue - 登录成功处理
async doLogin() {
    // ... 原有登录逻辑

    // 保存 token
    uni.setStorageSync('token', res.token);
    uni.setStorageSync('userInfo', res.user);

    // 通知父组件
    this.$emit('success');

    // 如果需要自动打卡
    if (this.autoCheckin) {
        uni.$emit('do-checkin', { type: this.checkinType });
    }

    this.$emit('close');
}
```

### checkin 页面的集成
```html
<!-- checkin/index.vue -->
<template>
    <view class="container">
        <!-- 原有内容... -->

        <!-- 登录弹窗 -->
        <LoginModal
            :show="showLoginModal"
            :auto-checkin="true"
            :checkin-type="pendingCheckType"
            @close="showLoginModal = false"
            @success="onLoginSuccess"
        />
    </view>
</template>
```

---

## 图标替换 - Lucide

### 图标库选择
**Lucide Icons** - 现代、简洁、线条细腻

官网: https://lucide.dev/
NPM: `lucide-static` (支持 SVG 图标)

### 替换对照表

| 页面 | 当前图标 | Lucide 图标名 | SVG 颜色 |
|------|---------|--------------|---------|
| profile | 📷 | `Camera` | `#D97757` |
| profile | 📝 | `FileText` | `#D97757` |
| profile | ❓ | `HelpCircle` | `#D97757` |
| profile | 🚪 | `LogIn` | `#e74c3c` |
| checkin | 🤖 | `Bot` | `#667EEA` |
| checkin | ⚠️ | `AlertTriangle` | `#faad14` |
| checkin | ⟳ | `RotateCcw` | `#999999` |
| tabBar | (图片) | `Clock` | - |

### 实现方式
uni-app 支持使用 `iconfont` 或直接引入 SVG。为了简化，选用 **iconfont 方式**：

1. 在 [iconfont.cn](https://www.iconfont.cn) 创建项目，添加 Lucide 图标
2. 下载图标字体文件到 `frontend/static/fonts/`
3. 在 `App.vue` 或 `uni.scss` 中引入

### iconfont 配置示例
```scss
/* uni.scss */
@font-face {
    font-family: 'LucideIcons';
    src: url('/static/fonts/lucide.woff2') format('woff2');
}

.icon {
    font-family: 'LucideIcons' !important;
    font-size: 20px;
    font-style: normal;
}

/* 图标对应的 class */
.icon-camera::before { content: '\e001'; }
.icon-file-text::before { content: '\e002'; }
.icon-help-circle::before { content: '\e003'; }
.icon-log-in::before { content: '\e004'; }
```

---

## 个人中心页面丰富化

### 当前问题
- 页面过于空旷
- 只有用户信息 + 统计 + 4个菜单项

### 优化方案

#### 1. 新增「快捷操作卡片」
```vue
<!-- 快捷操作 - 2x2 网格 -->
<view class="quick-actions">
    <view class="action-card" @click="goToFaceRegister">
        <view class="action-icon">
            <text class="icon icon-camera"></text>
        </view>
        <text class="action-text">人脸录入</text>
        <text class="action-status" :class="{ done: faceRegistered }">
            {{ faceRegistered ? '已完成' : '未录入' }}
        </text>
    </view>

    <view class="action-card" @click="goToRecord">
        <view class="action-icon">
            <text class="icon icon-calendar"></text>
        </view>
        <text class="action-text">打卡记录</text>
        <text class="action-hint">查看历史</text>
    </view>

    <view class="action-card" @click="goToHelp">
        <view class="action-icon">
            <text class="icon icon-help-circle"></text>
        </view>
        <text class="action-text">帮助中心</text>
        <text class="action-hint">常见问题</text>
    </view>

    <view class="action-card" @click="goToSettings">
        <view class="action-icon">
            <text class="icon icon-settings"></text>
        </view>
        <text class="action-text">设置</text>
        <text class="action-hint">偏好设置</text>
    </view>
</view>
```

#### 2. 新增「今日打卡状态卡片」
```vue
<!-- 今日打卡状态 -->
<view class="today-status-card">
    <view class="status-header">
        <text class="status-title">今日打卡</text>
        <text class="status-date">{{ todayDate }}</text>
    </view>
    <view class="status-body">
        <view class="status-item">
            <text class="status-label">上班</text>
            <text class="status-time" :class="{ done: todayOnTime }">
                {{ todayOnTime || '--:--' }}
            </text>
        </view>
        <view class="status-divider"></view>
        <view class="status-item">
            <text class="status-label">下班</text>
            <text class="status-time" :class="{ done: todayOffTime }">
                {{ todayOffTime || '--:--' }}
            </text>
        </view>
    </view>
</view>
```

#### 3. 新增「安全提醒卡片」（创新点）
```vue
<!-- 安全提醒 -->
<view class="safety-tip-card" @click="showSafetyTip">
    <view class="tip-icon">
        <text class="icon icon-shield"></text>
    </view>
    <view class="tip-content">
        <text class="tip-title">安全提示</text>
        <text class="tip-text">{{ dailySafetyTip }}</text>
    </view>
    <text class="icon icon-chevron-right"></text>
</view>
```

### 优化后的 profile 页面结构
```
个人中心
├── 用户信息卡片（顶部）
├── 今日打卡状态卡片（新增）
├── 本月统计卡片
├── 快捷操作 2x2 网格（新增）
├── 安全提示卡片（新增）
├── 功能菜单列表
└── 退出登录
```

---

## 人脸识别界面优化

### 当前问题
- 人脸框样式简单
- 缺少动态引导
- 反馈不够明显

### 优化方案

#### 1. 优化人脸框样式
```css
/* 呼吸灯效果 */
.face-guide {
    width: 200px;
    height: 200px;
    border: 3px solid #D97757;
    border-radius: 50%;
    position: relative;
    animation: face-pulse 2s ease-in-out infinite;
}

@keyframes face-pulse {
    0%, 100% {
        box-shadow: 0 0 0 0 rgba(217, 119, 87, 0.4);
        transform: scale(1);
    }
    50% {
        box-shadow: 0 0 0 15px rgba(217, 119, 87, 0);
        transform: scale(1.02);
    }
}

/* 人脸框四角装饰 */
.face-guide::before,
.face-guide::after {
    content: '';
    position: absolute;
    width: 30px;
    height: 30px;
    border: 3px solid #D97757;
}

/* 角落标记 - 左上 */
.face-guide::before {
    top: -3px;
    left: -3px;
    border-right: none;
    border-bottom: none;
    border-radius: 50% 0 0 0;
}

/* 角落标记 - 右下 */
.face-guide::after {
    bottom: -3px;
    right: -3px;
    border-left: none;
    border-top: none;
    border-radius: 0 0 50% 0;
}
```

#### 2. 添加面部追踪提示
```javascript
// 实时检测面部位置
faceHint() {
    if (!this.faceDetected) {
        return '请将面部对准框内';
    }
    if (this.faceOffCenter) {
        return '请将面部居中';
    }
    if (this.faceTooFar) {
        return '请靠近一点';
    }
    if (this.faceTooClose) {
        return '请远离一点';
    }
    return '面部识别中...';
}
```

#### 3. 优化成功/失败动效
```css
/* 成功动画 */
.camera-preview.success {
    animation: success-flash 0.5s ease-out;
}

@keyframes success-flash {
    0% { background: rgba(82, 196, 26, 0.3); }
    100% { background: transparent; }
}

/* 失败动画 */
.camera-preview.error {
    animation: error-shake 0.5s ease-out;
}

@keyframes error-shake {
    0%, 100% { transform: translateX(0); }
    20%, 60% { transform: translateX(-10px); }
    40%, 80% { transform: translateX(10px); }
}
```

---

## 操作路径优化

### 当前路径（登录优先）
```
启动 → 登录页(1.5s) → 打卡页 → 打卡操作
```

### 优化后路径（免登录）
```
启动 → 打卡页 → 打卡操作（未登录则弹窗登录）
```

### 时间对比
| 场景 | 优化前 | 优化后 | 节省 |
|------|--------|--------|------|
| 已登录用户 | 1.5s + 跳转 | 0s (直接到达) | 1.5s |
| 未登录用户 | 1.5s + 登录 | 点击后弹窗登录 | 取决于操作 |

### 其他路径优化

#### 1. 「我的」页面点击统计直接跳转打卡记录
```javascript
// profile/index.vue
goToRecord() {
    uni.switchTab({ url: '/pages/record/index' });
}
```

#### 2. 打卡成功后自动关闭弹窗并刷新记录
```javascript
// checkin/index.vue
onCheckinSuccess() {
    // 关闭所有弹窗
    this.closeFaceModal();
    this.showLoginModal = false;

    // 刷新今日记录
    this.loadTodayRecords();

    // 显示成功提示
    uni.showToast({
        title: '打卡成功',
        icon: 'success',
        duration: 2000
    });
}
```

---

## 实施顺序与里程碑

### Phase 1: 登录弹窗组件化
- [ ] 创建 `LoginModal.vue` 组件
- [ ] 改造 `login/index.vue` 使用组件
- [ ] 改造 `checkin/index.vue` 集成登录弹窗

### Phase 2: 首页重构
- [ ] 修改 `pages.json` 调整首页为打卡页
- [ ] 简化或删除 `index/index.vue` 启动页
- [ ] 实现点击打卡弹出登录逻辑

### Phase 3: 图标替换
- [ ] 在 iconfont 创建项目并添加 Lucide 图标
- [ ] 下载字体文件到 static
- [ ] 替换所有 emoji 图标为 icon class

### Phase 4: 个人中心丰富化
- [ ] 新增「今日打卡状态卡片」
- [ ] 新增「快捷操作 2x2 网格」
- [ ] 新增「安全提示卡片」
- [ ] 优化菜单项样式

### Phase 5: 人脸识别界面优化
- [ ] 优化人脸框呼吸动画
- [ ] 添加四角装饰
- [ ] 优化成功/失败动效

### Phase 6: 细节打磨
- [ ] 统一按钮质感
- [ ] 优化过渡动画
- [ ] 完善错误提示

---

## 文件修改清单

### 新建文件
| 文件路径 | 说明 |
|---------|------|
| `frontend/src/components/LoginModal.vue` | 登录弹窗组件 |
| `frontend/src/components/GPSStatusBar.vue` | GPS状态条组件（可选） |
| `frontend/static/fonts/lucide.woff2` | Lucide 图标字体 |

### 修改文件
| 文件路径 | 修改内容 |
|---------|---------|
| `frontend/src/pages/checkin/index.vue` | 集成登录弹窗、点击打卡逻辑 |
| `frontend/src/pages/profile/index.vue` | 丰富页面内容、替换图标 |
| `frontend/src/pages/login/index.vue` | 重构为使用 LoginModal 组件 |
| `frontend/src/pages/index/index.vue` | 简化或删除启动页逻辑 |
| `frontend/src/pages.json` | 调整首页路由 |
| `frontend/src/uni.scss` | 添加图标字体变量 |
| `frontend/src/App.vue` | 引入图标字体 |
| `frontend/src/manifest.json` | 可能需要添加权限 |

### 静态资源
| 文件路径 | 说明 |
|---------|------|
| `frontend/static/fonts/lucide.*` | 需要下载 Lucide 字体 |
| `frontend/static/images/tab-*.png` | TabBar 图标（可能需要替换） |

---

## 技术方案

### 1. 登录状态管理
```javascript
// utils/auth.js
export const isLoggedIn = () => {
    return !!uni.getStorageSync('token');
};

export const getToken = () => {
    return uni.getStorageSync('token');
};

export const setAuth = (token, userInfo) => {
    uni.setStorageSync('token', token);
    uni.setStorageSync('userInfo', userInfo);
};

export const clearAuth = () => {
    uni.removeStorageSync('token');
    uni.removeStorageSync('userInfo');
};
```

### 2. 事件总线（登录成功通知）
```javascript
// main.js 或 App.vue
uni.$on('login-success', (data) => {
    // 刷新用户信息
    // 刷新打卡状态
    // 如果有待执行打卡，执行它
});

uni.$on('do-checkin', (data) => {
    // 执行打卡
});
```

### 3. 打卡页面状态管理
```javascript
data() {
    return {
        showLoginModal: false,
        pendingCheckType: null,  // 'in' | 'out'
        isLoggedIn: false,
    }
},

onShow() {
    this.isLoggedIn = !!uni.getStorageSync('token');
}
```

---

## 注意事项

1. **Token 刷新**: 登录弹窗需要处理 token 过期情况
2. **人脸录入状态**: 未录入人脸时，点击打卡应引导去录入
3. **网络异常**: 登录失败需要有清晰的错误提示
4. **后退按钮**: 登录弹窗打开时，点击后退应关闭弹窗而非跳转页面

---

## 已确认事项

- [x] 保留启动页作为闪屏（1.5s）
- [x] 安全提示卡片使用固定文案
- [x] TabBar 保留「打卡、记录、我的」三个
- [x] 登录方式：全屏页面跳转（非弹窗）

## 用户交互流程（最终版）

```
启动页（1.5s 动画）
    ↓
打卡页（默认首页，TabBar 默认选中）
    ↓
┌──────────────────────────────────────┐
│  点击「打卡按钮」（未登录）            │
│  → 跳转到登录页                       │
│  → 登录成功 → 返回打卡页 → 执行打卡    │
├──────────────────────────────────────┤
│  点击「打卡按钮」（已登录）            │
│  → 直接执行打卡流程（人脸识别）        │
├──────────────────────────────────────┤
│  点击「我的」Tab（未登录）             │
│  → 显示登录入口                        │
│  → 点击登录 → 跳转登录页              │
│  → 登录成功 → 返回我的页面            │
├──────────────────────────────────────┤
│  点击「我的」Tab（已登录）             │
│  → 显示完整个人中心内容                │
└──────────────────────────────────────┘
```

---

*计划制定完成，等待用户确认后开始实施*