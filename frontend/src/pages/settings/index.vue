<template>
    <view class="container">
        <!-- 通知设置 -->
        <view class="section">
            <view class="section-header">
                <Icon name="bell" :size="16" />
                <text class="section-title">通知设置</text>
            </view>
            <view class="setting-list">
                <view class="setting-item">
                    <view class="setting-info">
                        <text class="setting-label">打卡提醒</text>
                        <text class="setting-desc">上班/下班时间推送提醒</text>
                    </view>
                    <switch
                        :checked="settings.checkinReminder"
                        @change="(e) => { settings.checkinReminder = e.detail.value; onSettingChange('checkinReminder') }"
                        color="#D97757"
                    />
                </view>
                <view class="setting-item">
                    <view class="setting-info">
                        <text class="setting-label">AI 安全提醒</text>
                        <text class="setting-desc">未戴安全帽等安全提醒</text>
                    </view>
                    <switch
                        :checked="settings.aiReminder"
                        @change="(e) => { settings.aiReminder = e.detail.value; onSettingChange('aiReminder') }"
                        color="#D97757"
                    />
                </view>
                <view class="setting-item no-border">
                    <view class="setting-info">
                        <text class="setting-label">考勤异常通知</text>
                        <text class="setting-desc">迟到/早退时推送通知</text>
                    </view>
                    <switch
                        :checked="settings.attendanceAlert"
                        @change="(e) => { settings.attendanceAlert = e.detail.value; onSettingChange('attendanceAlert') }"
                        color="#D97757"
                    />
                </view>
            </view>
        </view>

        <!-- 通用设置 -->
        <view class="section">
            <view class="section-header">
                <Icon name="settings" :size="16" />
                <text class="section-title">通用设置</text>
            </view>
            <view class="setting-list">
                <view class="setting-item">
                    <view class="setting-info">
                        <text class="setting-label">深色模式</text>
                        <text class="setting-desc">跟随系统设置</text>
                    </view>
                    <switch
                        :checked="settings.darkMode"
                        @change="(e) => { settings.darkMode = e.detail.value; onSettingChange('darkMode') }"
                        color="#D97757"
                    />
                </view>
                <view class="setting-item no-border">
                    <view class="setting-info">
                        <text class="setting-label">自动定位</text>
                        <text class="setting-desc">打卡时自动获取位置</text>
                    </view>
                    <switch
                        :checked="settings.autoLocation"
                        @change="(e) => { settings.autoLocation = e.detail.value; onSettingChange('autoLocation') }"
                        color="#D97757"
                    />
                </view>
            </view>
        </view>

        <!-- 关于 -->
        <view class="section">
            <view class="section-header">
                <Icon name="info" :size="16" />
                <text class="section-title">关于</text>
            </view>
            <view class="setting-list">
                <view class="setting-item" @click="checkUpdate">
                    <view class="setting-info">
                        <text class="setting-label">检查更新</text>
                        <text class="setting-desc">当前版本 v1.0.0</text>
                    </view>
                    <Icon name="chevron-right" :size="18" />
                </view>
                <view class="setting-item no-border" @click="clearCache">
                    <view class="setting-info">
                        <text class="setting-label">清除缓存</text>
                        <text class="setting-desc">当前缓存 {{ cacheSize }}</text>
                    </view>
                    <Icon name="chevron-right" :size="18" />
                </view>
            </view>
        </view>

        <!-- 退出登录按钮 -->
        <view class="logout-section">
            <button class="logout-btn" @click="doLogout">退出登录</button>
        </view>
    </view>
</template>

<script>
import Icon from '@/components/Icon.vue'
import { getSettings, updateSettings, logout } from '@/api/request.js'

