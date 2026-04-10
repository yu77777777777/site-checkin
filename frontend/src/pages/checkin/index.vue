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
                    <Icon name="rotate-ccw" :size="20" color="#D97757" />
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
                <Icon name="bot" :size="18" color="#fff" />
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
                <view class="ai-modal-title-row">
                    <Icon name="alert-triangle" :size="22" color="#e74c3c" />
                    <text class="ai-modal-title">安全提醒</text>
                </view>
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
                    <view class="ai-chat-title-row">
                        <Icon name="bot" :size="20" color="#fff" />
                        <text class="ai-chat-title">AI 安全助手</text>
                    </view>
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
// 导入图标组件
import Icon from '@/components/Icon.vue'

export default {
    components: {
        Icon
    },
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
            // 检查登录状态
            const token = uni.getStorageSync('token');
            if (!token) {
                uni.navigateTo({ url: '/pages/login/index' });
                return;
            }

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
        // 更新时间
        this.updateTime();
        this.timer = setInterval(() => {
            this.updateTime();
        }, 1000);

        // 获取位置
        this.getLocation();

        // 获取今日打卡记录（已登录才获取）
        const token = uni.getStorageSync('token');
        if (token) {
            this.fetchTodayRecords();
        }

        // 监听登录成功事件（使用箭头函数包装，避免 this 上下文问题）
        this.loginSuccessHandler = () => {
            if (typeof this.onLoginSuccess === 'function') {
                this.onLoginSuccess();
            }
        };
        uni.$on('login-success', this.loginSuccessHandler);
    },

    // 页面显示时
    onShow() {
        // 每次显示时检查登录状态并刷新打卡记录
        const token = uni.getStorageSync('token');
        if (token) {
            this.fetchTodayRecords();
        }
    },

    // 登录成功回调
    onLoginSuccess() {
        // 刷新今日记录
        this.fetchTodayRecords();
    },

    // 页面卸载时
    onUnload() {
        if (this.timer) {
            clearInterval(this.timer);
        }
        this.stopFaceCamera();
        // 移除事件监听
        uni.$off('login-success', this.loginSuccessHandler);
    }
}
</script>

<style>
/* ============================================
   AI 工地打卡系统 - 温暖工业风
   Warm Industrial Theme
   配色：米白 + 珊瑚橙 + 工业蓝
   ============================================ */

/* ========== CSS 变量 - 温暖工业色板 ========== */
page {
    /* 背景色 - 温暖米白，带极淡的暖色调 */
    --bg-page: #F5F0EB;
    --bg-card: #FFFFFF;

    /* 上班按钮 - 珊瑚橙，温暖但不刺眼 */
    --accent-orange: #D97757;
    --accent-orange-light: #e98363;
    --accent-orange-dark: #c96b4b;
    --accent-orange-border: #a85638;

    /* 下班按钮 - 工业蓝，稳定可靠 */
    --accent-blue: #5B8FF9;
    --accent-blue-light: #6ca1f9;
    --accent-blue-dark: #4a7bd9;
    --accent-blue-border: #3a6bc9;

    /* AI 助手 - 紫蓝渐变，科技感 */
    --accent-purple: #667EEA;
    --accent-purple-dark: #764BA2;

    /* 文字层次 */
    --text-primary: #1a1a1a;
    --text-secondary: #666666;
    --text-muted: #999999;

    /* 状态色 */
    --success: #52c41a;
    --danger: #e74c3c;

    /* 边框与阴影 */
    --border-light: #f0f0f0;
    --shadow-card: 0 2px 8px rgba(0, 0, 0, 0.04), 0 8px 24px rgba(0, 0, 0, 0.06);
    --shadow-hover: 0 4px 12px rgba(0, 0, 0, 0.08), 0 12px 32px rgba(0, 0, 0, 0.08);
}

