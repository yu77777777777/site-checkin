<template>
    <view class="container">
        <!-- 月份选择 -->
        <view class="month-selector">
            <text class="month-btn prev" @click="prevMonth">‹</text>
            <text class="month-text">{{ currentYear }}年{{ currentMonth }}月</text>
            <text class="month-btn next" @click="nextMonth">›</text>
        </view>

        <!-- 统计信息 -->
        <view class="stats-bar">
            <view class="stats-item">
                <text class="stats-num">{{ stats.totalDays }}</text>
                <text class="stats-label">出勤天数</text>
            </view>
            <view class="stats-item">
                <text class="stats-num">{{ workHoursData.totalHours }}</text>
                <text class="stats-label">总工时</text>
            </view>
            <view class="stats-item">
                <text class="stats-num">{{ stats.lateDays }}</text>
                <text class="stats-label">迟到次数</text>
            </view>
        </view>

        <!-- 工时柱状图 - 小程序用自定义CSS图表 -->
        <view class="chart-section">
            <text class="chart-title">每日工时</text>
            <!-- #ifdef MP-WEIXIN -->
            <view class="simple-bar-chart" v-if="workHoursData.dailyHours && workHoursData.dailyHours.length > 0">
                <view class="bar-item" v-for="(item, index) in workHoursData.dailyHours" :key="index">
                    <text class="bar-label">{{ item.day }}日</text>
                    <view class="bar-track">
                        <view class="bar-fill" :style="{ width: (item.work_hours / maxWorkHours * 100) + '%' }"></view>
                    </view>
                    <text class="bar-value">{{ item.work_hours }}h</text>
                </view>
            </view>
            <view class="chart-empty" v-else>
                <text class="chart-empty-text">暂无工时数据</text>
            </view>
            <!-- #endif -->
            <!-- #ifndef MP-WEIXIN -->
            <view class="chart-container" v-if="workHoursData.dailyHours && workHoursData.dailyHours.length > 0">
                <div id="workHoursChart" class="chart"></div>
            </view>
            <view class="chart-empty" v-else>
                <text class="chart-empty-text">暂无工时数据</text>
            </view>
            <!-- #endif -->
        </view>

        <!-- 出勤统计 - 小程序用卡片展示 -->
        <view class="chart-section">
            <text class="chart-title">出勤统计</text>
            <!-- #ifdef MP-WEIXIN -->
            <view class="stats-cards" v-if="stats.totalDays > 0">
                <view class="stats-card normal">
                    <text class="stats-card-num">{{ stats.normalDays }}</text>
                    <text class="stats-card-label">正常</text>
                </view>
                <view class="stats-card late">
                    <text class="stats-card-num">{{ stats.lateDays }}</text>
                    <text class="stats-card-label">迟到</text>
                </view>
                <view class="stats-card early">
                    <text class="stats-card-num">{{ stats.earlyLeaveDays }}</text>
                    <text class="stats-card-label">早退</text>
                </view>
            </view>
            <view class="chart-empty" v-else>
                <text class="chart-empty-text">暂无出勤数据</text>
            </view>
            <!-- #endif -->
            <!-- #ifndef MP-WEIXIN -->
            <view class="chart-container" v-if="stats.totalDays > 0">
                <div id="attendanceChart" class="chart"></div>
            </view>
            <view class="chart-empty" v-else>
                <text class="chart-empty-text">暂无出勤数据</text>
            </view>
            <!-- #endif -->
        </view>

        <!-- 加载中提示 -->
        <view class="loading-tip" v-if="isLoading">
            <text>加载中...</text>
        </view>

        <!-- 空数据提示 -->
        <view class="empty-tip" v-if="!isLoading && recordList.length === 0">
            <text>暂无打卡记录</text>
        </view>

        <!-- 打卡记录列表 -->
        <view class="record-list">
            <view
                class="record-card"
                v-for="(item, index) in recordList"
                :key="index"
            >
                <view class="record-header">
                    <text class="record-date">{{ item.date }}</text>
                    <text class="record-week">{{ item.week }}</text>
                </view>
                <view class="record-body">
                    <view class="record-row">
                        <text class="record-label">上班</text>
                        <text class="record-time" :class="item.onTimeLate ? 'late' : ''">
                            {{ item.onTime || '--:--' }}
                        </text>
                        <view class="record-status" v-if="item.onTime">
                            <Icon name="check-circle" :size="18" color="#52c41a" />
                        </view>
                    </view>
                    <view class="record-row">
                        <text class="record-label">下班</text>
                        <text class="record-time">{{ item.offTime || '--:--' }}</text>
                        <view class="record-status" v-if="item.offTime">
                            <Icon name="check-circle" :size="18" color="#52c41a" />
                        </view>
                    </view>
                    <view class="record-row" v-if="item.address">
                        <text class="record-label">位置</text>
                        <text class="record-location">
                            <Icon name="map-pin" :size="14" color="#D97757" class="location-icon" />
                            {{ item.address }}
                        </text>
                    </view>
                </view>
            </view>
        </view>
    </view>
