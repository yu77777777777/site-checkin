<template>
    <view class="container">
        <view class="header">
            <text class="title">人脸录入</text>
            <text class="subtitle">请将面部对准框内，保持光线充足</text>
        </view>

        <!-- 摄像头区域 -->
        <view class="camera-section">
            <view class="camera-wrapper">
                <!-- 人脸框 -->
                <view class="face-frame"></view>
                <!-- 拍摄的照片预览 -->
                <image v-if="capturedImage" :src="capturedImage" class="captured-image" mode="aspectFill"></image>
            </view>
        </view>

        <!-- 状态提示 -->
        <view class="status-section">
            <text class="status-text" :class="statusClass">{{ statusText }}</text>
        </view>

        <!-- 操作按钮 -->
        <view class="action-section">
            <button v-if="!capturedImage" class="capture-btn" @click="capturePhoto" :disabled="isProcessing">
                <text class="btn-text">{{ isProcessing ? '处理中...' : '拍照' }}</text>
            </button>

            <view v-else class="btn-group">
                <button class="retry-btn" @click="retakePhoto">重拍</button>
                <button class="confirm-btn" @click="submitFace" :disabled="isProcessing">
                    {{ isProcessing ? '提交中...' : '确认录入' }}
                </button>
            </view>
        </view>

        <!-- 已录入状态 -->
        <view v-if="faceRegistered" class="registered-tip">
            <text class="tip-icon">✓</text>
            <text class="tip-text">人脸已录入</text>
        </view>
    </view>
</template>

<script>
import { registerFace, getFaceStatus } from '@/api/request.js'

export default {
    data() {
        return {
            video: null,
            stream: null,
            capturedImage: null,
            isProcessing: false,
            faceRegistered: false,
            statusText: '请点击拍照按钮'
        }
    },
    computed: {
        statusClass() {
            if (this.faceRegistered) return 'success'
            if (this.capturedImage) return 'info'
            return ''
        }
    },
    onLoad() {
        this.checkFaceStatus()
    },
    onReady() {
        this.initCamera()
    },
    onUnload() {
        this.stopCamera()
    },
    methods: {
        // 检查人脸录入状态
        async checkFaceStatus() {
            try {
                const res = await getFaceStatus()
                this.faceRegistered = res.face_registered
                if (this.faceRegistered) {
                    this.statusText = '人脸已录入，可重新录入'
                }
            } catch (e) {
                console.error('检查状态失败', e)
            }
        },

        // 初始化摄像头
        async initCamera() {
            console.log('=== initCamera 开始 ===')

            // H5 环境
            if (typeof navigator !== 'undefined' && navigator.mediaDevices) {
                try {
                    console.log('请求摄像头权限...')
                    const stream = await navigator.mediaDevices.getUserMedia({
                        video: { facingMode: 'user', width: 640, height: 480 }
                    })
                    console.log('摄像头权限获取成功:', stream)
                    this.stream = stream

                    // 动态创建 video 元素并插入
                    setTimeout(() => {
                        const wrapper = document.querySelector('.camera-wrapper')
                        console.log('找到 wrapper:', wrapper)
                        if (wrapper) {
                            // 创建 video 元素
                            const videoEl = document.createElement('video')
                            videoEl.id = 'faceVideo'
                            videoEl.className = 'camera'
                            videoEl.autoplay = true
                            videoEl.playsInline = true
                            videoEl.muted = true
                            videoEl.style.width = '100%'
                            videoEl.style.height = '100%'
                            videoEl.style.objectFit = 'cover'
                            videoEl.srcObject = stream

                            // 插入到 wrapper 的第一个位置
                            wrapper.insertBefore(videoEl, wrapper.firstChild)

                            this.video = videoEl
                            this.statusText = '摄像头已就绪'
                            console.log('摄像头绑定成功')
                        } else {
                            console.error('找不到 camera-wrapper')
                            this.statusText = '摄像头初始化失败'
                        }
                    }, 300)
                } catch (e) {
                    console.error('摄像头初始化失败', e)
                    this.statusText = '无法访问摄像头: ' + e.message
                    uni.showToast({ title: '无法访问摄像头', icon: 'none' })
                }
            } else {
                console.log('非浏览器环境或无 mediaDevices')
                this.statusText = '当前环境不支持摄像头'
            }
        },

        // 停止摄像头
        stopCamera() {
            if (this.stream) {
                this.stream.getTracks().forEach(track => track.stop())
            }
            // 移除动态创建的 video 元素
            if (this.video && this.video.parentNode) {
                this.video.parentNode.removeChild(this.video)
                this.video = null
            }
        },

        // 拍照
        capturePhoto() {
            if (!this.video && !this.stream) {
                uni.showToast({ title: '请先等待摄像头就绪', icon: 'none' })
                return
            }

            const videoEl = this.video
            if (!videoEl) {
                uni.showToast({ title: '摄像头未就绪', icon: 'none' })
                return
            }

            const canvas = document.createElement('canvas')
            canvas.width = videoEl.videoWidth || 640
            canvas.height = videoEl.videoHeight || 480
            const ctx = canvas.getContext('2d')
            ctx.drawImage(videoEl, 0, 0)

            this.capturedImage = canvas.toDataURL('image/jpeg', 0.8)
            this.statusText = '请确认照片是否清晰'
        },

        // 重拍
        retakePhoto() {
            this.capturedImage = null
            this.statusText = '请点击拍照按钮'
        },

        // 提交人脸
        async submitFace() {
            if (!this.capturedImage) return

            this.isProcessing = true
            this.statusText = '正在录入...'

            try {
                const res = await registerFace(this.capturedImage)
                if (res.success) {
                    this.faceRegistered = true
                    this.statusText = '录入成功！'
                    uni.showToast({ title: '录入成功', icon: 'success' })
                    setTimeout(() => {
                        uni.navigateBack()
                    }, 1500)
                } else {
                    this.statusText = res.message || '录入失败'
                }
            } catch (e) {
                this.statusText = e.message || '录入失败'
                uni.showToast({ title: e.message || '录入失败', icon: 'none' })
            } finally {
                this.isProcessing = false
            }
        }
    }
}
</script>