/* ========== 页面容器 ========== */
.container {
    background-color: var(--bg-page);
    min-height: 100vh;
    padding: 20px;
    /* 极淡的噪点纹理增加深度 */
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)' opacity='0.03'/%3E%3C/svg%3E");
}

/* ========== 时间区域 - 核心视觉焦点 ========== */
.time-section {
    text-align: center;
    padding: 36px 24px;
    background: var(--bg-card);
    border-radius: 20px;
    margin-bottom: 20px;
    box-shadow: var(--shadow-card);
    position: relative;
    overflow: hidden;
}

/* 顶部装饰线 - 温暖的晨曦感 */
.time-section::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: linear-gradient(90deg, transparent, var(--accent-orange) 20%, var(--accent-orange) 80%, transparent);
    opacity: 0.7;
}

.date {
    display: block;
    font-size: 13px;
    color: var(--text-muted);
    margin-bottom: 8px;
    letter-spacing: 4px;
    text-transform: uppercase;
    font-weight: 500;
}

.time {
    display: block;
    font-size: 54px;
    font-weight: 700;
    color: var(--text-primary);
    letter-spacing: 4px;
    font-variant-numeric: tabular-nums;
    line-height: 1;
    /* 微妙的时间光晕 */
    text-shadow: 0 2px 12px rgba(217, 119, 87, 0.12);
}

.week {
    display: inline-block;
    font-size: 12px;
    color: var(--accent-orange);
    margin-top: 14px;
    padding: 6px 18px;
    background: rgba(217, 119, 87, 0.08);
    border-radius: 20px;
    letter-spacing: 2px;
    font-weight: 500;
}

/* ========== 位置区域 ========== */
.location-section {
    background: var(--bg-card);
    border-radius: 20px;
    padding: 20px;
    margin-bottom: 20px;
    box-shadow: var(--shadow-card);
}

.retry-btn {
    display: block;
    font-size: 13px;
    color: var(--accent-orange);
    text-align: center;
    letter-spacing: 1px;
    cursor: pointer;
    padding: 10px;
    transition: all 0.2s ease;
    border-radius: 8px;
}

.retry-btn:active {
    background: rgba(217, 119, 87, 0.1);
}

.map-container {
    position: relative;
    border-radius: 16px;
    overflow: hidden;
    box-shadow: var(--shadow-card);
    border: 1px solid rgba(0, 0, 0, 0.05);
}

.map {
    width: 100%;
    height: 220px;
    display: block;
}

.relocate-btn {
    position: absolute;
    right: 12px;
    bottom: 12px;
    width: 42px;
    height: 42px;
    background: var(--bg-card);
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    cursor: pointer;
    z-index: 1000;
    transition: all 0.2s ease;
    border: 1px solid rgba(0, 0, 0, 0.05);
}

.relocate-btn:active {
    transform: scale(0.94);
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
}

/* ========== 打卡按钮区域 ========== */
.checkin-section {
    text-align: center;
    padding: 44px 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 18px;
}

/* 打卡按钮基础样式 */
.checkin-btn {
    width: 150px;
    height: 150px;
    border-radius: 75px;
    border: none;
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
    cursor: pointer;
    outline: none;
    /* 统一的过渡 */
    transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
}

