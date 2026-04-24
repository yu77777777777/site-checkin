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
            <!-- 定位状态栏 -->
            <view class="location-status-bar" v-if="locationStatus !== 'idle'">
                <view class="status-dot" :class="locationStatus"></view>
                <text class="status-text">{{ locationStatusText }}</text>
            </view>
            <!-- 重试按钮 -->
            <text class="retry-btn" v-if="!longitude || !latitude" @click="getLocation">点击获取位置</text>
            <!-- 地图容器 -->
            <view class="map-container" v-if="longitude && latitude">
                <!-- #ifdef MP-WEIXIN -->
                <map
                    id="locationMap"
                    class="map"
                    :latitude="mapLatitude"
                    :longitude="mapLongitude"
                    :scale="15"
                    :show-location="false"
                    :enable-overlooking="false"
                    :enable-zoom="true"
                    :enable-scroll="true"
                    :markers="markers"
                    :circles="circles"
                    @regionchange="onMapRegionChange"
                ></map>
                <!-- 中心脉冲标点 - 固定在地图中心 -->
                <view class="center-marker" :class="{ 'locating': locationStatus === 'locating' }">
                    <view class="marker-dot"></view>
                    <view class="marker-pulse"></view>
                </view>
                <!-- #endif -->
                <!-- #ifndef MP-WEIXIN -->
                <div id="locationMap" class="map"></div>
                <!-- #endif -->
                <!-- 重新定位按钮 -->
                <view class="relocate-btn" @click="relocate">
                    <Icon name="rotate-ccw" :size="20" color="#D97757" />
                </view>
                <!-- 位置信息 -->
                <view class="location-info" v-if="address">
                    <Icon name="map-pin" :size="14" color="#D97757" />
                    <text class="location-text">{{ address }}</text>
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

        <!-- 人脸识别弹窗 -->
        <view class="face-modal" v-if="showFaceModal">
            <view class="face-modal-content">
                <text class="modal-title">人脸识别验证</text>
                <view class="camera-preview">
                    <view class="face-guide"></view>
                    <!-- #ifdef MP-WEIXIN -->
                    <!-- 小程序原生相机组件 - 实时预览 -->
                    <camera
                        v-if="!capturedImage"
                        class="camera-element"
                        device-position="front"
                        flash="off"
                        @error="onCameraError"
                    ></camera>
                    <!-- #endif -->
                    <!-- #ifndef MP-WEIXIN -->
                    <!-- H5实时摄像头预览 -->
                    <video
                        v-if="!capturedImage && faceVideo"
                        class="face-video"
                        autoplay
                        playsinline
                        muted
                        :srcObject="faceStream ? faceStream : null"
                    ></video>
                    <!-- #endif -->
                    <!-- 拍照后的图片预览 -->
                    <image v-if="capturedImage" :src="capturedImage" class="captured-preview" mode="aspectFill"></image>
                </view>
                <text class="modal-hint">{{ faceHint }}</text>
                <view class="modal-btns">
                    <button class="modal-btn cancel" @click="closeFaceModal">取消</button>
                    <!-- #ifdef MP-WEIXIN -->
                    <button v-if="!capturedImage" class="modal-btn capture" @click="takePhoto">拍照</button>
                    <!-- #endif -->
                    <!-- #ifndef MP-WEIXIN -->
                    <button v-if="!capturedImage" class="modal-btn capture" @click="captureFace">拍照</button>
                    <!-- #endif -->
                    <button v-else class="modal-btn confirm" @click="verifyFace">验证</button>
                </view>
            </view>
        </view>

    </view>
</template>

