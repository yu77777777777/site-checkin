<template>
    <view class="container">
        <!-- 未登录状态 -->
        <view class="login-prompt-section" v-if="!isLoggedIn">
            <view class="login-prompt-card">
                <view class="login-icon-wrapper">
                    <Icon name="user" :size="48" color="#D97757" />
                </view>
                <text class="login-prompt-title">未登录</text>
                <text class="login-prompt-desc">登录后可享受完整功能</text>
                <button class="login-btn" @click="goToLogin">立即登录</button>
            </view>
        </view>

        <!-- 已登录状态 -->
        <template v-else>
            <!-- 用户信息区域 -->
            <view class="user-section">
                <view class="avatar-wrapper">
                    <image v-if="userInfo.avatar" class="avatar" :src="userInfo.avatar" mode="aspectFill"></image>
                    <view v-else class="avatar avatar-initials" :style="{ background: avatarColor }">
                        <text class="avatar-initials-text">{{ initials }}</text>
                    </view>
                </view>
                <view class="user-info">
                    <text class="username">{{ userInfo.name || '未设置姓名' }}</text>
                    <text class="user-phone">手机：{{ userInfo.phone || '--' }}</text>
                    <text class="user-id">工号：{{ userInfo.employee_id || '未设置' }}</text>
                </view>
            </view>

            <!-- 今日打卡状态卡片 -->
            <view class="today-checkin-card">
                <view class="today-card-header">
                    <text class="today-card-title">今日打卡</text>
                    <text class="today-card-date">{{ todayDate }}</text>
                </view>
                <view class="today-card-body">
                    <view class="today-checkin-item">
                        <text class="today-checkin-label">上班</text>
                        <text class="today-checkin-time" :class="{ 'has-record': todayOnTime }">
                            {{ todayOnTime || '--:--' }}
                        </text>
                    </view>
                    <view class="today-checkin-divider"></view>
                    <view class="today-checkin-item">
                        <text class="today-checkin-label">下班</text>
                        <text class="today-checkin-time" :class="{ 'has-record': todayOffTime }">
                            {{ todayOffTime || '--:--' }}
                        </text>
                    </view>
                </view>
            </view>

            <!-- 快捷操作 2x2 网格 -->
            <view class="quick-actions">
                <view class="quick-action-item" @click="goToFaceRegister">
                    <view class="quick-action-icon" style="background: rgba(217, 119, 87, 0.1);">
                        <Icon name="camera" :size="24" color="#D97757" />
                    </view>
                    <text class="quick-action-text">人脸录入</text>
                    <text class="quick-action-hint" :class="{ 'done': faceRegistered }">
                        {{ faceRegistered ? '已完成' : '未录入' }}
                    </text>
                </view>
                <view class="quick-action-item" @click="goToRecord">
                    <view class="quick-action-icon" style="background: rgba(91, 143, 249, 0.1);">
                        <Icon name="calendar" :size="24" color="#5B8FF9" />
                    </view>
                    <text class="quick-action-text">打卡记录</text>
                    <text class="quick-action-hint">查看历史</text>
                </view>
                <view class="quick-action-item" @click="goToAiAssistant">
                    <view class="quick-action-icon" style="background: rgba(102, 126, 234, 0.1);">
                        <Icon name="message-circle" :size="24" color="#667EEA" />
                    </view>
                    <text class="quick-action-text">AI助手</text>
                    <text class="quick-action-hint">安全问答</text>
                </view>
                <view class="quick-action-item" @click="goToSettings">
                    <view class="quick-action-icon" style="background: rgba(82, 196, 26, 0.1);">
                        <Icon name="settings" :size="24" color="#52c41a" />
                    </view>
                    <text class="quick-action-text">设置</text>
                    <text class="quick-action-hint">偏好设置</text>
                </view>
            </view>

            <!-- 工时统计 -->
            <view class="stats-section">
                <view class="section-title-row">
                    <Icon name="calendar" :size="16" color="#999" />
                    <text class="section-title">本月统计</text>
                </view>
                <view class="stats-row">
                    <view class="stats-item">
                        <text class="stats-value">{{ workStats.totalDays }}</text>
                        <text class="stats-label">出勤天数</text>
                    </view>
                    <view class="stats-item">
                        <text class="stats-value">{{ workStats.normalDays }}</text>
                        <text class="stats-label">正常天数</text>
                    </view>
                    <view class="stats-item">
                        <text class="stats-value">{{ workStats.lateDays }}</text>
                        <text class="stats-label">迟到次数</text>
                    </view>
                </view>
            </view>

            <!-- 功能菜单 -->
            <view class="menu-section">
                <view class="menu-item" @click="goToFaceRegister">
                    <Icon name="camera" :size="20" color="#D97757" class="menu-icon" />
                    <text class="menu-text">人脸录入</text>
                    <text class="menu-status" :class="{ 'registered': faceRegistered }">{{ faceRegistered ? '已录入' : '未录入' }}</text>
                    <Icon name="chevron-right" :size="18" color="#ccc" class="menu-arrow" />
                </view>
                <view class="menu-item" @click="goToProfile">
                    <Icon name="file-text" :size="20" color="#D97757" class="menu-icon" />
                    <text class="menu-text">个人信息</text>
                    <Icon name="chevron-right" :size="18" color="#ccc" class="menu-arrow" />
                </view>
                <view class="menu-item" @click="goToHelp">
                    <Icon name="help-circle" :size="20" color="#D97757" class="menu-icon" />
                    <text class="menu-text">帮助与反馈</text>
                    <Icon name="chevron-right" :size="18" color="#ccc" class="menu-arrow" />
                </view>
                <view class="menu-item" @click="doLogout">
                    <Icon name="log-out" :size="20" color="#e74c3c" class="menu-icon" />
                    <text class="menu-text logout-text">退出登录</text>
                    <Icon name="chevron-right" :size="18" color="#ccc" class="menu-arrow" />
                </view>
            </view>
        </template>
    </view>
