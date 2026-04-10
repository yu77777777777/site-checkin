<template>
    <view class="container">
        <!-- 未登录状态 -->
        <view class="login-prompt-section" v-if="!isLoggedIn">
            <view class="login-prompt-card">
                <view class="login-icon-wrapper">
                    <text class="login-icon">👤</text>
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
                <image class="avatar" src="/static/images/logo.png" mode="aspectFill"></image>
                <view class="user-info">
                    <text class="username">{{ userInfo.name || '未设置姓名' }}</text>
                    <text class="user-phone">手机：{{ userInfo.phone || '--' }}</text>
                    <text class="user-id">工号：{{ userInfo.employee_id || '未设置' }}</text>
                </view>
            </view>

            <!-- 工时统计 -->
            <view class="stats-section">
                <text class="section-title">📊 本月统计</text>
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
                    <text class="menu-icon">📷</text>
                    <text class="menu-text">人脸录入</text>
                    <text class="menu-status" :class="{ 'registered': faceRegistered }">{{ faceRegistered ? '已录入' : '未录入' }}</text>
                    <text class="menu-arrow">›</text>
                </view>
                <view class="menu-item" @click="goToProfile">
                    <text class="menu-icon">📝</text>
                    <text class="menu-text">个人信息</text>
                    <text class="menu-arrow">›</text>
                </view>
                <view class="menu-item" @click="goToHelp">
                    <text class="menu-icon">❓</text>
                    <text class="menu-text">帮助与反馈</text>
                    <text class="menu-arrow">›</text>
                </view>
                <view class="menu-item" @click="doLogout">
                    <text class="menu-icon">🚪</text>
                    <text class="menu-text logout-text">退出登录</text>
                    <text class="menu-arrow">›</text>
                </view>
            </view>
        </template>
    </view>
</template>

<script>
// 导入API方法
import { getStats, getFaceStatus } from '@/api/request.js'

export default {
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
                project_name: ''
            },
            // 工时统计
            workStats: {
                totalDays: 0,
                normalDays: 0,
                lateDays: 0,
                earlyLeaveDays: 0
            },
            // 人脸录入状态
            faceRegistered: false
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
    },

    methods: {
        // 检查登录状态
        checkLoginStatus() {
            const token = uni.getStorageSync('token');
            this.isLoggedIn = !!token;

            if (this.isLoggedIn) {
                // 加载用户信息
                this.loadUserInfo();
                // 加载统计数据
                this.loadStats();
                // 加载人脸状态
                this.loadFaceStatus();
            }
        },

        // 登录成功回调
        onLoginSuccess() {
            this.checkLoginStatus();
        },

        // 跳转到登录页
        goToLogin() {
            uni.navigateTo({ url: '/pages/login/index' });
        },
        // 加载用户信息（从本地存储）
        loadUserInfo() {
            const userInfo = uni.getStorageSync('userInfo');
            if (userInfo) {
                this.userInfo = userInfo;
            }
        },

        // 加载统计数据
        async loadStats() {
            try {
                const now = new Date();
                const year = now.getFullYear();
                const month = now.getMonth() + 1;

                const res = await getStats(year, month);
                this.workStats = res;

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

        // 跳转人脸录入页
        goToFaceRegister() {
            uni.navigateTo({ url: '/pages/face-register/index' });
        },

        // 跳转个人信息页
        goToProfile() {
            uni.showToast({
                title: '个人信息页开发中',
                icon: 'none'
            });
        },

        // 跳转帮助页
        goToHelp() {
            uni.showToast({
                title: '帮助页开发中',
                icon: 'none'
            });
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

.avatar {
    width: 72px;
    height: 72px;
    border-radius: 20px;
    margin-right: 18px;
    background-color: #f5f5f5;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    border: 3px solid rgba(255, 255, 255, 0.8);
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

/* ========== 工时统计 ========== */
.stats-section {
    background-color: var(--bg-card);
    border-radius: 20px;
    padding: 24px;
    margin-bottom: 20px;
    box-shadow: var(--shadow-card);
}

.section-title {
    font-size: 12px;
    font-weight: 500;
    color: var(--text-muted);
    margin-bottom: 20px;
    display: block;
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
    font-size: 20px;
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
    font-size: 20px;
    color: var(--text-muted);
    font-weight: 300;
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