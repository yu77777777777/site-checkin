<template>
    <view class="container">
        <!-- 时间区域 -->
        <view class="time-section">
            <text class="date">{{ currentDate }}</text>
            <text class="time">{{ currentTime }}</text>
            <text class="week">{{ currentWeek }}</text>
        </view>

        <!-- 位置区域 -->
        <view class="location-section">
            <!-- 重试按钮 -->
            <text class="retry-btn" v-if="!longitude || !latitude" @click="getLocation">点击获取位置</text>
            <!-- 地图容器 -->
            <view class="map-container" v-if="longitude && latitude">
                <div id="locationMap" class="map"></div>
                <!-- 重新定位按钮 -->
                <view class="relocate-btn" @click="relocate">
                    <text class="relocate-icon">⟳</text>
                </view>
            </view>
        </view>

        <!-- 打卡按钮 -->
        <view class="checkin-section">
            <button
                class="checkin-btn"
                :class="{ 'off-btn': todayRecords.onTime && !todayRecords.offTime, 'disabled': todayRecords.offTime }"
                @click="handleCheckin"
                :disabled="todayRecords.offTime || isLoading"
            >
                <text class="checkin-btn-text">{{ buttonText }}</text>
            </button>

            <text class="checkin-hint" v-if="isLoading">处理中...</text>
            <text class="checkin-hint" v-else-if="todayRecords.offTime">今日打卡已完成</text>
            <text class="checkin-hint" v-else>点击按钮进行人脸识别打卡</text>
        </view>

        <!-- 今日打卡记录 -->
        <view class="record-section">
            <text class="record-title">今日打卡记录</text>
            <view class="record-row">
                <view class="record-item">
                    <text class="record-label">上班</text>
                    <text class="record-time" :class="{ 'success': todayRecords.onTime }">
                        {{ todayRecords.onTime || '--:--' }}
                    </text>
                </view>
                <view class="record-item">
                    <text class="record-label">下班</text>
                    <text class="record-time" :class="{ 'success': todayRecords.offTime }">
                        {{ todayRecords.offTime || '--:--' }}
                    </text>
                </view>
            </view>

            <!-- 重新打卡按钮 -->
            <view class="reset-btn-wrapper" v-if="todayRecords.onTime || todayRecords.offTime">
                <text class="reset-btn" @click="resetTodayRecords">重新打卡</text>
            </view>
        </view>

        <!-- AI 助手测试入口 -->
        <view class="ai-test-section">
            <button class="ai-test-btn" @click="openAiChatModal">
                <text class="ai-test-icon">🤖</text>
                <text class="ai-test-text">AI 安全助手</text>
            </button>
        </view>

        <!-- 人脸识别弹窗 -->
        <view class="face-modal" v-if="showFaceModal">
            <view class="face-modal-content">
                <text class="modal-title">人脸识别验证</text>
                <view class="camera-preview">
                    <view class="face-guide"></view>
                    <image v-if="capturedImage" :src="capturedImage" class="captured-preview" mode="aspectFill"></image>
                </view>
                <text class="modal-hint">{{ faceHint }}</text>
                <view class="modal-btns">
                    <button class="modal-btn cancel" @click="closeFaceModal">取消</button>
                    <button v-if="!capturedImage" class="modal-btn capture" @click="captureFace">拍照</button>
                    <button v-else class="modal-btn confirm" @click="verifyFace">验证</button>
                </view>
            </view>
        </view>

        <!-- AI 安全提醒弹窗 -->
        <view class="ai-modal" v-if="showAiModal">
            <view class="ai-modal-content">
                <text class="ai-modal-title">⚠️ 安全提醒</text>
                <view class="ai-reminder">
                    <text class="ai-reminder-text">{{ aiReminder }}</text>
                </view>
                <view class="ai-modal-btns">
                    <button class="ai-modal-btn confirm" @click="closeAiModal">我知道了</button>
                </view>
            </view>
        </view>

        <!-- AI 对话测试弹窗 -->
        <view class="ai-chat-modal" v-if="showAiChatModal">
            <view class="ai-chat-content">
                <view class="ai-chat-header">
                    <text class="ai-chat-title">🤖 AI 安全助手</text>
                    <text class="ai-chat-close" @click="closeAiChatModal">×</text>
                </view>
                <view class="ai-chat-messages">
                    <view class="chat-empty" v-if="aiChatMessages.length === 0">
                        <text class="chat-empty-text">你好！我是工地安全助手，有什么可以帮你的吗？</text>
                    </view>
                    <view v-for="(msg, index) in aiChatMessages" :key="index" :class="['chat-message', msg.role]">
                        <text class="message-text">{{ msg.content }}</text>
                    </view>
                    <view class="chat-loading" v-if="aiChatLoading">
                        <text class="loading-text">正在思考中...</text>
                    </view>
                </view>
                <view class="ai-chat-input">
                    <input
                        class="chat-input"
                        v-model="aiChatInput"
                        placeholder="输入问题..."
                        @confirm="sendAiChat"
                    />
                    <button class="chat-send-btn" @click="sendAiChat" :disabled="!aiChatInput || aiChatLoading">发送</button>
                </view>
            </view>
        </view>
    </view>