</template>

<script>
// 导入API方法
import { getStats, getFaceStatus, getTodayRecords, getUserInfo } from '@/api/request.js'
// 导入图标组件
import Icon from '@/components/Icon.vue'

export default {
    components: {
        Icon
    },
    data() {
        return {
            // 登录状态
            isLoggedIn: false,
            // 用户信息
            userInfo: {
                id: 0,
                phone: '',
                name: '',
                employee_id: '',
                project_name: '',
                avatar: ''
            },
            // 工时统计
            workStats: {
                totalDays: 0,
                normalDays: 0,
                lateDays: 0,
                earlyLeaveDays: 0
            },
            // 人脸录入状态
            faceRegistered: false,
            // 今日打卡
            todayDate: '',
            todayOnTime: '',
            todayOffTime: ''
        }
    },
    computed: {
        initials() {
            const name = this.userInfo.name || ''
            if (!name) return '?'
            if (name.length >= 2) {
                return name.slice(0, 2).toUpperCase()
            }
            return name.slice(0, 1).toUpperCase()
        },
        avatarColor() {
            const name = this.userInfo.name || 'default'
            let hash = 0
            for (let i = 0; i < name.length; i++) {
                hash = name.charCodeAt(i) + ((hash << 5) - hash)
            }
            const colors = ['#D97757', '#5B8FF9', '#667EEA', '#52c41a', '#FAAD14', '#F5222D', '#722ED1']
            return colors[Math.abs(hash) % colors.length]
        }
    },

    // 页面加载时
    onLoad() {
        // 检查登录状态
        this.checkLoginStatus();

        // 监听登录成功事件
        this.loginSuccessHandler = () => {
            if (typeof this.onLoginSuccess === 'function') {
                this.onLoginSuccess();
            }
        };
        uni.$on('login-success', this.loginSuccessHandler);

        // 监听资料更新事件
        this.profileUpdatedHandler = () => {
            this.loadUserInfo();
        };
        uni.$on('profile-updated', this.profileUpdatedHandler);
    },

    // 页面显示时
    onShow() {
        // 每次显示时检查登录状态
        this.checkLoginStatus();
    },

    // 页面卸载时
    onUnload() {
        // 移除事件监听
        uni.$off('login-success', this.loginSuccessHandler);
        uni.$off('profile-updated', this.profileUpdatedHandler);
    },

    methods: {
        // 检查登录状态
        checkLoginStatus() {
            const token = uni.getStorageSync('token');
            this.isLoggedIn = !!token;

            if (this.isLoggedIn) {
                // 初始化今日日期
                this.initTodayDate();
                // 加载用户信息
                this.loadUserInfo();
                // 加载统计数据
                this.loadStats();
                // 加载人脸状态
                this.loadFaceStatus();
                // 加载今日打卡记录
                this.loadTodayCheckin();
            }
        },

        // 初始化今日日期
        initTodayDate() {
            const now = new Date();
            const month = now.getMonth() + 1;
            const day = now.getDate();
            this.todayDate = `${month}月${day}日`;
        },

        // 登录成功回调
        onLoginSuccess() {
            this.checkLoginStatus();
        },

        // 跳转到登录页
        goToLogin() {
            uni.navigateTo({ url: '/pages/login/index' });
        },
        // 加载用户信息（优先从后端获取，再使用本地缓存）
        async loadUserInfo() {
            // 先从本地存储获取
            const localUserInfo = uni.getStorageSync('userInfo')
            if (localUserInfo) {
                this.userInfo = { ...this.userInfo, ...localUserInfo }
            }

            // 再从后端获取最新数据
            try {
                const res = await getUserInfo()
                if (res) {
                    this.userInfo = { ...this.userInfo, ...res }
                    // 更新本地存储
                    uni.setStorageSync('userInfo', res)
                }
            } catch (e) {
                console.error('获取用户信息失败', e)
            }
        },

        // 加载统计数据
        async loadStats() {
            try {
                const now = new Date();
                const year = now.getFullYear();
                const month = now.getMonth() + 1;

                const res = await getStats(year, month);
                // 映射后端字段名到前端
                this.workStats = {
                    totalDays: res.total_days || 0,
                    normalDays: res.normal_days || 0,
                    lateDays: res.late_days || 0,
                    earlyLeaveDays: res.early_leave_days || 0
                };

            } catch (error) {
                console.error('加载统计失败', error);
            }
        },

        // 加载人脸状态
        async loadFaceStatus() {
            try {
                const res = await getFaceStatus();
                this.faceRegistered = res.face_registered;
            } catch (e) {
                console.error('加载人脸状态失败', e);
            }
        },

        // 加载今日打卡记录
        async loadTodayCheckin() {
            try {
                const records = await getTodayRecords();
                this.todayOnTime = '';
                this.todayOffTime = '';
                records.forEach(record => {
                    const time = this.formatTime(record.check_time);
                    if (record.check_type === 'in') {
                        this.todayOnTime = time;
                    } else if (record.check_type === 'out') {
                        this.todayOffTime = time;
                    }
                });
            } catch (e) {
                console.error('加载今日打卡记录失败', e);
            }
        },

        // 格式化时间
        formatTime(dateStr) {
            if (!dateStr) return '';
            const date = new Date(dateStr);
            const hours = String(date.getHours()).padStart(2, '0');
            const minutes = String(date.getMinutes()).padStart(2, '0');
            return `${hours}:${minutes}`;
        },

        // 跳转人脸录入页
        goToFaceRegister() {
            uni.navigateTo({ url: '/pages/face-register/index' });
        },

        // 跳转个人信息页
        goToProfile() {
            uni.navigateTo({ url: '/pages/profile-edit/index' });
        },

        // 跳转帮助页
        goToHelp() {
            uni.navigateTo({ url: '/pages/help/index' });
        },

        // 跳转AI安全助手
        goToAiAssistant() {
            uni.navigateTo({ url: '/pages/ai-assistant/index' });
        },

        // 跳转打卡记录
        goToRecord() {
            uni.switchTab({ url: '/pages/record/index' });
        },

        // 跳转设置页
        goToSettings() {
            uni.navigateTo({ url: '/pages/settings/index' });
        },

        // 退出登录
        doLogout() {
            uni.showModal({
                title: '提示',
                content: '确定要退出登录吗？',
                success: (res) => {
                    if (res.confirm) {
                        // 清除本地存储
                        uni.removeStorageSync('token');
                        uni.removeStorageSync('userInfo');

                        // 提示
                        uni.showToast({
                            title: '已退出登录',
                            icon: 'success'
                        });

                        // 刷新当前页面状态
                        this.checkLoginStatus();
                    }
                }
            });
        }
    }
}
</script>