</template>

<script>
// 导入API方法
import { getMonthRecords, getStats, getWorkHours } from '@/api/request.js'
import Icon from '@/components/Icon.vue'

export default {
    components: { Icon },
    data() {
        return {
            currentYear: 0,    // 当前选中年份
            currentMonth: 0,   // 当前选中月份
            isLoading: false,  // 是否正在加载
            stats: {
                totalDays: 0,
                normalDays: 0,
                lateDays: 0,
                earlyLeaveDays: 0
            },
            workHoursData: {
                dailyHours: [],
                totalHours: 0
            },
            recordList: [],         // 打卡记录列表
            workHoursChart: null,   // 工时图表实例 (H5用)
            attendanceChart: null   // 出勤图表实例 (H5用)
        }
    },

    computed: {
        // 计算最大工时用于柱状图比例
        maxWorkHours() {
            if (!this.workHoursData.dailyHours || this.workHoursData.dailyHours.length === 0) {
                return 12; // 默认最大12小时
            }
            const max = Math.max(...this.workHoursData.dailyHours.map(item => item.work_hours || 0));
            return max > 0 ? max : 12;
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

        // 初始化为当前年月
        const now = new Date();
        this.currentYear = now.getFullYear();
        this.currentMonth = now.getMonth() + 1;

        // 加载数据
        this.loadRecords();
    },

    methods: {
        // 上一月
        prevMonth() {
            if (this.currentMonth === 1) {
                this.currentMonth = 12;
                this.currentYear--;
            } else {
                this.currentMonth--;
            }
            this.loadRecords();
        },

        // 下一月
        nextMonth() {
            if (this.currentMonth === 12) {
                this.currentMonth = 1;
                this.currentYear++;
            } else {
                this.currentMonth++;
            }
            this.loadRecords();
        },

        // 加载打卡记录
        async loadRecords() {
            this.isLoading = true;

            try {
                // 并行请求统计数据、工时数据和记录列表
                const [statsRes, workHoursRes, recordsRes] = await Promise.all([
                    getStats(this.currentYear, this.currentMonth),
                    getWorkHours(this.currentYear, this.currentMonth),
                    getMonthRecords(this.currentYear, this.currentMonth)
                ]);

                // 更新统计数据（后端返回 snake_case，前端需要转换为 camelCase）
                this.stats = {
                    totalDays: statsRes.total_days || 0,
                    normalDays: statsRes.normal_days || 0,
                    lateDays: statsRes.late_days || 0,
                    earlyLeaveDays: statsRes.early_leave_days || 0
                };
                // 后端返回 snake_case，前端需要转换为 camelCase
                this.workHoursData = {
                    dailyHours: workHoursRes.daily_hours || [],
                    totalHours: workHoursRes.total_hours || 0
                };

                // 处理记录数据
                this.recordList = this.processRecords(recordsRes);

                // 初始化图表 - 仅H5环境，微信小程序使用CSS图表
                // #ifdef H5
                this.$nextTick(() => {
                    this.initWorkHoursChart();
                    this.initAttendanceChart();
                });
                // #endif

            } catch (error) {
                console.error('加载记录失败', error);
                uni.showToast({
                    title: error.message || '加载失败',
                    icon: 'none'
                });
            } finally {
                this.isLoading = false;
            }
        },

        // 初始化工时柱状图
        initWorkHoursChart() {
            // 检查 ECharts 是否加载
            if (typeof echarts === 'undefined') {
                console.error('ECharts 未加载');
                return;
            }

            const chartDom = document.getElementById('workHoursChart');
            if (!chartDom) return;

            // 如果图表已存在，销毁重建
            if (this.workHoursChart) {
                this.workHoursChart.dispose();
            }

            this.workHoursChart = echarts.init(chartDom);

            // 准备数据
            const days = this.workHoursData.dailyHours.map(item => item.day + '日');
            const hours = this.workHoursData.dailyHours.map(item => item.work_hours);

            const option = {
                tooltip: {
                    trigger: 'axis',
                    formatter: '{b}: {c} 小时'
                },
                grid: {
                    left: '3%',
                    right: '4%',
                    bottom: '3%',
                    top: '10%',
                    containLabel: true
                },
                xAxis: {
                    type: 'category',
                    data: days,
                    axisLabel: {
                        fontSize: 10,
                        color: '#999'
                    }
                },
                yAxis: {
                    type: 'value',
                    axisLabel: {
                        fontSize: 10,
                        color: '#999'
                    }
                },
                series: [{
                    data: hours,
                    type: 'bar',
                    barWidth: '50%',
                    itemStyle: {
                        color: {
                            type: 'linear',
                            x: 0, y: 0, x2: 0, y2: 1,
                            colorStops: [
                                { offset: 0, color: '#e98363' },
                                { offset: 1, color: '#D97757' }
                            ]
                        },
                        borderRadius: [4, 4, 0, 0]
                    }
                }]
            };

            this.workHoursChart.setOption(option);
        },

        // 初始化出勤饼图
        initAttendanceChart() {
            // 检查 ECharts 是否加载
            if (typeof echarts === 'undefined') {
                console.error('ECharts 未加载');
                return;
            }

            const chartDom = document.getElementById('attendanceChart');
            if (!chartDom) return;

            // 如果图表已存在，销毁重建
            if (this.attendanceChart) {
                this.attendanceChart.dispose();
            }

            this.attendanceChart = echarts.init(chartDom);

            const option = {
                tooltip: {
                    trigger: 'item',
                    formatter: '{b}: {c}天 ({d}%)'
                },
                legend: {
                    bottom: '0',
                    left: 'center',
                    itemWidth: 10,
                    itemHeight: 10,
                    textStyle: {
                        fontSize: 11,
                        color: '#666'
                    }
                },
                series: [{
                    type: 'pie',
                    radius: ['40%', '65%'],
                    center: ['50%', '45%'],
                    avoidLabelOverlap: false,
                    label: {
                        show: false
                    },
                    data: [
                        {
                            value: this.stats.normalDays,
                            name: '正常',
                            itemStyle: { color: '#52c41a' }
                        },
                        {
                            value: this.stats.lateDays,
                            name: '迟到',
                            itemStyle: { color: '#faad14' }
                        },
                        {
                            value: this.stats.earlyLeaveDays,
                            name: '早退',
                            itemStyle: { color: '#f5222d' }
                        }
                    ]
                }]
            };

            this.attendanceChart.setOption(option);
        },

        // 处理记录数据（将后端数据转换为前端需要的格式）
        processRecords(records) {
            // 按日期分组
            const dateMap = {};

            records.forEach(record => {
                const date = new Date(record.check_time);
                const dateKey = `${date.getFullYear()}-${date.getMonth() + 1}-${date.getDate()}`;

                if (!dateMap[dateKey]) {
                    dateMap[dateKey] = {
                        date: this.formatDate(date),
                        week: this.getWeekDay(date),
                        onTime: '',
                        offTime: '',
                        onTimeLate: false,
                        address: record.address || ''
                    };
                }

                const time = this.formatTime(date);
                if (record.check_type === 'in') {
                    dateMap[dateKey].onTime = time;
                    // 判断是否迟到（9点后算迟到）
                    if (date.getHours() >= 9) {
                        dateMap[dateKey].onTimeLate = true;
                    }
                } else if (record.check_type === 'out') {
                    dateMap[dateKey].offTime = time;
                }
            });

            // 转换为数组
            return Object.values(dateMap);
        },

        // 格式化日期
        formatDate(date) {
            const month = String(date.getMonth() + 1).padStart(2, '0');
            const day = String(date.getDate()).padStart(2, '0');
            return `${month}/${day}`;
        },

        // 格式化时间
        formatTime(date) {
            const hours = String(date.getHours()).padStart(2, '0');
            const minutes = String(date.getMinutes()).padStart(2, '0');
            return `${hours}:${minutes}`;
        },

        // 获取星期几
        getWeekDay(date) {
            const weekDays = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六'];
            return weekDays[date.getDay()];
        }
    }
}
</script>

<style>
/* ============================================
   AI 工地打卡系统 - 温暖工业风
   Warm Industrial Theme - 与打卡页保持一致
   ============================================ */

/* ========== CSS 变量 ========== */
page {
    --bg-page: #F5F0EB;
    --bg-card: #FFFFFF;
    --accent-orange: #D97757;
    --accent-orange-light: #e98363;
    --accent-orange-dark: #c96b4b;
    --accent-blue: #5B8FF9;
    --accent-blue-light: #6ca1f9;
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
    background-color: var(--bg-page);
    min-height: 100vh;
    padding: 20px;
    padding-bottom: 80px;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)' opacity='0.03'/%3E%3C/svg%3E");
}

