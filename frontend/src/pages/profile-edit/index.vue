<template>
    <view class="container">
        <!-- 表单区域 -->
        <view class="form-section">
            <!-- 头像区域 -->
            <view class="avatar-section">
                <view class="avatar-wrapper" @click="changeAvatar">
                    <image v-if="userInfo.avatar" class="avatar" :src="userInfo.avatar" mode="aspectFill"></image>
                    <view v-else class="avatar avatar-initials" :style="{ background: avatarColor }">
                        <text class="avatar-initials-text">{{ initials }}</text>
                    </view>
                    <view class="avatar-edit-badge">
                        <Icon name="camera" :size="14" color="#fff" />
                    </view>
                </view>
                <text class="avatar-hint">点击更换头像</text>
            </view>

            <!-- 表单列表 -->
            <view class="form-list">
                <view class="form-item">
                    <view class="form-label">姓名</view>
                    <input
                        class="form-input"
                        v-model="formData.name"
                        placeholder="请输入姓名"
                        placeholder-class="input-placeholder"
                    />
                </view>
                <view class="form-item">
                    <view class="form-label">工号</view>
                    <input
                        class="form-input"
                        v-model="formData.employee_id"
                        placeholder="请输入工号"
                        placeholder-class="input-placeholder"
                    />
                </view>
                <view class="form-item">
                    <view class="form-label">项目名称</view>
                    <input
                        class="form-input"
                        v-model="formData.project_name"
                        placeholder="请输入项目名称"
                        placeholder-class="input-placeholder"
                    />
                </view>
                <view class="form-item no-border">
                    <view class="form-label">手机号</view>
                    <text class="form-value">{{ userInfo.phone || '--' }}</text>
                </view>
            </view>
        </view>

        <!-- 保存按钮 -->
        <view class="action-section">
            <button class="save-btn" @click="saveProfile" :disabled="saving">
                <text v-if="!saving">保存修改</text>
                <text v-else>保存中...</text>
            </button>
        </view>
    </view>
</template>

<script>
import Icon from '@/components/Icon.vue'
import { getUserInfo, updateUserInfo } from '@/api/request.js'