<style>
/* ============================================
   AI 工地打卡系统 - 温暖工业风
   Warm Industrial Theme - 与其他页面保持一致
   ============================================ */

/* ========== CSS 变量 ========== */
page {
    --bg-page: #F5F0EB;
    --bg-card: #FFFFFF;
    --accent-orange: #D97757;
    --accent-orange-light: #e98363;
    --accent-orange-dark: #c96b4b;
    --accent-blue: #5B8FF9;
    --text-primary: #1a1a1a;
    --text-secondary: #666666;
    --text-muted: #999999;
    --success: #52c41a;
    --danger: #e74c3c;
    --border-light: #f0f0f0;
    --shadow-card: 0 2px 8px rgba(0, 0, 0, 0.04), 0 8px 24px rgba(0, 0, 0, 0.06);
}

/* ========== 页面容器 ========== */
.container {
    background-color: var(--bg-page);
    min-height: 100vh;
    padding: 20px;
    padding-bottom: 80px;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)' opacity='0.03'/%3E%3C/svg%3E");
}

/* ========== 登录提示区域 ========== */
.login-prompt-section {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 60vh;
}

.login-prompt-card {
    background-color: var(--bg-card);
    border-radius: 24px;
    padding: 40px 30px;
    text-align: center;
    box-shadow: var(--shadow-card);
    width: 100%;
    max-width: 320px;
    position: relative;
    overflow: hidden;
}

