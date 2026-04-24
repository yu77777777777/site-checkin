<template>
    <view class="container">
        <!-- 通知设置 -->
        <view class="section">
            <view class="section-header">
                <Icon name="bell" :size="16" />
                <text class="section-title">通知设置</text>
            </view>
            <view class="setting-list">
                <!-- 上班提醒 - 下拉选择 -->
                <view class="setting-item">
                    <view class="setting-info">
                        <text class="setting-label">上班提醒</text>
                        <text class="setting-desc">提前 {{ reminderLabel }} 提醒打卡</text>
                    </view>
                    <picker mode="selector" :value="reminderIndex" :range="reminderOptions" range-key="label" @change="onReminderChange">
                        <view class="picker-value">
                            <text>{{ reminderLabel }}</text>
                            <Icon name="chevron-down" :size="16" color="#999" />
                        </view>
                    </picker>
                </view>
                <!-- AI安全提醒 -->
                <view class="setting-item no-border">
                    <view class="setting-info">
                        <text class="setting-label">AI安全提醒</text>
                        <text class="setting-desc">安全帽未佩戴等安全提醒</text>
                    </view>
                    <switch
                        :checked="settings.aiReminder"
                        @change="(e) => { settings.aiReminder = e.detail.value; onSettingChange('aiReminder', e.detail.value) }"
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
                <!-- 自动定位 -->
                <view class="setting-item">
                    <view class="setting-info">
                        <text class="setting-label">自动定位</text>
                        <text class="setting-desc">打卡时自动获取位置</text>
                    </view>
                    <switch
                        :checked="settings.autoLocation"
                        @change="(e) => { settings.autoLocation = e.detail.value; onLocalSettingChange('autoLocation', e.detail.value) }"
                        color="#D97757"
                    />
                </view>
                <!-- 紧急联系人姓名 -->
                <view class="setting-item">
                    <view class="setting-info">
                        <text class="setting-label">紧急联系人</text>
                        <input
                            class="setting-input"
                            v-model="settings.emergencyContactName"
                            placeholder="姓名"
                            @blur="onSettingChange('emergencyContactName', settings.emergencyContactName)"
                        />
                    </view>
                </view>
                <!-- 紧急联系人电话 -->
                <view class="setting-item no-border">
                    <view class="setting-info">
                        <text class="setting-label">紧急联系电话</text>
                        <input
                            class="setting-input"
                            v-model="settings.emergencyContactPhone"
                            placeholder="手机号"
                            type="number"
                            maxlength="11"
                            @blur="onSettingChange('emergencyContactPhone', settings.emergencyContactPhone)"
                        />
                    </view>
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
                        <text class="setting-desc">当前版本 v{{ currentVersion }}</text>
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
import { getSettings, updateSettings, getAppVersion } from '@/api/request.js'

export default {
    components: {
        Icon
    },
    data() {
        return {
            settings: {
                checkinReminderMinutes: 15,
                aiReminder: true,
                emergencyContactName: '',
                emergencyContactPhone: '',
                autoLocation: true
            },
            // 提醒时间选项
            reminderOptions: [
                { label: '5分钟', value: 5 },
                { label: '10分钟', value: 10 },
                { label: '15分钟', value: 15 },
                { label: '30分钟', value: 30 }
            ],
            currentVersion: '1.0.0',
            cacheSize: '0 KB'
        }
    },
    computed: {
        reminderIndex() {
            const index = this.reminderOptions.findIndex(
                item => item.value === this.settings.checkinReminderMinutes
            )
            return index >= 0 ? index : 2 // 默认15分钟
        },
        reminderLabel() {
            const option = this.reminderOptions[this.reminderIndex]
            return option ? option.label : '15分钟'
        }
    },
    onLoad() {
        this.loadSettings()
        this.loadVersion()
        this.calculateCache()
    },
    methods: {
        // 加载设置（从后端API）
        async loadSettings() {
            try {
                const res = await getSettings()
                this.settings = {
                    checkinReminderMinutes: res.checkinReminderMinutes ?? 15,
                    aiReminder: res.aiReminder ?? true,
                    emergencyContactName: res.emergencyContactName ?? '',
                    emergencyContactPhone: res.emergencyContactPhone ?? '',
                    autoLocation: uni.getStorageSync('appSettings')?.autoLocation ?? true
                }
                // 保存到本地
                uni.setStorageSync('appSettings', {
                    checkinReminderMinutes: this.settings.checkinReminderMinutes,
                    aiReminder: this.settings.aiReminder,
                    autoLocation: this.settings.autoLocation
                })
            } catch (e) {
                console.error('加载设置失败:', e)
                // 从本地存储加载
                const savedSettings = uni.getStorageSync('appSettings')
                if (savedSettings) {
                    this.settings = { ...this.settings, ...savedSettings }
                }
            }
        },

        // 加载版本信息
        async loadVersion() {
            try {
                const res = await getAppVersion()
                this.currentVersion = res.version || '1.0.0'
            } catch (e) {
                console.error('获取版本失败:', e)
            }
        },

        // 提醒时间变化
        onReminderChange(e) {
            const index = e.detail.value
            const option = this.reminderOptions[index]
            this.settings.checkinReminderMinutes = option.value
            this.onSettingChange('checkinReminderMinutes', option.value)
        },

        // 后端设置变更（云同步）
        async onSettingChange(key, value) {
            try {
                await updateSettings({ [key]: value })
                // 更新本地存储
                const local = uni.getStorageSync('appSettings') || {}
                uni.setStorageSync('appSettings', { ...local, [key]: value })
            } catch (e) {
                console.error('保存设置失败:', e.message || e)
                uni.showToast({ title: '保存失败: ' + (e.message || '未知错误'), icon: 'none', duration: 2000 })
            }
        },

        // 本地设置变更（不同步到后端）
        onLocalSettingChange(key, value) {
            const local = uni.getStorageSync('appSettings') || {}
            uni.setStorageSync('appSettings', { ...local, [key]: value })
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
        async checkUpdate() {
            try {
                const res = await getAppVersion()
                const latestVersion = res.version || '1.0.0'
                if (latestVersion !== this.currentVersion) {
                    uni.showModal({
                        title: '发现新版本',
                        content: `最新版本：${latestVersion}`,
                        showCancel: false
                    })
                } else {
                    uni.showToast({
                        title: '已是最新版本',
                        icon: 'success'
                    })
                }
            } catch (e) {
                uni.showToast({
                    title: '检查更新失败',
                    icon: 'none'
                })
            }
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
                        setTimeout(() => {
                            uni.reLaunch({ url: '/pages/login/index' })
                        }, 1500)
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
                        uni.removeStorageSync('token')
                        uni.removeStorageSync('userInfo')
                        uni.$emit('user-logout')
                        uni.showToast({
                            title: '已退出登录',
                            icon: 'success'
                        })
                        setTimeout(() => {
                            uni.reLaunch({ url: '/pages/login/index' })
                        }, 1500)
                    }
                }
            })
        }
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

/* picker */
.picker-value {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 14px;
    color: var(--accent-orange);
}

/* 输入框 */
.setting-input {
    font-size: 14px;
    color: var(--text-primary);
    margin-top: 4px;
    padding: 6px 0;
    border-bottom: 1px solid var(--border-light);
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