export default {
    components: {
        Icon
    },
    data() {
        return {
            userInfo: {
                phone: '',
                name: '',
                employee_id: '',
                project_name: '',
                avatar: ''
            },
            formData: {
                name: '',
                employee_id: '',
                project_name: ''
            },
            saving: false
        }
    },
    computed: {
        initials() {
            const name = this.formData.name || this.userInfo.name || ''
            if (!name) return '?'
            if (name.length >= 2) {
                return name.slice(0, 2).toUpperCase()
            }
            return name.slice(0, 1).toUpperCase()
        },
        avatarColor() {
            const name = this.formData.name || this.userInfo.name || 'default'
            let hash = 0
            for (let i = 0; i < name.length; i++) {
                hash = name.charCodeAt(i) + ((hash << 5) - hash)
            }
            const colors = ['#D97757', '#5B8FF9', '#667EEA', '#52c41a', '#FAAD14', '#F5222D', '#722ED1']
            return colors[Math.abs(hash) % colors.length]
        }
    },
    onLoad() {
        this.loadUserInfo()
    },
    methods: {
        // 加载用户信息
        async loadUserInfo() {
            try {
                const res = await getUserInfo()
                this.userInfo = res
                this.formData = {
                    name: res.name || '',
                    employee_id: res.employee_id || '',
                    project_name: res.project_name || ''
                }
                // 如果本地有头像也一并加载
                const localUserInfo = uni.getStorageSync('userInfo')
                if (localUserInfo) {
                    this.userInfo = { ...this.userInfo, ...localUserInfo }
                }
            } catch (e) {
                console.error('加载用户信息失败', e)
            }
        },

        // 保存修改
        async saveProfile() {
            if (this.saving) return
            this.saving = true

            try {
                const res = await updateUserInfo(this.formData)
                // 更新本地存储
                const localUserInfo = uni.getStorageSync('userInfo') || {}
                uni.setStorageSync('userInfo', {
                    ...localUserInfo,
                    ...this.formData
                })

                uni.showToast({
                    title: '保存成功',
                    icon: 'success'
                })

                // 通知个人页面刷新数据
                uni.$emit('profile-updated')

                // 延迟返回，让用户看到成功提示
                setTimeout(() => {
                    uni.navigateBack()
                }, 1500)
            } catch (e) {
                uni.showToast({
                    title: e.message || '保存失败',
                    icon: 'none'
                })
            } finally {
                this.saving = false
            }
        },

        // 更换头像（目前仅提示）
        changeAvatar() {
            uni.showToast({
                title: '头像功能开发中',
                icon: 'none'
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
    --accent-orange-light: #e98363;
    --accent-orange-dark: #c96b4b;
    --accent-blue: #5B8FF9;
    --text-primary: #1a1a1a;
    --text-secondary: #666666;
    --text-muted: #999999;
    --success: #52c41a;
    --border-light: #f0f0f0;
    --shadow-card: 0 2px 8px rgba(0, 0, 0, 0.04), 0 8px 24px rgba(0, 0, 0, 0.06);
}

/* 暗黑模式 */
html.dark-mode page {
    --bg-page: #1a1a1a;
    --bg-card: #2a2a2a;
    --accent-orange: #E88B6A;
    --accent-orange-light: #f09a78;
    --accent-orange-dark: #d07a58;
    --accent-blue: #6B9AFF;
    --text-primary: #f0f0f0;
    --text-secondary: #b0b0b0;
    --text-muted: #707070;
    --success: #6bc441;
    --border-light: #3a3a3a;
    --shadow-card: 0 2px 8px rgba(0, 0, 0, 0.3), 0 8px 24px rgba(0, 0, 0, 0.4);
}

.container {
    background-color: var(--bg-page);
    min-height: 100vh;
    padding: 20px;
}

/* 头像区域 */
.avatar-section {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 30px 0;
    background-color: var(--bg-card);
    border-radius: 20px;
    margin-bottom: 20px;
    box-shadow: var(--shadow-card);
}

.avatar-wrapper {
    position: relative;
    margin-bottom: 12px;
}

.avatar {
    width: 88px;
    height: 88px;
    border-radius: 24px;
    background-color: #f5f5f5;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    border: 3px solid rgba(255, 255, 255, 0.9);
}

.avatar-initials {
    display: flex;
    align-items: center;
    justify-content: center;
}

.avatar-initials-text {
    font-size: 28px;
    font-weight: 700;
    color: #fff;
    letter-spacing: 2px;
}

.avatar-edit-badge {
    position: absolute;
    bottom: 0;
    right: 0;
    width: 28px;
    height: 28px;
    background: var(--accent-orange);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 2px solid #fff;
}

.avatar-hint {
    font-size: 12px;
    color: var(--text-muted);
    letter-spacing: 1px;
}

/* 表单列表 */
.form-section {
    background-color: var(--bg-card);
    border-radius: 20px;
    overflow: hidden;
    box-shadow: var(--shadow-card);
}

.form-list {
    padding: 0 20px;
}

.form-item {
    display: flex;
    align-items: center;
    padding: 18px 0;
    border-bottom: 1px solid var(--border-light);
}

.form-item.no-border {
    border-bottom: none;
}

.form-label {
    width: 90px;
    font-size: 15px;
    color: var(--text-primary);
    font-weight: 500;
    letter-spacing: 1px;
    flex-shrink: 0;
}

.form-input {
    flex: 1;
    font-size: 15px;
    color: var(--text-primary);
    text-align: right;
}

.input-placeholder {
    color: var(--text-muted);
    font-size: 15px;
}

.form-value {
    flex: 1;
    font-size: 15px;
    color: var(--text-muted);
    text-align: right;
}

/* 保存按钮 */
.action-section {
    margin-top: 30px;
    padding: 0 10px;
}

.save-btn {
    background: linear-gradient(180deg, #e98363 0%, #D97757 50%, #c96b4b 100%);
    color: #ffffff;
    width: 100%;
    height: 50px;
    border-radius: 25px;
    font-size: 16px;
    font-weight: 600;
    letter-spacing: 2px;
    border: 2px solid #a85638;
    box-shadow:
        inset 0 2px 6px rgba(255, 255, 255, 0.35),
        inset 0 -2px 6px rgba(0, 0, 0, 0.2),
        6px 6px 15px rgba(217, 119, 87, 0.35),
        -2px -2px 8px rgba(255, 255, 255, 0.3);
    display: flex;
    align-items: center;
    justify-content: center;
}

.save-btn:active {
    transform: scale(0.98);
}

.save-btn[disabled] {
    opacity: 0.7;
}
</style>