<script>
// 导入API方法
import { doCheckIn, getTodayRecords, deleteTodayRecords, faceVerifyCheckin } from '@/api/request.js'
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
            longitude: null,          // 经度（实际打卡位置）
            latitude: null,           // 纬度（实际打卡位置）
            mapLatitude: null,        // 地图显示纬度（固定为定位时的位置）
            mapLongitude: null,       // 地图显示经度（固定为定位时的位置）
            markers: [],              // 地图标点
            circles: [],              // 打卡范围圆圈
            address: '',              // 地址名称
            locationStatus: 'idle',   // 定位状态: idle/locating/success/error
            isLoading: false,         // 是否正在加载
            todayRecords: {           // 今日打卡记录
                onTime: '',           // 上班打卡时间
                offTime: ''           // 下班打卡时间
            },
            showFaceModal: false,     // 人脸弹窗
            faceVideo: null,          // 视频元素
            faceStream: null,         // 摄像头流
            capturedImage: null,      // 拍摄的照片
            cameraContext: null,      // 相机上下文
            faceHint: '请将面部对准框内', // 提示文字
            pendingCheckType: null,  // 待打卡类型
            checkinRadius: 200        // 打卡范围半径（米）
        }
    },
    // 计算属性
    computed: {
        buttonText() {
            if (this.todayRecords.offTime) {
                return '已完成';
            } else if (this.todayRecords.onTime) {
                return '下班打卡';
            } else {
                return '上班打卡';
            }
        },
        locationStatusText() {
            const statusMap = {
                'idle': '等待定位',
                'locating': '定位中...',
                'success': '定位成功',
                'error': '定位失败'
            }
            return statusMap[this.locationStatus] || '等待定位'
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
            this.locationStatus = 'locating';
            uni.showLoading({ title: '定位中...' });
            this.getLocation();
        },

        // 获取位置
        getLocation() {
            const that = this;
            that.locationStatus = 'locating';

            uni.getLocation({
                type: 'gcj02',
                success: (res) => {
                    console.log('uni 定位成功', res);
                    uni.hideLoading();

                    // 保存实际打卡位置
                    that.longitude = res.longitude;
                    that.latitude = res.latitude;
                    that.mapLongitude = res.longitude;
                    that.mapLatitude = res.latitude;

                    // 创建地图标点 - 使用自定义橙色图标
                    that.markers = [{
                        id: 1,
                        latitude: res.latitude,
                        longitude: res.longitude,
                        width: 32,
                        height: 32,
                        iconPath: '/static/images/icons/marker-orange.png',
                        title: '我的位置'
                    }];

                    // 创建打卡范围圆圈
                    that.circles = [{
                        latitude: res.latitude,
                        longitude: res.longitude,
                        color: '#D9775788',      // 橙色半透明填充
                        fillColor: '#D9775733',  // 更淡的橙色填充
                        radius: that.checkinRadius,  // 200米范围
                        strokeWidth: 2
                    }];

                    // 获取地址信息（通过逆地理编码）
                    that.reverseGeocode(res.latitude, res.longitude);

                    // 定位成功
                    that.locationStatus = 'success';
                },
                fail: (err) => {
                    console.log('uni 定位失败', err);
                    uni.hideLoading();
                    that.locationStatus = 'error';

                    let errorMsg = '获取位置失败';
                    if (err.errMsg) {
                        if (err.errMsg.includes('auth deny')) {
                            errorMsg = '定位权限被拒绝，请允许位置权限';
                        } else if (err.errMsg.includes('timeout')) {
                            errorMsg = '定位超时，请重试';
                        } else if (err.errMsg.includes('no network')) {
                            errorMsg = '网络不可用，请检查网络';
                        }
                    }
                    uni.showToast({ title: errorMsg, icon: 'none', duration: 2000 });
                }
            });
        },

        // 逆地理编码 - 将经纬度转换为地址
        reverseGeocode(latitude, longitude) {
            // 使用高德地图 Web API 进行逆地理编码
            const key = 'api3e37756666c3fb37e82d14bd107f4733'; // 从 .env 获取
            const url = `https://restapi.amap.com/v3/geocode/regeo?key=${key}&location=${longitude},${latitude}&extensions=base`;

            uni.request({
                url: url,
                success: (res) => {
                    console.log('逆地理编码结果:', res);
                    if (res.data && res.data.status === '1' && res.data.regeocode) {
                        const addressComponent = res.data.regeocode.addressComponent;
                        const formattedAddress = res.data.regeocode.formatted_address;
                        // 简化地址显示
                        that.address = addressComponent.district || addressComponent.city || formattedAddress;
                    }
                },
                fail: (err) => {
                    console.log('逆地理编码失败', err);
                    that.address = `${latitude.toFixed(4)}, ${longitude.toFixed(4)}`;
                }
            });
        },

        // 地图区域变化事件（用户移动地图时触发）
        // 注意：这里不做任何操作，标点位置由 markers 属性固定，不会随地图移动
        onMapRegionChange(e) {
            // 用户拖动地图时，标点始终保持在 markers 指定的位置
            console.log('地图区域变化:', e.type);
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
            // #ifdef MP-WEIXIN
            // 小程序：使用原生 camera 组件，已经在模板中渲染
            // 相机上下文会在 takePhoto 时创建
            // #endif

            // #ifndef MP-WEIXIN
            // H5：使用摄像头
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
            // #endif
        },

        // 小程序拍照
        takePhoto() {
            // #ifdef MP-WEIXIN
            // 创建相机上下文
            if (!this.cameraContext) {
                this.cameraContext = uni.createCameraContext();
            }

            this.cameraContext.takePhoto({
                quality: 'high',
                success: (res) => {
                    console.log('拍照成功', res);
                    // 读取临时文件并转换为 base64
                    uni.getFileSystemManager().readFile({
                        filePath: res.tempImagePath,
                        encoding: 'base64',
                        success: (readRes) => {
                            console.log('Base64转换成功');
                            // 添加 data:image/jpeg;base64, 前缀
                            this.capturedImage = 'data:image/jpeg;base64,' + readRes.data;
                            this.faceHint = '点击验证完成打卡';
                        },
                        fail: (err) => {
                            console.error('读取文件失败', err);
                            uni.showToast({ title: '图片处理失败，请重试', icon: 'none' });
                        }
                    });
                },
                fail: (err) => {
                    console.error('拍照失败', err);
                    uni.showToast({ title: '拍照失败，请重试', icon: 'none' });
                }
            });
            // #endif
        },

        // 相机错误处理
        onCameraError(e) {
            console.error('相机错误', e);
            uni.showToast({ title: '相机出错: ' + (e.detail ? e.detail.errMsg : '未知错误'), icon: 'none' });
            this.closeFaceModal();
        },

        // 停止摄像头
        stopFaceCamera() {
            // #ifndef MP-WEIXIN
            if (this.faceStream) {
                this.faceStream.getTracks().forEach(track => track.stop());
                this.faceStream = null;
            }
            // 移除动态创建的 video 元素
            if (this.faceVideo && this.faceVideo.parentNode) {
                this.faceVideo.parentNode.removeChild(this.faceVideo);
                this.faceVideo = null;
            }
            // #endif
        },

        // 拍照（H5模式）
        captureFace() {
            // #ifndef MP-WEIXIN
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
            // #endif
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
        // 每次显示时刷新打卡记录，但不要重新获取位置
        // 位置只有在 onLoad 或用户点击刷新按钮时才获取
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

/* ========== 定位状态栏 ========== */
.location-status-bar {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 12px;
    padding: 8px 12px;
    background: rgba(217, 119, 87, 0.06);
    border-radius: 8px;
}

.status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--text-muted);
}

