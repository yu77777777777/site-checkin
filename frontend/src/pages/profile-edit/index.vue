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
import { getUserInfo, updateUserInfo, uploadAvatar } from '@/api/request.js'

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

                // 获取本地存储的用户信息
                const localUserInfo = uni.getStorageSync('userInfo') || {}

                // 合并后端和本地数据，优先使用后端数据
                this.userInfo = {
                    ...localUserInfo,
                    ...res
                }

                // formData 也使用同样的合并逻辑，确保显示已保存的数据
                this.formData = {
                    name: res.name || localUserInfo.name || '',
                    employee_id: res.employee_id || localUserInfo.employee_id || '',
                    project_name: res.project_name || localUserInfo.project_name || ''
                }
            } catch (e) {
                console.error('加载用户信息失败', e)
                // 如果API调用失败，则从本地存储加载
                const localUserInfo = uni.getStorageSync('userInfo')
                if (localUserInfo) {
                    this.userInfo = localUserInfo
                    this.formData = {
                        name: localUserInfo.name || '',
                        employee_id: localUserInfo.employee_id || '',
                        project_name: localUserInfo.project_name || ''
                    }
                }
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

        // 更换头像
        changeAvatar() {
            // 选择图片
            uni.chooseImage({
                count: 1,
                sizeType: ['compressed'], // 压缩图
                sourceType: ['album', 'camera'], // 相册和相机
                success: async (res) => {
                    const tempFilePath = res.tempFilePaths[0]

                    // 显示上传中提示
                    uni.showLoading({ title: '上传中...' })

                    try {
                        // 读取图片为 Base64
                        const base64 = await this.fileToBase64(tempFilePath)

                        // 调用 API 上传头像
                        const result = await uploadAvatar(base64)

                        // 更新本地显示
                        this.userInfo.avatar = result.avatar

                        // 同时更新本地存储
                        const localUserInfo = uni.getStorageSync('userInfo') || {}
                        uni.setStorageSync('userInfo', {
                            ...localUserInfo,
                            avatar: result.avatar
                        })

                        // 通知个人页面刷新数据
                        uni.$emit('profile-updated')

                        uni.showToast({
                            title: '头像更新成功',
                            icon: 'success'
                        })
                    } catch (e) {
                        console.error('头像上传失败', e)
                        uni.showToast({
                            title: e.message || '头像上传失败',
                            icon: 'none'
                        })
                    } finally {
                        uni.hideLoading()
                    }
                },
                fail: (err) => {
                    console.error('选择图片失败', err)
                    // 用户取消选择不提示
                    if (err.errMsg && !err.errMsg.includes('cancel')) {
                        uni.showToast({
                            title: '选择图片失败',
                            icon: 'none'
                        })
                    }
                }
            })
        },

        // 文件转 Base64
        fileToBase64(filePath) {
            return new Promise((resolve, reject) => {
                uni.getFileSystemManager().readFile({
                    filePath: filePath,
                    encoding: 'base64',
                    success: (res) => {
                        resolve(res.data)
                    },
                    fail: (err) => {
                        reject(err)
                    }
                })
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
