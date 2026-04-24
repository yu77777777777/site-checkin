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
                <!-- #ifdef MP-WEIXIN -->
                <!-- 小程序原生相机组件 -->
                <camera
                    v-if="!capturedImage"
                    class="camera-element"
                    device-position="front"
                    flash="off"
                    @error="onCameraError"
                ></camera>
                <!-- #endif -->
                <!-- #ifndef MP-WEIXIN -->
                <!-- H5 摄像头会在 initCamera 中动态创建 -->
                <!-- #endif -->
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
            statusText: '请点击拍照按钮',
            cameraContext: null  // 小程序相机上下文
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

            // #ifdef MP-WEIXIN
            // 小程序环境：使用原生 camera 组件，已经在模板中渲染
            this.statusText = '请允许摄像头权限'
            // #endif

            // #ifndef MP-WEIXIN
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
            // #endif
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
            // #ifdef MP-WEIXIN
            // 小程序：使用原生 camera 组件拍照
            if (!this.cameraContext) {
                this.cameraContext = uni.createCameraContext()
            }

            this.cameraContext.takePhoto({
                quality: 'high',
                success: (res) => {
                    console.log('拍照成功', res)
                    // 读取临时文件并转换为 base64
                    uni.getFileSystemManager().readFile({
                        filePath: res.tempImagePath,
                        encoding: 'base64',
                        success: (readRes) => {
                            console.log('Base64转换成功')
                            this.capturedImage = 'data:image/jpeg;base64,' + readRes.data
                            this.statusText = '请确认照片是否清晰'
                        },
                        fail: (err) => {
                            console.error('读取文件失败', err)
                            uni.showToast({ title: '图片处理失败，请重试', icon: 'none' })
                        }
                    })
                },
                fail: (err) => {
                    console.error('拍照失败', err)
                    uni.showToast({ title: '拍照失败，请重试', icon: 'none' })
                }
            })
            // #endif

            // #ifndef MP-WEIXIN
            // H5：使用 video 元素截图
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
            // #endif
        },

        // 相机错误处理
        onCameraError(e) {
            console.error('相机错误', e)
            uni.showToast({ title: '相机出错: ' + (e.detail ? e.detail.errMsg : '未知错误'), icon: 'none' })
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
    min-height: 100vh;
    background-color: var(--bg-page);
    padding: 20px;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)' opacity='0.03'/%3E%3C/svg%3E");
}

/* ========== 头部区域 ========== */
.header {
    text-align: center;
    padding: 24px 0;
    background: var(--bg-card);
    border-radius: 20px;
    margin-bottom: 20px;
    box-shadow: var(--shadow-card);
    position: relative;
    overflow: hidden;
}

/* 顶部装饰线 */
.header::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: linear-gradient(90deg, transparent, var(--accent-orange) 20%, var(--accent-orange) 80%, transparent);
    opacity: 0.6;
}

.title {
    display: block;
    font-size: 20px;
    font-weight: 700;
    color: var(--text-primary);
    margin-bottom: 8px;
    letter-spacing: 2px;
}

.subtitle {
    display: block;
    font-size: 13px;
    color: var(--text-muted);
    letter-spacing: 1px;
}

/* ========== 摄像头区域 ========== */
.camera-section {
    margin: 20px 0;
}

.camera-wrapper {
    position: relative;
    width: 100%;
    height: 360px;
    background-color: #000;
    border-radius: 24px;
    overflow: hidden;
    box-shadow:
        var(--shadow-card),
        0 0 0 3px rgba(217, 119, 87, 0.1);
}

.camera {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

/* 小程序 camera 组件样式 */
.camera-element {
    width: 100%;
    height: 100%;
}

/* 人脸框 - 温暖科技感 */
.face-frame {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 160px;
    height: 200px;
    border: 3px solid var(--accent-orange);
    border-radius: 80px;
    pointer-events: none;
    box-shadow: 0 0 0 4px rgba(217, 119, 87, 0.2);
    animation: face-guide-pulse 2.5s ease-in-out infinite;
}

@keyframes face-guide-pulse {
    0%, 100% {
        box-shadow: 0 0 0 4px rgba(217, 119, 87, 0.2), inset 0 0 30px rgba(217, 119, 87, 0.1);
    }
    50% {
        box-shadow: 0 0 0 8px rgba(217, 119, 87, 0.15), inset 0 0 50px rgba(217, 119, 87, 0.15);
    }
}

.captured-image {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
}

/* ========== 状态提示 ========== */
.status-section {
    text-align: center;
    padding: 20px 0;
}

.status-text {
    font-size: 14px;
    color: var(--text-secondary);
    letter-spacing: 1px;
}

.status-text.success {
    color: var(--success);
    font-weight: 500;
}

.status-text.info {
    color: var(--accent-orange);
    font-weight: 500;
}

/* ========== 操作按钮 ========== */
.action-section {
    padding: 24px 0;
}

/* 拍照按钮 - 硅胶质感 */
.capture-btn {
    width: 88px;
    height: 88px;
    border-radius: 44px;
    background: linear-gradient(180deg, #e98363 0%, #D97757 50%, #c96b4b 100%);
    margin: 0 auto;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 3px solid #a85638;
    box-shadow:
        inset 0 2px 6px rgba(255, 255, 255, 0.35),
        inset 0 -2px 6px rgba(0, 0, 0, 0.2),
        6px 6px 15px rgba(217, 119, 87, 0.35),
        -2px -2px 8px rgba(255, 255, 255, 0.3);
    transition: all 0.2s ease;
}

.capture-btn:active {
    box-shadow:
        inset 0 3px 8px rgba(0, 0, 0, 0.2),
        2px 2px 6px rgba(217, 119, 87, 0.25);
    transform: translateY(2px);
}

.btn-text {
    color: #fff;
    font-size: 16px;
    font-weight: 600;
    letter-spacing: 2px;
}

.btn-group {
    display: flex;
    justify-content: center;
    gap: 20px;
}

.retry-btn, .confirm-btn {
    flex: 1;
    max-width: 140px;
    height: 48px;
    border-radius: 24px;
    font-size: 15px;
    font-weight: 500;
    letter-spacing: 1px;
}

.retry-btn {
    background-color: #f5f5f5;
    color: var(--text-secondary);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.retry-btn:active {
    background-color: #eee;
}

.confirm-btn {
    background: linear-gradient(180deg, #e98363 0%, #D97757 50%, #c96b4b 100%);
    color: #fff;
    border: 2px solid #a85638;
    box-shadow:
        inset 0 2px 4px rgba(255, 255, 255, 0.3),
        4px 4px 12px rgba(217, 119, 87, 0.3);
}

.confirm-btn:active {
    transform: translateY(2px);
    box-shadow:
        inset 0 2px 6px rgba(0, 0, 0, 0.15),
        2px 2px 6px rgba(217, 119, 87, 0.25);
}

/* ========== 已录入状态 ========== */
.registered-tip {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    padding: 18px;
    background-color: rgba(82, 196, 26, 0.08);
    border-radius: 16px;
    border: 1px solid rgba(82, 196, 26, 0.2);
    margin-top: 20px;
}

.tip-icon {
    width: 28px;
    height: 28px;
    background: var(--success);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
    font-size: 14px;
}

.tip-text {
    color: var(--success);
    font-size: 14px;
    font-weight: 500;
    letter-spacing: 1px;
}
</style>