/* 上班按钮 - 保留原有硅胶质感（用户要求） */
.checkin-btn {
    background-image: linear-gradient(180deg, #e98363 0%, #D97757 50%, #c96b4b 100%);
    border: 3px solid #a85638;
    box-shadow:
        /* 内阴影 - 硅胶通透感 */
        inset 0 4px 12px rgba(255, 255, 255, 0.35),
        inset 0 -4px 12px rgba(0, 0, 0, 0.2),
        /* 外阴影 - 立体感 */
        6px 6px 20px rgba(0, 0, 0, 0.25),
        -3px -3px 10px rgba(255, 255, 255, 0.3);
}

.checkin-btn:active {
    box-shadow:
        inset 0 4px 16px rgba(0, 0, 0, 0.25),
        3px 3px 10px rgba(0, 0, 0, 0.2),
        -2px -2px 6px rgba(255, 255, 255, 0.2);
    transform: translateY(4px);
}

/* 下班按钮 - 同样硅胶质感，蓝色调 */
.checkin-btn.off-btn {
    background-image: linear-gradient(180deg, #6ca1f9 0%, #5B8FF9 50%, #4a7bd9 100%);
    border: 3px solid #3a6bc9;
    box-shadow:
        inset 0 4px 12px rgba(255, 255, 255, 0.35),
        inset 0 -4px 12px rgba(0, 0, 0, 0.2),
        6px 6px 20px rgba(0, 0, 0, 0.25),
        -3px -3px 10px rgba(255, 255, 255, 0.3);
}

.checkin-btn.off-btn:active {
    box-shadow:
        inset 0 4px 16px rgba(0, 0, 0, 0.25),
        3px 3px 10px rgba(0, 0, 0, 0.2),
        -2px -2px 6px rgba(255, 255, 255, 0.2);
    transform: translateY(4px);
}

/* 已完成状态 - 柔和的灰色调 */
.checkin-btn.disabled {
    background-image: linear-gradient(180deg, #e8e8e8 0%, #d5d5d5 50%, #c8c8c8 100%);
    border: 3px solid #bbb;
    box-shadow:
        inset 0 2px 8px rgba(255, 255, 255, 0.3),
        inset 0 -2px 8px rgba(0, 0, 0, 0.1),
        4px 4px 12px rgba(0, 0, 0, 0.1);
}

.checkin-btn-text {
    color: #FFFFFF;
    font-size: 18px;
    font-weight: 700;
    letter-spacing: 4px;
    text-shadow: 0 2px 6px rgba(0, 0, 0, 0.2);
}

.checkin-hint {
    display: block;
    font-size: 12px;
    color: var(--text-muted);
    letter-spacing: 1px;
    margin-top: 6px;
}

/* ========== 打卡记录区域 ========== */
.record-section {
    background: var(--bg-card);
    border-radius: 20px;
    padding: 24px 20px;
    box-shadow: var(--shadow-card);
}

.record-title {
    font-size: 11px;
    color: var(--text-muted);
    margin-bottom: 20px;
    display: block;
    letter-spacing: 3px;
    text-transform: uppercase;
    font-weight: 500;
}

.record-row {
    display: flex;
    justify-content: space-around;
}

.record-item {
    text-align: center;
    padding: 22px 32px;
    background: rgba(0, 0, 0, 0.02);
    border-radius: 16px;
    min-width: 120px;
    position: relative;
    transition: all 0.3s ease;
}

/* 打卡状态指示灯 - 柔和发光 */
.record-item::before {
    content: '';
    position: absolute;
    top: 16px;
    right: 16px;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--text-muted);
    transition: all 0.4s ease;
}

.record-item.has-record::before {
    background: var(--success);
    box-shadow: 0 0 14px rgba(82, 196, 26, 0.6);
}

.record-label {
    display: block;
    font-size: 11px;
    color: var(--text-muted);
    margin-bottom: 10px;
    letter-spacing: 2px;
    text-transform: uppercase;
    font-weight: 500;
}

.record-time {
    display: block;
    font-size: 30px;
    font-weight: 700;
    color: var(--text-secondary);
    font-variant-numeric: tabular-nums;
    letter-spacing: 2px;
}

.record-time.success {
    color: var(--success);
    text-shadow: 0 2px 14px rgba(82, 196, 26, 0.3);
}

.reset-btn-wrapper {
    text-align: center;
    margin-top: 20px;
    padding-top: 20px;
    border-top: 1px solid var(--border-light);
}

.reset-btn {
    font-size: 12px;
    color: var(--text-muted);
    letter-spacing: 1px;
    transition: color 0.2s ease;
    padding: 8px 16px;
    border-radius: 6px;
}

.reset-btn:active {
    color: var(--accent-orange);
    background: rgba(217, 119, 87, 0.08);
}

/* ========== AI 助手入口 ========== */
.ai-test-section {
    margin-top: 20px;
    text-align: center;
}

.ai-test-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    padding: 14px 32px;
    background: linear-gradient(135deg, var(--accent-purple) 0%, var(--accent-purple-dark) 100%);
    border-radius: 30px;
    border: none;
    box-shadow: 0 4px 16px rgba(102, 126, 234, 0.3);
    transition: all 0.25s ease;
}

.ai-test-btn:active {
    transform: scale(0.96);
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
}

.ai-test-text {
    font-size: 14px;
    color: #fff;
    font-weight: 600;
    letter-spacing: 1px;
}

/* ========== 人脸识别弹窗 ========== */
.face-modal {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.7);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1000;
}