<style>
.container {
    min-height: 100vh;
    background-color: #F5F0EB;
    padding: 20px;
}

.header {
    text-align: center;
    padding: 20px 0;
}

.title {
    display: block;
    font-size: 22px;
    font-weight: 600;
    color: #1a1a1a;
    margin-bottom: 8px;
}

.subtitle {
    display: block;
    font-size: 13px;
    color: #666;
}

.camera-section {
    margin: 20px 0;
}

.camera-wrapper {
    position: relative;
    width: 100%;
    height: 350px;
    background-color: #000;
    border-radius: 12px;
    overflow: hidden;
}

.camera {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.face-frame {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 200px;
    height: 260px;
    border: 3px solid #D97757;
    border-radius: 100px;
    pointer-events: none;
}

.captured-image {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.status-section {
    text-align: center;
    padding: 15px 0;
}

.status-text {
    font-size: 14px;
    color: #666;
}

.status-text.success {
    color: #52c41a;
}

.status-text.info {
    color: #D97757;
}

.action-section {
    padding: 20px 0;
}

.capture-btn {
    width: 80px;
    height: 80px;
    border-radius: 40px;
    background: linear-gradient(180deg, #e98363, #D97757);
    margin: 0 auto;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 3px solid #a85638;
    box-shadow: 0 4px 12px rgba(217, 119, 87, 0.3);
}

.btn-text {
    color: #fff;
    font-size: 16px;
    font-weight: 600;
}

.btn-group {
    display: flex;
    justify-content: center;
    gap: 20px;
}

.retry-btn, .confirm-btn {
    flex: 1;
    max-width: 140px;
    height: 44px;
    border-radius: 22px;
    font-size: 15px;
    font-weight: 500;
}

.retry-btn {
    background-color: #f5f5f5;
    color: #666;
}

.confirm-btn {
    background: linear-gradient(180deg, #e98363, #D97757);
    color: #fff;
    border: none;
}

.registered-tip {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 15px;
    background-color: #f6ffed;
    border-radius: 8px;
    border: 1px solid #b7eb8f;
}

.tip-icon {
    color: #52c41a;
    font-size: 18px;
}

.tip-text {
    color: #52c41a;
    font-size: 14px;
}
</style>