</template>

<script>
// 导入API方法
import { doCheckIn, getTodayRecords, deleteTodayRecords, faceVerifyCheckin, aiChat } from '@/api/request.js'

export default {
    data() {
        return {
            currentDate: '',          // 当前日期
            currentTime: '',          // 当前时间
            currentWeek: '',          // 当前星期
            timer: null,              // 定时器
            longitude: null,          // 经度
            latitude: null,           // 纬度
            isLoading: false,         // 是否正在加载
            todayRecords: {           // 今日打卡记录
                onTime: '',           // 上班打卡时间
                offTime: ''           // 下班打卡时间
            },
            map: null,                // 地图实例
            showFaceModal: false,     // 人脸弹窗
            faceVideo: null,          // 视频元素
            faceStream: null,         // 摄像头流
            capturedImage: null,      // 拍摄的照片
            faceHint: '请将面部对准框内', // 提示文字
            pendingCheckType: null,   // 待打卡类型
            showAiModal: false,       // AI 提醒弹窗
            aiReminder: '',           // AI 提醒内容
            showAiChatModal: false,   // AI 对话测试弹窗
            aiChatInput: '',          // AI 对话输入
            aiChatMessages: [],       // AI 对话消息列表
            aiChatLoading: false      // AI 对话加载中
        }
    },
    // 计算属性：根据打卡状态显示不同按钮文字
    computed: {
        buttonText() {
            if (this.todayRecords.offTime) {
                return '已完成';
            } else if (this.todayRecords.onTime) {
                return '下班打卡';
            } else {
                return '上班打卡';
            }
        }
    },
    methods: {
        // 更新时间
        updateTime() {
            const now = new Date();

            // 格式化日期
            const year = now.getFullYear();
            const month = now.getMonth() + 1;
            const day = now.getDate();
            this.currentDate = `${year}年${month}月${day}日`;

            // 格式化时间
            const hours = String(now.getHours()).padStart(2, '0');
            const minutes = String(now.getMinutes()).padStart(2, '0');
            const seconds = String(now.getSeconds()).padStart(2, '0');
            this.currentTime = `${hours}:${minutes}:${seconds}`;

            // 格式化星期
            const weekDays = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六'];
            this.currentWeek = weekDays[now.getDay()];
        },

        // 重新定位
        relocate() {
            uni.showLoading({ title: '定位中...' });
            this.getLocation();
        },

        // 获取位置
        getLocation() {
            const that = this;

            // 先尝试使用 uni.getLocation
            uni.getLocation({
                type: 'gcj02',
                success: (res) => {
                    console.log('uni 定位成功', res);
                    uni.hideLoading();
                    // 保存经纬度
                    that.longitude = res.longitude;
                    that.latitude = res.latitude;
                    // 等待 DOM 渲染完成后初始化地图
                    that.$nextTick(() => {
                        that.initMap();
                    });
                },
                fail: (err) => {
                    console.log('uni 定位失败', err);
                    // 如果 uni 定位失败，尝试 HTML5 定位
                    that.getHtml5Location();
                }
            });
        },

        // HTML5 定位（作为后备方案）
        getHtml5Location() {
            const that = this;

            if (!navigator.geolocation) {
                uni.hideLoading();
                uni.showToast({ title: '浏览器不支持定位', icon: 'none' });
                return;
            }

            navigator.geolocation.getCurrentPosition(
                (position) => {
                    console.log('HTML5 定位成功', position);
                    uni.hideLoading();
                    that.longitude = position.coords.longitude;
                    that.latitude = position.coords.latitude;
                    // 等待 DOM 渲染完成后初始化地图
                    that.$nextTick(() => {
                        that.initMap();
                    });
                },
                (error) => {
                    console.log('HTML5 定位失败', error);
                    uni.hideLoading();
                    let errorMsg = '获取位置失败';
                    if (error.code === 1) {
                        errorMsg = '定位被拒绝，请允许位置权限';
                    } else if (error.code === 2) {
                        errorMsg = '无法获取位置，请检查 GPS 是否开启';
                    } else if (error.code === 3) {
                        errorMsg = '定位超时，请点击重试';
                    }
                    uni.showToast({ title: errorMsg, icon: 'none' });
                    that.longitude = null;
                    that.latitude = null;
                },
                {
                    enableHighAccuracy: true,
                    timeout: 10000,
                    maximumAge: 0
                }
            );
        },

        // 初始化地图
        initMap() {
            const that = this;

            // 检查 Leaflet 是否加载
            if (typeof L === 'undefined') {
                console.error('Leaflet 库未加载');
                return;
            }

            // 检查地图容器是否存在
            const mapContainer = document.getElementById('locationMap');
            if (!mapContainer) {
                console.error('地图容器不存在');
                return;
            }

            console.log('开始初始化地图，容器尺寸:', mapContainer.offsetWidth, 'x', mapContainer.offsetHeight);

            // 如果地图未初始化
            if (!that.map) {
                // 创建地图实例（隐藏右下角名称）
                that.map = L.map('locationMap', {
                    center: [that.latitude, that.longitude],
                    zoom: 15,
                    zoomControl: true,
                    attributionControl: false
                });

                // 添加高德地图瓦片图层（国内访问更快）
                L.tileLayer('https://webrd0{s}.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}', {
                    subdomains: ['1', '2', '3', '4'],
                    maxZoom: 18
                }).addTo(that.map);

                // 添加标记
                L.marker([that.latitude, that.longitude])
                    .addTo(that.map);

                console.log('地图初始化完成');

                // 延迟刷新地图尺寸，确保完全显示
                setTimeout(() => {
                    that.map.invalidateSize();
                }, 200);
            } else {
                // 地图已存在，只更新中心点和标记
                that.map.setView([that.latitude, that.longitude], 15);
                // 清除现有标记
                that.map.eachLayer((layer) => {
                    if (layer instanceof L.Marker) {
                        that.map.removeLayer(layer);
                    }
                });
                // 添加新标记
                L.marker([that.latitude, that.longitude])
                    .addTo(that.map);
            }
        },

        // 获取今日打卡记录
        async fetchTodayRecords() {
            try {
                const records = await getTodayRecords();

                // 清空记录
                this.todayRecords = { onTime: '', offTime: '' };

                // 遍历记录，填充上班/下班时间
                records.forEach(record => {
                    const time = this.formatTime(record.check_time);
                    if (record.check_type === 'in') {
                        this.todayRecords.onTime = time;
                    } else if (record.check_type === 'out') {
                        this.todayRecords.offTime = time;
                    }
                });
            } catch (error) {
                console.log('获取打卡记录失败', error);
            }
        },

        // 格式化时间 (从 "2024-01-01T09:00:00" 提取 "09:00")
        formatTime(dateStr) {
            if (!dateStr) return '';
            const date = new Date(dateStr);
            const hours = String(date.getHours()).padStart(2, '0');
            const minutes = String(date.getMinutes()).padStart(2, '0');
            return `${hours}:${minutes}`;
        },

        // 打卡
        async doCheckin(type) {
            // 检查是否已打卡
            if (type === 'in' && this.todayRecords.onTime) {
                uni.showToast({ title: '今日已上班打卡', icon: 'none' });
                return;
            }
            if (type === 'out' && this.todayRecords.offTime) {
                uni.showToast({ title: '今日已下班打卡', icon: 'none' });
                return;
            }

            // 检查位置是否获取成功
            if (!this.longitude || !this.latitude) {
                uni.showToast({ title: '位置获取失败，请检查权限', icon: 'none' });
                return;
            }

            // 设置加载状态
            this.isLoading = true;

            try {
                // 调用打卡API
                await doCheckIn({
                    check_type: type,
                    longitude: this.longitude,
                    latitude: this.latitude,
                    address: `${this.latitude.toFixed(4)}, ${this.longitude.toFixed(4)}`
                });

                // 提示成功
                const typeText = type === 'in' ? '上班' : '下班';
                uni.showToast({
                    title: `${typeText}打卡成功`,
                    icon: 'success'
                });

                // 刷新今日记录
                await this.fetchTodayRecords();

            } catch (error) {
                uni.showToast({
                    title: error.message || '打卡失败',
                    icon: 'none'
                });
            } finally {
                this.isLoading = false;
            }
        },

        // 统一处理打卡（自动判断上班/下班）
        handleCheckin() {
            // 检查位置
            if (!this.longitude || !this.latitude) {
                uni.showToast({ title: '请先获取位置', icon: 'none' });
                return;
            }
            // 判断打卡类型
            if (!this.todayRecords.onTime) {
                this.pendingCheckType = 'in';
            } else if (!this.todayRecords.offTime) {
                this.pendingCheckType = 'out';
            } else {
                return;
            }
            // 打开人脸识别弹窗
            this.openFaceModal();
        },

        // 打开人脸识别弹窗
        async openFaceModal() {
            this.showFaceModal = true;
            this.capturedImage = null;
            this.faceHint = '请将面部对准框内';
            await this.$nextTick();
            this.initFaceCamera();
        },

        // 关闭人脸识别弹窗
        closeFaceModal() {
            this.showFaceModal = false;
            this.stopFaceCamera();
            this.capturedImage = null;
            this.pendingCheckType = null;
        },

        // 初始化人脸摄像头
        async initFaceCamera() {
            if (typeof navigator !== 'undefined' && navigator.mediaDevices) {
                try {
                    const stream = await navigator.mediaDevices.getUserMedia({
                        video: { facingMode: 'user', width: 480, height: 360 }
                    });
                    this.faceStream = stream;

                    // 动态创建 video 元素
                    setTimeout(() => {
                        const preview = document.querySelector('.camera-preview');
                        if (preview) {
                            const videoEl = document.createElement('video');
                            videoEl.id = 'checkinFaceVideo';
                            videoEl.className = 'face-video';
                            videoEl.autoplay = true;
                            videoEl.playsInline = true;
                            videoEl.muted = true;
                            videoEl.style.width = '100%';
                            videoEl.style.height = '100%';
                            videoEl.style.objectFit = 'cover';
                            videoEl.srcObject = stream;

                            preview.insertBefore(videoEl, preview.firstChild);
                            this.faceVideo = videoEl;
                        } else {
                            console.error('找不到 camera-preview');
                            this.closeFaceModal();
                        }
                    }, 300);
                } catch (e) {
                    console.error('摄像头初始化失败', e);
                    uni.showToast({ title: '无法访问摄像头: ' + e.message, icon: 'none' });
                    this.closeFaceModal();
                }
            }
        },

        // 停止摄像头
        stopFaceCamera() {
            if (this.faceStream) {
                this.faceStream.getTracks().forEach(track => track.stop());
                this.faceStream = null;
            }
            // 移除动态创建的 video 元素
            if (this.faceVideo && this.faceVideo.parentNode) {
                this.faceVideo.parentNode.removeChild(this.faceVideo);
                this.faceVideo = null;
            }
        },

        // 拍照
        captureFace() {
            const videoEl = this.faceVideo;
            if (!videoEl) {
                uni.showToast({ title: '摄像头未就绪', icon: 'none' });
                return;
            }
            const canvas = document.createElement('canvas');
            canvas.width = videoEl.videoWidth || 480;
            canvas.height = videoEl.videoHeight || 360;
            const ctx = canvas.getContext('2d');
            ctx.drawImage(videoEl, 0, 0);
            this.capturedImage = canvas.toDataURL('image/jpeg', 0.8);
            this.faceHint = '点击验证完成打卡';
        },

        // 验证人脸并打卡
        async verifyFace() {
            if (!this.capturedImage || !this.pendingCheckType) return;

            this.isLoading = true;
            this.faceHint = '验证中...';

            try {
                const res = await faceVerifyCheckin({
                    check_type: this.pendingCheckType,
                    image: this.capturedImage,
                    longitude: this.longitude,
                    latitude: this.latitude,
                    address: `${this.latitude.toFixed(4)}, ${this.longitude.toFixed(4)}`
                });

                if (res.success) {
                    const typeText = this.pendingCheckType === 'in' ? '上班' : '下班';
                    uni.showToast({ title: `${typeText}打卡成功`, icon: 'success' });
                    this.closeFaceModal();
                    await this.fetchTodayRecords();

                    // 如果有 AI 提醒，显示弹窗
                    if (res.ai_reminder) {
                        this.aiReminder = res.ai_reminder;
                        this.showAiModal = true;
                    }
                } else {
                    this.faceHint = res.message || '验证失败，请重试';
                    this.capturedImage = null;
                }
            } catch (e) {
                this.faceHint = e.message || '验证失败';
                this.capturedImage = null;
            } finally {
                this.isLoading = false;
            }
        },

        // 关闭 AI 提醒弹窗
        closeAiModal() {
            this.showAiModal = false;
            this.aiReminder = '';
        },

        // 打开 AI 对话测试弹窗
        openAiChatModal() {
            this.showAiChatModal = true;
            this.aiChatInput = '';
            this.aiChatMessages = [];
        },

        // 关闭 AI 对话测试弹窗
        closeAiChatModal() {
            this.showAiChatModal = false;
            this.aiChatInput = '';
        },

        // 发送 AI 对话消息
        async sendAiChat() {
            if (!this.aiChatInput.trim() || this.aiChatLoading) return;

            const userMessage = this.aiChatInput.trim();
            this.aiChatMessages.push({ role: 'user', content: userMessage });
            this.aiChatInput = '';
            this.aiChatLoading = true;

            try {
                const res = await aiChat(userMessage);
                if (res.success) {
                    this.aiChatMessages.push({ role: 'assistant', content: res.reply });
                } else {
                    this.aiChatMessages.push({ role: 'assistant', content: '抱歉，AI 服务暂时不可用。' });
                }
            } catch (e) {
                this.aiChatMessages.push({ role: 'assistant', content: '网络错误，请稍后重试。' });
            } finally {
                this.aiChatLoading = false;
            }
        },

        // 重新打卡（删除今日记录）
        resetTodayRecords() {
            uni.showModal({
                title: '提示',
                content: '确定要删除今日打卡记录吗？',
                success: async (res) => {
                    if (res.confirm) {
                        try {
                            await deleteTodayRecords();
                            uni.showToast({ title: '已删除', icon: 'success' });
                            // 刷新记录
                            await this.fetchTodayRecords();
                        } catch (error) {
                            uni.showToast({
                                title: error.message || '删除失败',
                                icon: 'none'
                            });
                        }
                    }
                }
            });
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

        // 更新时间
        this.updateTime();
        this.timer = setInterval(() => {
            this.updateTime();
        }, 1000);

        // 获取位置
        this.getLocation();

        // 获取今日打卡记录
        this.fetchTodayRecords();
    },

    // 页面卸载时
    onUnload() {
        if (this.timer) {
            clearInterval(this.timer);
        }
        this.stopFaceCamera();
    }
}
</script>

<style>
.container {
    background-color: #F5F0EB;
    min-height: 100vh;
    padding: 20px;
}

/* 时间区域 */
.time-section {
    text-align: center;
    padding: 30px 0;
    background-color: #ffffff;
    border-radius: 12px;
    margin-bottom: 20px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.date {
    display: block;
    font-size: 16px;
    color: #666;
    margin-bottom: 8px;
}

.time {
    display: block;
    font-size: 48px;
    font-weight: 600;
    color: #1a1a1a;
    letter-spacing: 2px;
}

.week {
    display: block;
    font-size: 14px;
    color: #999;
    margin-top: 8px;
}

/* 位置区域 */
.location-section {
    background-color: #ffffff;
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 20px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

/* 重试按钮 */
.retry-btn {
    display: block;
    font-size: 13px;
    color: #D97757;
    text-align: center;
    text-decoration: underline;
    cursor: pointer;
}

/* 地图容器 */
.map-container {
    position: relative;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    border: 2px solid #f0f0f0;
}

.map {
    width: 100%;
    height: 250px;
}

/* 重新定位按钮 */
.relocate-btn {
    position: absolute;
    right: 10px;
    bottom: 10px;
    width: 36px;
    height: 36px;
    background-color: rgba(255, 255, 255, 0.9);
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15);
    cursor: pointer;
    z-index: 1000;
}

.relocate-btn:active {
    background-color: rgba(255, 255, 255, 1);
    transform: scale(0.95);
}

.relocate-icon {
    font-size: 22px;
    color: #D97757;
}

/* 打卡按钮区域 */
.checkin-section {
    text-align: center;
    margin: 30px 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 15px;
}

.checkin-btn {
    width: 140px;
    height: 140px;
    border-radius: 70px;
    /* 硅胶质感：渐变 + 内阴影 + 外阴影 */
    background-image: linear-gradient(180deg, #e98363 0%, #D97757 50%, #c96b4b 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    /* 深色边框 */
    border: 3px solid #a85638;
    /* 内阴影 + 外阴影：营造通透硅胶感 */
    box-shadow:
        inset 0 3px 10px rgba(255, 255, 255, 0.35),  /* 内高光 */
        inset 0 -3px 10px rgba(0, 0, 0, 0.2),        /* 内阴影 */
        6px 6px 15px rgba(0, 0, 0, 0.25),            /* 外阴影 */
        -3px -3px 8px rgba(255, 255, 255, 0.25);     /* 外高光 */
    transition: all 0.2s ease;
}

.checkin-btn:active {
    /* 按下时阴影变小，模拟凹陷效果 */
    box-shadow:
        inset 0 4px 12px rgba(0, 0, 0, 0.2),
        3px 3px 8px rgba(0, 0, 0, 0.2),
        -2px -2px 5px rgba(255, 255, 255, 0.15);
    transform: translateY(3px);
}

.checkin-btn.off-btn {
    /* 下班按钮蓝色，同样的硅胶质感 */
    background-image: linear-gradient(180deg, #6ca1f9 0%, #5B8FF9 50%, #4a7bd9 100%);
    border: 3px solid #3a6bc9;
    box-shadow:
        inset 0 3px 10px rgba(255, 255, 255, 0.35),
        inset 0 -3px 10px rgba(0, 0, 0, 0.2),
        6px 6px 15px rgba(0, 0, 0, 0.25),
        -3px -3px 8px rgba(255, 255, 255, 0.25);
}

.checkin-btn.off-btn:active {
    box-shadow:
        inset 0 4px 12px rgba(0, 0, 0, 0.2),
        3px 3px 8px rgba(0, 0, 0, 0.2),
        -2px -2px 5px rgba(255, 255, 255, 0.15);
    transform: translateY(3px);
}

.checkin-btn.disabled {
    background: #d5d5d5;
    border-color: #bbb;
    box-shadow: none;
}

.checkin-btn-text {
    color: #ffffff;
    font-size: 18px;
    font-weight: 600;
}

.checkin-hint {
    display: block;
    font-size: 12px;
    color: #999;
    margin-top: 5px;
}

/* 打卡记录区域 */
.record-section {
    background-color: #ffffff;
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.record-title {
    font-size: 14px;
    color: #666;
    margin-bottom: 15px;
    display: block;
}

.record-row {
    display: flex;
    justify-content: space-around;
}

.record-item {
    text-align: center;
}

.record-label {
    display: block;
    font-size: 12px;
    color: #999;
    margin-bottom: 6px;
}

.record-time {
    display: block;
    font-size: 24px;
    font-weight: 600;
    color: #1a1a1a;
}

.record-time.success {
    color: #52c41a;
}

/* 重新打卡按钮 */
.reset-btn-wrapper {
    text-align: center;
    margin-top: 15px;
    padding-top: 15px;
    border-top: 1px solid #f0f0f0;
}

.reset-btn {
    font-size: 13px;
    color: #999;
    text-decoration: underline;
}

/* 人脸识别弹窗 */
.face-modal {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-color: rgba(0, 0, 0, 0.7);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1000;
}

.face-modal-content {
    width: 90%;
    max-width: 350px;
    background-color: #fff;
    border-radius: 16px;
    padding: 20px;
}

.modal-title {
    display: block;
    text-align: center;
    font-size: 18px;
    font-weight: 600;
    color: #1a1a1a;
    margin-bottom: 15px;
}

.camera-preview {
    position: relative;
    width: 100%;
    height: 260px;
    background-color: #000;
    border-radius: 12px;
    overflow: hidden;
}

.face-video {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.face-guide {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 160px;
    height: 200px;
    border: 2px solid #D97757;
    border-radius: 80px;
    pointer-events: none;
}

.captured-preview {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.modal-hint {
    display: block;
    text-align: center;
    font-size: 13px;
    color: #666;
    margin: 15px 0;
}

.modal-btns {
    display: flex;
    justify-content: center;
    gap: 15px;
}

.modal-btn {
    flex: 1;
    max-width: 100px;
    height: 40px;
    border-radius: 20px;
    font-size: 14px;
}

.modal-btn.cancel {
    background-color: #f5f5f5;
    color: #666;
}

.modal-btn.capture, .modal-btn.confirm {
    background: linear-gradient(180deg, #e98363, #D97757);
    color: #fff;
    border: none;
}

/* AI 安全提醒弹窗 */
.ai-modal {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-color: rgba(0, 0, 0, 0.7);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1100;
}

.ai-modal-content {
    width: 85%;
    max-width: 320px;
    background-color: #fff;
    border-radius: 16px;
    padding: 25px 20px;
}

.ai-modal-title {
    display: block;
    text-align: center;
    font-size: 18px;
    font-weight: 600;
    color: #e74c3c;
    margin-bottom: 15px;
}

.ai-reminder {
    background-color: #fff5f5;
    border-radius: 12px;
    padding: 15px;
    margin-bottom: 20px;
    border: 1px solid #ffe0e0;
}

.ai-reminder-text {
    font-size: 14px;
    color: #333;
    line-height: 1.6;
    white-space: pre-wrap;
}

.ai-modal-btns {
    display: flex;
    justify-content: center;
}

.ai-modal-btn {
    width: 120px;
    height: 42px;
    border-radius: 21px;
    font-size: 15px;
}

.ai-modal-btn.confirm {
    background: linear-gradient(180deg, #e98363, #D97757);
    color: #fff;
    border: none;
}

/* AI 助手测试入口 */
.ai-test-section {
    margin-top: 20px;
    text-align: center;
}

.ai-test-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 12px 24px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 25px;
    border: none;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.ai-test-icon {
    font-size: 18px;
}

.ai-test-text {
    font-size: 14px;
    color: #fff;
    font-weight: 500;
}

/* AI 对话弹窗 */
.ai-chat-modal {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-color: rgba(0, 0, 0, 0.7);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1200;
}

.ai-chat-content {
    width: 90%;
    max-width: 360px;
    height: 500px;
    background-color: #fff;
    border-radius: 16px;
    display: flex;
    flex-direction: column;
    overflow: hidden;
}

.ai-chat-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 15px 20px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.ai-chat-title {
    font-size: 16px;
    font-weight: 600;
    color: #fff;
}

.ai-chat-close {
    font-size: 24px;
    color: #fff;
    cursor: pointer;
    line-height: 1;
}

.ai-chat-messages {
    flex: 1;
    padding: 15px;
    overflow-y: auto;
    background-color: #f8f8f8;
}

.chat-empty {
    text-align: center;
    padding: 30px 20px;
}

.chat-empty-text {
    font-size: 14px;
    color: #999;
}

.chat-message {
    margin-bottom: 12px;
    display: flex;
}

.chat-message.user {
    justify-content: flex-end;
}

.chat-message.assistant {
    justify-content: flex-start;
}

.message-text {
    max-width: 80%;
    padding: 10px 14px;
    border-radius: 12px;
    font-size: 14px;
    line-height: 1.5;
}

.chat-message.user .message-text {
    background-color: #667eea;
    color: #fff;
}

.chat-message.assistant .message-text {
    background-color: #fff;
    color: #333;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.chat-loading {
    text-align: center;
    padding: 10px;
}

.loading-text {
    font-size: 12px;
    color: #999;
}

.ai-chat-input {
    display: flex;
    padding: 10px 15px;
    gap: 10px;
    background-color: #fff;
    border-top: 1px solid #eee;
}

.chat-input {
    flex: 1;
    height: 36px;
    padding: 0 12px;
    border: 1px solid #ddd;
    border-radius: 18px;
    font-size: 14px;
    background-color: #f5f5f5;
}

.chat-send-btn {
    padding: 0 16px;
    height: 36px;
    line-height: 36px;
    border-radius: 18px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: #fff;
    font-size: 14px;
    border: none;
}

.chat-send-btn[disabled] {
    opacity: 0.5;
}
</style>