/* 顶部装饰线 */
.login-prompt-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: linear-gradient(90deg, transparent, var(--accent-orange) 20%, var(--accent-orange) 80%, transparent);
    opacity: 0.6;
}

.login-icon-wrapper {
    width: 80px;
    height: 80px;
    background: rgba(217, 119, 87, 0.1);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 20px;
}

.login-icon {
    font-size: 36px;
}

.login-prompt-title {
    display: block;
    font-size: 20px;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 8px;
}

.login-prompt-desc {
    display: block;
    font-size: 14px;
    color: var(--text-muted);
    margin-bottom: 24px;
}

.login-btn {
    background: linear-gradient(180deg, #e98363 0%, #D97757 50%, #c96b4b 100%);
    color: #ffffff;
    width: 100%;
    height: 48px;
    border-radius: 24px;
    font-size: 15px;
    font-weight: 600;
    letter-spacing: 2px;
    border: 2px solid #a85638;
    box-shadow:
        inset 0 2px 6px rgba(255, 255, 255, 0.35),
        inset 0 -2px 6px rgba(0, 0, 0, 0.2),
        6px 6px 15px rgba(217, 119, 87, 0.35),
        -2px -2px 8px rgba(255, 255, 255, 0.3);
}

/* ========== 用户信息区域 ========== */
.user-section {
    display: flex;
    align-items: center;
    background-color: var(--bg-card);
    border-radius: 20px;
    padding: 24px;
    margin-bottom: 20px;
    box-shadow: var(--shadow-card);
    position: relative;
    overflow: hidden;
}

/* 顶部装饰线 */
.user-section::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: linear-gradient(90deg, transparent, var(--accent-orange) 20%, var(--accent-orange) 80%, transparent);
    opacity: 0.6;
}

.avatar-wrapper {
    margin-right: 18px;
}

.avatar {
    width: 72px;
    height: 72px;
    border-radius: 20px;
    background-color: #f5f5f5;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    border: 3px solid rgba(255, 255, 255, 0.8);
}

.avatar-initials {
    display: flex;
    align-items: center;
    justify-content: center;
}

.avatar-initials-text {
    font-size: 24px;
    font-weight: 700;
    color: #fff;
    letter-spacing: 2px;
}

.user-info {
    display: flex;
    flex-direction: column;
    flex: 1;
}

.username {
    font-size: 20px;
    font-weight: 700;
    color: var(--text-primary);
    margin-bottom: 8px;
    letter-spacing: 1px;
}

.user-phone {
    font-size: 14px;
    color: var(--text-secondary);
    margin-bottom: 4px;
}

.user-id {
    font-size: 12px;
    color: var(--text-muted);
    letter-spacing: 1px;
}

/* ========== 今日打卡状态卡片 ========== */
.today-checkin-card {
    background: linear-gradient(135deg, #D97757 0%, #c96b4b 100%);
    border-radius: 20px;
    padding: 24px;
    margin-bottom: 16px;
    box-shadow: 0 8px 24px rgba(217, 119, 87, 0.3);
}

.today-card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 18px;
}

.today-card-title {
    font-size: 14px;
    font-weight: 600;
    color: rgba(255, 255, 255, 0.9);
    letter-spacing: 1px;
}

.today-card-date {
    font-size: 12px;
    color: rgba(255, 255, 255, 0.7);
}

.today-card-body {
    display: flex;
    justify-content: space-around;
    align-items: center;
}

.today-checkin-item {
    text-align: center;
}

