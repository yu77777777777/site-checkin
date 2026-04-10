<template>
    <view class="container">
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
    </view>
</template>

<script>
// 导入API方法
import { getStats, getFaceStatus } from '@/api/request.js'

export default {
    data() {
        return {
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
        const token = uni.getStorageSync('token');
        if (!token) {
            uni.reLaunch({ url: '/pages/login/index' });
            return;
        }

        // 加载用户信息
        this.loadUserInfo();

        // 加载统计数据
        this.loadStats();

        // 加载人脸状态
        this.loadFaceStatus();
    },

    // 每次显示页面时刷新数据
    onShow() {
        // 重新加载用户信息（可能有更新）
        this.loadUserInfo();
        // 重新加载人脸状态
        this.loadFaceStatus();
    },

    methods: {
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

                        // 跳转到登录页
                        setTimeout(() => {
                            uni.reLaunch({ url: '/pages/login/index' });
                        }, 1000);
                    }
                }
            });
        }
    }
}
</script>

<style>
.container {
    background-color: #F5F0EB;
    min-height: 100vh;
    padding: 20px;
    padding-bottom: 80px;
}

/* 用户信息区域 */
.user-section {
    display: flex;
    align-items: center;
    background-color: #ffffff;
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 20px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.avatar {
    width: 70px;
    height: 70px;
    border-radius: 35px;
    margin-right: 15px;
    background-color: #f5f5f5;
}

.user-info {
    display: flex;
    flex-direction: column;
}

.username {
    font-size: 18px;
    font-weight: 600;
    color: #1a1a1a;
    margin-bottom: 6px;
}

.user-phone {
    font-size: 14px;
    color: #666;
    margin-bottom: 4px;
}

.user-id {
    font-size: 13px;
    color: #999;
}

/* 工时统计 */
.stats-section {
    background-color: #ffffff;
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 20px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.section-title {
    font-size: 16px;
    font-weight: 600;
    color: #1a1a1a;
    margin-bottom: 15px;
    display: block;
}

.stats-row {
    display: flex;
    justify-content: space-around;
}

.stats-item {
    text-align: center;
}

.stats-value {
    display: block;
    font-size: 24px;
    font-weight: 600;
    color: #D97757;
    margin-bottom: 6px;
}

.stats-label {
    display: block;
    font-size: 12px;
    color: #999;
}

/* 功能菜单 */
.menu-section {
    background-color: #ffffff;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.menu-item {
    display: flex;
    align-items: center;
    padding: 16px 20px;
    border-bottom: 1px solid #f0f0f0;
}

.menu-item:last-child {
    border-bottom: none;
}

.menu-item:active {
    background-color: #f9f9f9;
}

.menu-icon {
    font-size: 18px;
    margin-right: 12px;
}

.menu-text {
    flex: 1;
    font-size: 15px;
    color: #1a1a1a;
}

.logout-text {
    color: #e74c3c;
}

.menu-arrow {
    font-size: 18px;
    color: #ccc;
}

.menu-status {
    font-size: 12px;
    color: #999;
    margin-right: 8px;
}

.menu-status.registered {
    color: #52c41a;
}
</style>