.status-dot.locating {
    background: var(--accent-orange);
    animation: pulse-dot 1.5s ease-in-out infinite;
}

.status-dot.success {
    background: var(--success);
}

.status-dot.error {
    background: var(--danger);
}

@keyframes pulse-dot {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.5; transform: scale(1.2); }
}

.status-text {
    font-size: 12px;
    color: var(--text-secondary);
    letter-spacing: 1px;
}

/* ========== 中心脉冲标点 ========== */
.center-marker {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -100%);
    z-index: 100;
    display: flex;
    flex-direction: column;
    align-items: center;
    pointer-events: none;
}

.marker-dot {
    width: 16px;
    height: 16px;
    background: var(--accent-orange);
    border: 3px solid #fff;
    border-radius: 50%;
    box-shadow: 0 2px 8px rgba(217, 119, 87, 0.5);
    z-index: 2;
}

.marker-pulse {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 40px;
    height: 10px;
    background: rgba(217, 119, 87, 0.25);
    border-radius: 50%;
    margin-top: 4px;
    z-index: 1;
}

/* 定位中脉冲动画 */
.center-marker.locating .marker-dot {
    animation: marker-locating 1s ease-in-out infinite;
}

.center-marker.locating .marker-pulse {
    animation: pulse-expand 1.5s ease-out infinite;
}

@keyframes marker-locating {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(1.1); }
}

@keyframes pulse-expand {
    0% {
        width: 30px;
        height: 8px;
        opacity: 0.8;
    }
    100% {
        width: 60px;
        height: 16px;
        opacity: 0;
    }
}

/* ========== 位置信息 ========== */
.location-info {
    position: absolute;
    bottom: 60px;
    left: 12px;
    right: 60px;
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 8px 12px;
    background: rgba(255, 255, 255, 0.95);
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.location-text {
    flex: 1;
    font-size: 12px;
    color: var(--text-secondary);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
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

.camera-element {
    width: 100%;
    height: 100%;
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
</style>