.face-modal-content {
    width: 90%;
    max-width: 340px;
    background: var(--bg-card);
    border-radius: 24px;
    padding: 24px;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.modal-title {
    display: block;
    text-align: center;
    font-size: 18px;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 20px;
    letter-spacing: 2px;
}

.camera-preview {
    position: relative;
    width: 100%;
    height: 280px;
    background: #000;
    border-radius: 18px;
    overflow: hidden;
    border: 2px solid rgba(0, 0, 0, 0.05);
}

.face-video {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

/* 人脸对准框 - 温暖科技感 */
.face-guide {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 140px;
    height: 180px;
    border: 2px solid var(--accent-orange);
    border-radius: 70px;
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
    color: var(--text-secondary);
    margin: 18px 0;
    letter-spacing: 0.5px;
}

.modal-btns {
    display: flex;
    justify-content: center;
    gap: 14px;
}

.modal-btn {
    flex: 1;
    max-width: 110px;
    height: 46px;
    border-radius: 23px;
    font-size: 14px;
    font-weight: 500;
    letter-spacing: 1px;
    border: none;
    transition: all 0.2s ease;
}

.modal-btn.cancel {
    background: rgba(0, 0, 0, 0.05);
    color: var(--text-secondary);
}

.modal-btn.cancel:active {
    background: rgba(0, 0, 0, 0.1);
}

.modal-btn.capture,
.modal-btn.confirm {
    background-image: linear-gradient(180deg, #e98363 0%, #D97757 100%);
    color: #fff;
    box-shadow: 0 4px 16px rgba(217, 119, 87, 0.35);
}

.modal-btn.capture:active,
.modal-btn.confirm:active {
    transform: scale(0.96);
    box-shadow: 0 2px 8px rgba(217, 119, 87, 0.3);
}

/* ========== AI 安全提醒弹窗 ========== */
.ai-modal {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.7);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1100;
}

.ai-modal-content {
    width: 85%;
    max-width: 320px;
    background: var(--bg-card);
    border-radius: 24px;
    padding: 28px 24px;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
    border: 1px solid rgba(231, 76, 60, 0.15);
}

.ai-modal-title-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    margin-bottom: 20px;
}

.ai-modal-title {
    font-size: 20px;
    font-weight: 700;
    color: var(--danger);
    letter-spacing: 2px;
}

.ai-reminder {
    background: rgba(231, 76, 60, 0.05);
    border-radius: 16px;
    padding: 18px;
    margin-bottom: 24px;
    border: 1px solid rgba(231, 76, 60, 0.1);
}

.ai-reminder-text {
    font-size: 14px;
    color: var(--text-primary);
    line-height: 1.7;
    white-space: pre-wrap;
}

.ai-modal-btns {
    display: flex;
    justify-content: center;
}

.ai-modal-btn {
    width: 140px;
    height: 46px;
    border-radius: 23px;
    font-size: 15px;
    font-weight: 600;
    letter-spacing: 1px;
    border: none;
}

.ai-modal-btn.confirm {
    background-image: linear-gradient(180deg, #e98363 0%, #D97757 100%);
    color: #fff;
    box-shadow: 0 4px 16px rgba(217, 119, 87, 0.35);
}

.ai-modal-btn.confirm:active {
    transform: scale(0.96);
}

/* ========== AI 对话弹窗 ========== */
.ai-chat-modal {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.7);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1200;
}

.ai-chat-content {
    width: 90%;
    max-width: 360px;
    height: 520px;
    background: var(--bg-card);
    border-radius: 24px;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.ai-chat-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 18px 20px;
    background: linear-gradient(135deg, var(--accent-purple) 0%, var(--accent-purple-dark) 100%);
}

.ai-chat-title-row {
    display: flex;
    align-items: center;
    gap: 8px;
}

.ai-chat-title {
    font-size: 16px;
    font-weight: 600;
    color: #fff;
    letter-spacing: 1px;
}

.ai-chat-close {
    font-size: 28px;
    color: rgba(255, 255, 255, 0.8);
    cursor: pointer;
    line-height: 1;
    transition: color 0.2s ease;
    padding: 0 4px;
}

.ai-chat-close:active {
    color: #fff;
}

.ai-chat-messages {
    flex: 1;
    padding: 16px;
    overflow-y: auto;
    background: #fafafa;
}

.chat-empty {
    text-align: center;
    padding: 50px 20px;
}

.chat-empty-text {
    font-size: 14px;
    color: var(--text-muted);
    line-height: 1.6;
}

/* 消息动画 */
.chat-message {
    margin-bottom: 14px;
    display: flex;
    animation: message-in 0.3s ease;
}

@keyframes message-in {
    from {
        opacity: 0;
        transform: translateY(10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.chat-message.user {
    justify-content: flex-end;
}

.chat-message.assistant {
    justify-content: flex-start;
}

.message-text {
    max-width: 78%;
    padding: 12px 16px;
    border-radius: 18px;
    font-size: 14px;
    line-height: 1.6;
}

.chat-message.user .message-text {
    background: linear-gradient(135deg, var(--accent-purple) 0%, var(--accent-purple-dark) 100%);
    color: #fff;
    border-bottom-right-radius: 6px;
}

.chat-message.assistant .message-text {
    background: var(--bg-card);
    color: var(--text-primary);
    border-bottom-left-radius: 6px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.chat-loading {
    text-align: center;
    padding: 16px;
}

.loading-text {
    font-size: 13px;
    color: var(--text-muted);
    animation: loading-dots 1.5s ease-in-out infinite;
}

@keyframes loading-dots {
    0%, 100% { opacity: 0.4; }
    50% { opacity: 1; }
}

.ai-chat-input {
    display: flex;
    padding: 14px 16px;
    gap: 12px;
    background: var(--bg-card);
    border-top: 1px solid var(--border-light);
}

.chat-input {
    flex: 1;
    height: 44px;
    padding: 0 16px;
    border: 1px solid var(--border-light);
    border-radius: 22px;
    font-size: 14px;
    background: #fafafa;
    color: var(--text-primary);
    outline: none;
    transition: all 0.2s ease;
}

.chat-input::placeholder {
    color: var(--text-muted);
}

.chat-input:focus {
    border-color: rgba(102, 126, 234, 0.5);
    background: var(--bg-card);
}

.chat-send-btn {
    padding: 0 22px;
    height: 44px;
    border-radius: 22px;
    background: linear-gradient(135deg, var(--accent-purple) 0%, var(--accent-purple-dark) 100%);
    color: #fff;
    font-size: 14px;
    font-weight: 600;
    letter-spacing: 1px;
    border: none;
    transition: all 0.2s ease;
}

.chat-send-btn:active:not([disabled]) {
    transform: scale(0.96);
}

.chat-send-btn[disabled] {
    opacity: 0.4;
}
</style>