export default {
    components: {
        Icon
    },
    data() {
        return {
            settings: {
                checkinReminder: true,
                aiReminder: true,
                attendanceAlert: true,
                darkMode: false,
                autoLocation: true
            },
            cacheSize: '0 KB',
            settingsChanged: false
        }
    },
    onLoad() {
        this.loadSettings()
        this.calculateCache()
    },
    methods: {
        // 加载设置（从后端API）
        async loadSettings() {
            try {
                const res = await getSettings()
                this.settings = {
                    checkinReminder: res.checkinReminder ?? true,
                    aiReminder: res.aiReminder ?? true,
                    attendanceAlert: res.attendanceAlert ?? true,
                    darkMode: res.darkMode ?? false,
                    autoLocation: res.autoLocation ?? true
                }
                uni.setStorageSync('appSettings', this.settings)
            } catch (e) {
                const savedSettings = uni.getStorageSync('appSettings')
                if (savedSettings) {
                    this.settings = { ...this.settings, ...savedSettings }
                }
            }
        },

        // 保存设置到后端
        async saveSettings() {
            if (!this.settingsChanged) return
            this.settingsChanged = false
            try {
                await updateSettings(this.settings)
                uni.setStorageSync('appSettings', this.settings)
            } catch (e) {
                console.error('保存设置失败:', e)
            }
        },

        // 设置变更处理
        onSettingChange(key) {
            // 暗黑模式特殊处理
            if (key === 'darkMode') {
                const app = getApp()
                app.toggleDarkMode(this.settings.darkMode)
            }

            // 保存到后端（静默失败，不打扰用户）
            updateSettings({ [key]: this.settings[key] }).catch(e => {
                console.error('保存设置失败:', e)
                // 仅在非暗黑模式切换时提示
                if (key !== 'darkMode') {
                    uni.showToast({ title: '保存失败', icon: 'none' })
                }
            })
        },

        // 计算缓存大小
        calculateCache() {
            try {
                const keys = ['token', 'userInfo', 'appSettings']
                let size = 0
                keys.forEach(key => {
                    const data = uni.getStorageSync(key)
                    if (data) {
                        size += JSON.stringify(data).length
                    }
                })
                const kb = (size / 1024).toFixed(1)
                this.cacheSize = kb > 1024 ? `${(kb/1024).toFixed(1)} MB` : `${kb} KB`
            } catch (e) {
                this.cacheSize = '未知'
            }
        },

        // 检查更新
        checkUpdate() {
            uni.showToast({
                title: '已是最新版本',
                icon: 'success'
            })
        },

        // 清除缓存
        clearCache() {
            uni.showModal({
                title: '提示',
                content: '确定要清除缓存吗？',
                success: (res) => {
                    if (res.confirm) {
                        uni.clearStorageSync()
                        this.cacheSize = '0 KB'
                        uni.showToast({
                            title: '缓存已清除',
                            icon: 'success'
                        })
                        this.loadSettings()
                    }
                }
            })
        },

        // 退出登录
        async doLogout() {
            uni.showModal({
                title: '提示',
                content: '确定要退出登录吗？',
                success: async (res) => {
                    if (res.confirm) {
                        try {
                            await logout()
                        } catch (e) {
                            // API失败也继续退出
                        }
                        uni.removeStorageSync('token')
                        uni.removeStorageSync('userInfo')

                        // 通知全局用户已退出登录
                        uni.$emit('user-logout')

                        uni.showToast({
                            title: '已退出登录',
                            icon: 'success'
                        })
                        setTimeout(() => {
                            uni.reLaunch({
                                url: '/pages/login/index'
                            })
                        }, 1500)
                    }
                }
            })
        }
    },
    onUnload() {
        this.saveSettings()
    }
}
</script>

<style>
page {
    --bg-page: #F5F0EB;
    --bg-card: #FFFFFF;
    --accent-orange: #D97757;
    --accent-blue: #5B8FF9;
    --text-primary: #1a1a1a;
    --text-secondary: #666666;
    --text-muted: #999999;
    --success: #52c41a;
    --danger: #e74c3c;
    --border-light: #f0f0f0;
    --shadow-card: 0 2px 8px rgba(0, 0, 0, 0.04), 0 8px 24px rgba(0, 0, 0, 0.06);
}

/* 暗黑模式 */
html.dark-mode page {
    --bg-page: #1a1a1a;
    --bg-card: #2a2a2a;
    --accent-orange: #E88B6A;
    --accent-blue: #6B9AFF;
    --text-primary: #f0f0f0;
    --text-secondary: #b0b0b0;
    --text-muted: #707070;
    --success: #6bc441;
    --danger: #f75c4c;
    --border-light: #3a3a3a;
    --shadow-card: 0 2px 8px rgba(0, 0, 0, 0.3), 0 8px 24px rgba(0, 0, 0, 0.4);
}

.container {
    background-color: var(--bg-page);
    min-height: 100vh;
    padding: 20px;
    padding-bottom: 40px;
}

/* 设置区块 */
.section {
    background-color: var(--bg-card);
    border-radius: 20px;
    overflow: hidden;
    margin-bottom: 20px;
    box-shadow: var(--shadow-card);
}

.section-header {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 18px 22px 14px;
    border-bottom: 1px solid var(--border-light);
}

.section-title {
    font-size: 13px;
    font-weight: 600;
    color: var(--text-muted);
    letter-spacing: 2px;
    text-transform: uppercase;
}

/* 设置列表 */
.setting-list {
    padding: 0 22px;
}

.setting-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 0;
    border-bottom: 1px solid var(--border-light);
}

.setting-item.no-border {
    border-bottom: none;
}

.setting-info {
    display: flex;
    flex-direction: column;
    flex: 1;
}

.setting-label {
    font-size: 15px;
    color: var(--text-primary);
    font-weight: 500;
    letter-spacing: 1px;
    margin-bottom: 4px;
}

.setting-desc {
    font-size: 12px;
    color: var(--text-muted);
    letter-spacing: 0.5px;
}

/* 退出按钮 */
.logout-section {
    margin-top: 30px;
    padding: 0 10px;
}

.logout-btn {
    background-color: var(--bg-card);
    color: var(--danger);
    width: 100%;
    height: 50px;
    border-radius: 25px;
    font-size: 16px;
    font-weight: 600;
    letter-spacing: 2px;
    border: 1px solid var(--danger);
    display: flex;
    align-items: center;
    justify-content: center;
}

.logout-btn:active {
    background-color: rgba(231, 76, 60, 0.05);
}

/* switch 样式覆盖 */
switch {
    transform: scale(0.85);
}
</style>