.today-checkin-label {
    display: block;
    font-size: 12px;
    color: rgba(255, 255, 255, 0.7);
    margin-bottom: 6px;
    letter-spacing: 1px;
}

.today-checkin-time {
    display: block;
    font-size: 28px;
    font-weight: 700;
    color: #fff;
    letter-spacing: 2px;
    font-variant-numeric: tabular-nums;
}

.today-checkin-time.has-record {
    text-shadow: 0 2px 8px rgba(255, 255, 255, 0.3);
}

.today-checkin-divider {
    width: 1px;
    height: 40px;
    background: rgba(255, 255, 255, 0.3);
}

/* ========== 快捷操作 2x2 网格 ========== */
.quick-actions {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
    margin-bottom: 20px;
}

.quick-action-item {
    background: var(--bg-card);
    border-radius: 16px;
    padding: 20px 16px;
    display: flex;
    flex-direction: column;
    align-items: center;
    box-shadow: var(--shadow-card);
    transition: all 0.2s ease;
}

.quick-action-item:active {
    transform: scale(0.98);
    box-shadow: var(--shadow-hover);
}

.quick-action-icon {
    width: 48px;
    height: 48px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 12px;
}

.quick-action-text {
    font-size: 14px;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 4px;
    letter-spacing: 1px;
}

.quick-action-hint {
    font-size: 11px;
    color: var(--text-muted);
    letter-spacing: 0.5px;
}

.quick-action-hint.done {
    color: var(--success);
}

/* ========== 工时统计 ========== */
.stats-section {
    background-color: var(--bg-card);
    border-radius: 20px;
    padding: 24px;
    margin-bottom: 20px;
    box-shadow: var(--shadow-card);
}

.section-title-row {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 20px;
}

.section-title {
    font-size: 12px;
    font-weight: 500;
    color: var(--text-muted);
    letter-spacing: 2px;
    text-transform: uppercase;
}

.stats-row {
    display: flex;
    justify-content: space-around;
}

.stats-item {
    text-align: center;
    flex: 1;
    position: relative;
}

.stats-item:not(:last-child)::after {
    content: '';
    position: absolute;
    right: 0;
    top: 50%;
    transform: translateY(-50%);
    height: 36px;
    width: 1px;
    background: var(--border-light);
}

.stats-value {
    display: block;
    font-size: 28px;
    font-weight: 700;
    color: var(--accent-orange);
    margin-bottom: 6px;
    font-variant-numeric: tabular-nums;
    letter-spacing: 1px;
}

.stats-label {
    display: block;
    font-size: 11px;
    color: var(--text-muted);
    letter-spacing: 1px;
    text-transform: uppercase;
}

/* ========== 功能菜单 ========== */
.menu-section {
    background-color: var(--bg-card);
    border-radius: 20px;
    overflow: hidden;
    box-shadow: var(--shadow-card);
}

.menu-item {
    display: flex;
    align-items: center;
    padding: 18px 22px;
    border-bottom: 1px solid var(--border-light);
    transition: all 0.2s ease;
    position: relative;
}

/* 左侧色条 */
.menu-item::before {
    content: '';
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 0;
    background: var(--accent-orange);
    transition: width 0.2s ease;
}

.menu-item:first-child::before {
    border-radius: 20px 0 0 0;
}

.menu-item:last-child::before {
    border-radius: 0 0 0 20px;
}

.menu-item:only-child::before {
    border-radius: 20px;
}

.menu-item:active {
    background-color: rgba(217, 119, 87, 0.04);
}

.menu-item:active::before {
    width: 4px;
}

.menu-item:last-child {
    border-bottom: none;
}

.menu-icon {
    margin-right: 14px;
    width: 36px;
    height: 36px;
    background: rgba(217, 119, 87, 0.08);
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.menu-text {
    flex: 1;
    font-size: 15px;
    color: var(--text-primary);
    font-weight: 500;
    letter-spacing: 1px;
}

.logout-text {
    color: var(--danger);
}

.menu-arrow {
    color: var(--text-muted);
    font-weight: 300;
    display: flex;
    align-items: center;
}

.menu-status {
    font-size: 12px;
    color: var(--text-muted);
    margin-right: 10px;
    padding: 4px 10px;
    background: rgba(0, 0, 0, 0.04);
    border-radius: 10px;
    letter-spacing: 1px;
}

.menu-status.registered {
    color: var(--success);
    background: rgba(82, 196, 26, 0.1);
}
</style>