/* ========== 月份选择器 ========== */
.month-selector {
    display: flex;
    justify-content: center;
    align-items: center;
    background-color: var(--bg-card);
    border-radius: 16px;
    padding: 18px 24px;
    margin-bottom: 16px;
    box-shadow: var(--shadow-card);
    position: relative;
    overflow: hidden;
}

/* 顶部装饰线 */
.month-selector::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: linear-gradient(90deg, transparent, var(--accent-orange) 20%, var(--accent-orange) 80%, transparent);
    opacity: 0.6;
}

.month-btn {
    font-size: 24px;
    font-weight: bold;
    color: var(--accent-orange);
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.2s ease;
    cursor: pointer;
    opacity: 0.8;
    line-height: 1;
    padding: 8px 16px;
}

.month-btn:active {
    opacity: 1;
    transform: scale(0.9);
}

.month-btn.prev {
    margin-right: 12px;
}

.month-btn.next {
    margin-left: 12px;
}

.month-text {
    font-size: 17px;
    font-weight: 600;
    color: var(--text-primary);
    min-width: 140px;
    text-align: center;
    line-height: 1.4;
    letter-spacing: 1px;
}

/* ========== 统计信息 ========== */
.stats-bar {
    display: flex;
    justify-content: space-around;
    background-color: var(--bg-card);
    border-radius: 16px;
    padding: 20px 16px;
    margin-bottom: 16px;
    box-shadow: var(--shadow-card);
}

.stats-bar .stats-item {
    text-align: center;
    flex: 1;
    position: relative;
}

.stats-bar .stats-item:not(:last-child)::after {
    content: '';
    position: absolute;
    right: 0;
    top: 50%;
    transform: translateY(-50%);
    height: 40px;
    width: 1px;
    background: var(--border-light);
}

.stats-num {
    display: block;
    font-size: 26px;
    font-weight: 700;
    color: var(--accent-orange);
    margin-bottom: 6px;
    font-variant-numeric: tabular-nums;
    letter-spacing: 1px;
}

.stats-bar .stats-label {
    display: block;
    font-size: 11px;
    color: var(--text-muted);
    letter-spacing: 1px;
    text-transform: uppercase;
}

/* ========== 图表区域 ========== */
.chart-section {
    background-color: var(--bg-card);
    border-radius: 16px;
    padding: 20px;
    margin-bottom: 16px;
    box-shadow: var(--shadow-card);
}

.chart-title {
    font-size: 12px;
    font-weight: 500;
    color: var(--text-muted);
    margin-bottom: 16px;
    display: block;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.chart-container {
    width: 100%;
}

.chart {
    width: 100%;
    height: 200px;
}

/* ========== 小程序简单柱状图 ========== */
.simple-bar-chart {
    display: flex;
    flex-direction: column;
    gap: 10px;
}

.bar-item {
    display: flex;
    align-items: center;
    gap: 10px;
}

.bar-label {
    width: 35px;
    font-size: 12px;
    color: var(--text-muted);
    text-align: right;
}

.bar-track {
    flex: 1;
    height: 16px;
    background: #f0f0f0;
    border-radius: 8px;
    overflow: hidden;
}

.bar-fill {
    height: 100%;
    background: linear-gradient(90deg, var(--accent-orange), var(--accent-orange-light));
    border-radius: 8px;
    transition: width 0.3s ease;
    min-width: 4px;
}

.bar-value {
    width: 35px;
    font-size: 12px;
    color: var(--text-secondary);
}

/* ========== 小程序统计卡片 ========== */
.stats-cards {
    display: flex;
    justify-content: space-around;
    gap: 12px;
}

.stats-card {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 16px 8px;
    border-radius: 12px;
    background: rgba(0, 0, 0, 0.02);
}

.stats-card-num {
    font-size: 28px;
    font-weight: 700;
    color: var(--text-primary);
    margin-bottom: 6px;
}

.stats-card-label {
    font-size: 12px;
    color: var(--text-muted);
    letter-spacing: 1px;
}

.stats-card.normal .stats-card-num {
    color: #52c41a;
}

.stats-card.late .stats-card-num {
    color: #faad14;
}

.stats-card.early .stats-card-num {
    color: #f5222d;
}

/* ========== 加载提示 ========== */
.loading-tip,
.empty-tip {
    text-align: center;
    padding: 50px 0;
    color: var(--text-muted);
    font-size: 14px;
    letter-spacing: 1px;
}

/* ========== 图表空数据提示 ========== */
.chart-empty {
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 30px 0;
}

.chart-empty-text {
    color: var(--text-muted);
    font-size: 13px;
    letter-spacing: 1px;
}

/* ========== 记录列表 ========== */
.record-card {
    background-color: var(--bg-card);
    border-radius: 16px;
    padding: 18px;
    margin-bottom: 12px;
    box-shadow: var(--shadow-card);
    position: relative;
    overflow: hidden;
}

/* 左侧色条装饰 */
.record-card::before {
    content: '';
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 4px;
    background: linear-gradient(180deg, var(--accent-orange), var(--accent-orange-light));
    border-radius: 4px 0 0 4px;
}

.record-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 14px;
    border-bottom: 1px solid var(--border-light);
    margin-bottom: 14px;
}

.record-date {
    font-size: 16px;
    font-weight: 600;
    color: var(--text-primary);
    letter-spacing: 1px;
}

.record-week {
    font-size: 12px;
    color: var(--text-muted);
    letter-spacing: 1px;
}

.record-body {
    display: flex;
    flex-direction: column;
    gap: 10px;
}

.record-row {
    display: flex;
    align-items: center;
    padding: 8px 0;
    background: rgba(0, 0, 0, 0.02);
    border-radius: 10px;
    padding: 10px 14px;
}

.record-label {
    width: 56px;
    font-size: 12px;
    color: var(--text-muted);
    letter-spacing: 1px;
    text-transform: uppercase;
    font-weight: 500;
}

.record-time {
    flex: 1;
    font-size: 18px;
    font-weight: 600;
    color: var(--text-primary);
    font-variant-numeric: tabular-nums;
    letter-spacing: 2px;
}

.record-time.late {
    color: var(--danger);
}

.record-status {
    width: 24px;
    height: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.record-location {
    flex: 1;
    font-size: 13px;
    color: var(--text-secondary);
    display: flex;
    align-items: center;
    gap: 4px;
}

.location-icon {
    flex-shrink: 0;
}
</style>