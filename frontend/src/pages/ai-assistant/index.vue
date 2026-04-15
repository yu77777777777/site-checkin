<template>
    <view class="container">
        <!-- 页面标题 -->
        <view class="header">
            <view class="header-icon">
                <Icon name="message-circle" :size="24" color="#D97757" />
            </view>
            <text class="header-title">AI安全助手</text>
            <!-- AI服务状态指示 -->
            <view class="ai-status" :class="{ online: aiStatus.llmAvailable === true, offline: aiStatus.llmAvailable === false }">
                <text class="ai-status-dot"></text>
                <text class="ai-status-text">{{ aiStatus.llmAvailable === null ? '检测中' : (aiStatus.llmAvailable ? '在线' : '离线') }}</text>
            </view>
        </view>

        <!-- 安全数据卡片 -->
        <view class="safety-card">
            <view class="safety-header">
                <Icon name="shield-check" :size="18" color="#fff" />
                <text class="safety-title">您的安全档案</text>
            </view>
            <view class="safety-stats">
                <view class="safety-stat-item">
                    <text class="safety-stat-value">{{ safetyStats.safeCheckins }}</text>
                    <text class="safety-stat-label">安全打卡</text>
                </view>
                <view class="safety-stat-divider"></view>
                <view class="safety-stat-item">
                    <text class="safety-stat-value" :class="{ warning: safetyStats.violations > 0 }">{{ safetyStats.violations }}</text>
                    <text class="safety-stat-label">违规记录</text>
                </view>
                <view class="safety-stat-divider"></view>
                <view class="safety-stat-item">
                    <text class="safety-stat-value">{{ safetyStats.complianceRate }}%</text>
                    <text class="safety-stat-label">合规率</text>
                </view>
            </view>
        </view>

        <!-- 安全知识快捷入口 -->
        <view class="knowledge-section">
            <text class="section-label">常见安全问题</text>
            <view class="knowledge-tags">
                <view
                    class="knowledge-tag"
                    v-for="(item, index) in knowledgeTopics"
                    :key="index"
                    @click="askQuestion(item.question)"
                >
                    <Icon :name="item.icon" :size="14" color="#D97757" class="tag-icon" />
                    <text class="knowledge-tag-text">{{ item.title }}</text>
                </view>
            </view>
        </view>

        <!-- AI对话区域 -->
        <view class="chat-section">
            <!-- 欢迎提示（首次无消息时显示） -->
            <view class="welcome-hint" v-if="messages.length === 0">
                <view class="welcome-icon">
                    <Icon name="bot" :size="28" color="#D97757" />
                </view>
                <text class="welcome-text">{{ userName ? userName + '，您好！' : '您好！' }}我是AI安全助手</text>
                <text class="welcome-sub">我可以帮您解答工地安全知识、小程序使用问题、考勤打卡相关问题</text>
            </view>

            <!-- 消息列表 -->
            <scroll-view
                class="chat-messages"
                scroll-y
                :scroll-top="scrollTop"
                :show-scrollbar="false"
            >
                <view
                    class="message"
                    :class="msg.role === 'user' ? 'user-message' : 'bot-message'"
                    v-for="(msg, index) in messages"
                    :key="index"
                    :id="'msg-' + index"
                >
                    <view class="message-content">
                        <!-- 消息文本 -->
                        <text class="message-text">{{ msg.content }}</text>
                        <!-- 时间戳 -->
                        <text class="message-time" v-if="msg.time">{{ msg.time }}</text>
                    </view>
                </view>

            </scroll-view>

            <!-- 输入区域 -->
            <view class="input-section">
                <view class="input-wrapper">
                    <input
                        class="chat-input"
                        v-model="inputMessage"
                        placeholder="输入您的问题..."
                        :disabled="isLoading"
                        @confirm="sendMessage"
                    />
                    <!-- 清空按钮 -->
                    <view class="clear-btn" v-if="inputMessage" @click="clearInput">
                        <Icon name="x" :size="16" color="#999" />
                    </view>
                    <button class="send-btn" :disabled="!inputMessage.trim() || isLoading" @click="sendMessage">
                        <Icon name="send" :size="18" color="#fff" />
                    </button>
                </view>
            </view>
        </view>
    </view>
</template>

<script>
import { aiChat, getStats, getAiStatus } from '@/api/request.js'
import Icon from '@/components/Icon.vue'

export default {
    components: {
        Icon
    },
    data() {
        return {
            inputMessage: '',
            messages: [],
            isLoading: false,
            scrollTop: 0,
            scrollTrigger: 0, // 滚动触发器
            userName: '',
            typingTimer: null,
            safetyStats: {
                safeCheckins: 0,
                violations: 0,
                complianceRate: 100
            },
            aiStatus: {
                llmAvailable: null,
                helmetAvailable: false
            },
            knowledgeTopics: [
                { icon: 'hard-hat', title: '安全帽佩戴', question: '进入工地必须佩戴安全帽吗？' },
                { icon: 'clock', title: '打卡时间', question: '上班打卡最晚几点？' },
                { icon: 'alert-circle', title: '打卡异常', question: '打卡失败了怎么办？' },
                { icon: 'camera', title: '人脸录入', question: '如何录入人脸？' },
                { icon: 'alert-triangle', title: '违规后果', question: '未佩戴安全帽会有什么后果？' },
                { icon: 'timer', title: '工时计算', question: '如何计算工作时长？' }
            ]
        }
    },
    onLoad() {
        this.loadUserInfo()
        this.loadSafetyStats()
        this.loadAiStatus()
    },
    onUnload() {
        if (this.typingTimer) {
            clearTimeout(this.typingTimer)
            this.typingTimer = null
        }
    },
    methods: {
        // 格式化时间
        formatTime() {
            const now = new Date()
            const hours = now.getHours().toString().padStart(2, '0')
            const minutes = now.getMinutes().toString().padStart(2, '0')
            return `${hours}:${minutes}`
        },

        // 加载用户信息
        loadUserInfo() {
            const userInfo = uni.getStorageSync('userInfo')
            if (userInfo && userInfo.name) {
                this.userName = userInfo.name
            }
        },

        // 清空输入框
        clearInput() {
            this.inputMessage = ''
        },

        // 加载安全统计数据
        async loadSafetyStats() {
            try {
                const now = new Date()
                const year = now.getFullYear()
                const month = now.getMonth() + 1

                const res = await getStats(year, month)

                const totalDays = res.total_days || 0
                const lateDays = res.late_days || 0
                const earlyLeaveDays = res.early_leave_days || 0

                this.safetyStats.safeCheckins = totalDays
                this.safetyStats.violations = lateDays + earlyLeaveDays > 0 ? Math.floor((lateDays + earlyLeaveDays) / 2) : 0

                if (totalDays > 0) {
                    this.safetyStats.complianceRate = Math.round((totalDays - this.safetyStats.violations) / totalDays * 100)
                }
            } catch (e) {
                console.error('加载安全统计失败', e)
            }
        },

        // 加载AI服务状态
        async loadAiStatus() {
            try {
                const res = await getAiStatus()
                this.aiStatus = {
                    llmAvailable: res.llm_available,
                    helmetAvailable: res.helmet_detection_available
                }
            } catch (e) {
                this.aiStatus = {
                    llmAvailable: false,
                    helmetAvailable: false
                }
            }
        },

        // 发送消息
        sendMessage() {
            const message = this.inputMessage.trim()
            if (!message || this.isLoading) return

            // 添加用户消息
            this.messages.push({
                role: 'user',
                content: message,
                time: this.formatTime()
            })

            this.inputMessage = ''

            // 滚动到底部
            this.$nextTick(() => {
                this.scrollToBottom()
            })

            // 调用AI
            this.isLoading = true

            // 添加AI消息占位
            const botMessageIndex = this.messages.length
            this.messages.push({
                role: 'bot',
                content: '',
                time: ''
            })

            // 滚动显示加载状态
            this.$nextTick(() => {
                this.scrollToBottom()
            })

            aiChat(message).then(res => {
                const fullReply = res.success ? res.reply : '抱歉，AI服务暂时不可用，请稍后再试。'
                this.startTypewriter(botMessageIndex, fullReply)
            }).catch(() => {
                this.messages[botMessageIndex].content = '网络错误，请检查网络连接后重试。'
                this.messages[botMessageIndex].time = this.formatTime()
                this.isLoading = false
                this.$nextTick(() => {
                    this.scrollToBottom()
                })
            })
        },

        // 打字机效果（先慢后快）
        startTypewriter(botMessageIndex, fullText) {
            let charIndex = 0
            const textLength = fullText.length

            const type = () => {
                if (charIndex < textLength) {
                    charIndex++
                    // 更新消息内容
                    this.messages[botMessageIndex].content = fullText.slice(0, charIndex)
                    // 触发滚动
                    this.scrollToBottom()

                    // 动态调整速度：前50字符25ms，之后12ms
                    const delay = charIndex <= 50 ? 25 : 12
                    this.typingTimer = setTimeout(type, delay)
                } else {
                    // 打字完成 - 设置时间戳并标记加载完成
                    this.messages[botMessageIndex].time = this.formatTime()
                    this.isLoading = false
                    // 等待 DOM 更新后再滚动，确保时间戳已渲染
                    this.$nextTick(() => {
                        this.scrollToBottom()
                    })
                }
            }

            // 开始打字
            setTimeout(type, 30)
        },

        // 点击问题标签
        askQuestion(question) {
            this.inputMessage = question
            this.sendMessage()
        },

        // 滚动到底部
        scrollToBottom() {
            // 使用递增计数器确保每次都触发滚动
            this.scrollTrigger++
            this.scrollTop = this.scrollTrigger * 99999
        },
    }
}
</script>

<style>
page {
    --bg-page: #F5F0EB;
    --bg-card: #FFFFFF;
    --accent-orange: #D97757;
    --accent-orange-light: #e98363;
    --accent-blue: #5B8FF9;
    --text-primary: #1a1a1a;
    --text-secondary: #666666;
    --text-muted: #999999;
    --success: #52c41a;
    --border-light: #f0f0f0;
    --shadow-card: 0 2px 8px rgba(0, 0, 0, 0.04), 0 8px 24px rgba(0, 0, 0, 0.06);
}

.container {
    min-height: 100vh;
    background-color: var(--bg-page);
    padding: 16px;
    padding-bottom: 20px;
    box-sizing: border-box;
}

/* ========== 页面标题 ========== */
.header {
    display: flex;
    align-items: center;
    padding: 12px 16px;
    background: var(--bg-card);
    border-radius: 16px;
    margin-bottom: 16px;
    box-shadow: var(--shadow-card);
}

.header-icon {
    width: 40px;
    height: 40px;
    background: rgba(217, 119, 87, 0.1);
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-right: 12px;
}

.header-title {
    font-size: 18px;
    font-weight: 600;
    color: var(--text-primary);
    letter-spacing: 1px;
}

/* AI服务状态指示器 */
.ai-status {
    display: flex;
    align-items: center;
    margin-left: auto;
    padding: 4px 10px;
    border-radius: 12px;
    background: rgba(0, 0, 0, 0.05);
}

.ai-status.online {
    background: rgba(82, 196, 26, 0.1);
}

.ai-status.offline {
    background: rgba(250, 173, 20, 0.1);
}

.ai-status-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--text-muted);
    margin-right: 6px;
}

.ai-status.online .ai-status-dot {
    background: var(--success);
}

.ai-status.offline .ai-status-dot {
    background: #faad14;
}

.ai-status-text {
    font-size: 11px;
    color: var(--text-muted);
    letter-spacing: 0.5px;
}

.ai-status.online .ai-status-text {
    color: var(--success);
}

.ai-status.offline .ai-status-text {
    color: #faad14;
}

/* ========== 安全数据卡片 ========== */
.safety-card {
    background: linear-gradient(135deg, #e98363 0%, #D97757 50%, #c96b4b 100%);
    border-radius: 16px;
    padding: 16px 20px;
    margin-bottom: 16px;
    box-shadow: 0 4px 16px rgba(217, 119, 87, 0.3);
}

.safety-header {
    display: flex;
    align-items: center;
    margin-bottom: 16px;
}

.safety-title {
    font-size: 14px;
    font-weight: 500;
    color: rgba(255, 255, 255, 0.9);
    margin-left: 8px;
    letter-spacing: 1px;
}

.safety-stats {
    display: flex;
    justify-content: space-around;
    align-items: center;
}

.safety-stat-item {
    text-align: center;
}

.safety-stat-value {
    display: block;
    font-size: 24px;
    font-weight: 700;
    color: #fff;
    margin-bottom: 2px;
    font-variant-numeric: tabular-nums;
}

.safety-stat-value.warning {
    color: #faad14;
}

.safety-stat-label {
    font-size: 10px;
    color: rgba(255, 255, 255, 0.7);
    letter-spacing: 0.5px;
}

.safety-stat-divider {
    width: 1px;
    height: 32px;
    background: rgba(255, 255, 255, 0.3);
}

/* ========== 安全知识快捷入口 ========== */
.knowledge-section {
    margin-bottom: 16px;
}

.section-label {
    display: block;
    font-size: 12px;
    color: var(--text-muted);
    letter-spacing: 1px;
    margin-bottom: 12px;
    text-transform: uppercase;
}

.knowledge-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
}

.knowledge-tag {
    background: var(--bg-card);
    border-radius: 20px;
    padding: 10px 16px;
    box-shadow: var(--shadow-card);
    border: 1px solid var(--border-light);
    transition: all 0.2s ease;
    display: flex;
    align-items: center;
}

.knowledge-tag:active {
    transform: scale(0.95);
    background: rgba(217, 119, 87, 0.05);
    border-color: var(--accent-orange);
}

.tag-icon {
    margin-right: 6px;
    flex-shrink: 0;
}

.knowledge-tag-text {
    font-size: 13px;
    color: var(--text-secondary);
    letter-spacing: 0.5px;
}

/* ========== 对话区域 ========== */
.chat-section {
    background: var(--bg-card);
    border-radius: 18px;
    overflow: hidden;
    box-shadow: var(--shadow-card);
    display: flex;
    flex-direction: column;
    height: calc(100vh - 440px);
    min-height: 400px;
}

/* 欢迎提示 */
.welcome-hint {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 24px 16px 16px;
    text-align: center;
}

.welcome-icon {
    width: 56px;
    height: 56px;
    background: rgba(217, 119, 87, 0.1);
    border-radius: 28px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 12px;
}

.welcome-text {
    font-size: 16px;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 6px;
}

.welcome-sub {
    font-size: 13px;
    color: var(--text-muted);
    line-height: 1.5;
    max-width: 280px;
}

/* 消息列表 */
.chat-messages {
    flex: 1;
    padding: 12px;
    box-sizing: border-box;
    overflow: hidden;
}

.message {
    display: flex;
    margin-bottom: 14px;
    align-items: flex-end;
}

/* AI消息 - 靠左 */
.bot-message {
    justify-content: flex-start;
}

/* 用户消息 - 靠右 */
.user-message {
    justify-content: flex-end;
}

.message-content {
    max-width: 78%;
    padding: 10px 16px;
    border-radius: 18px;
    display: flex;
    flex-direction: column;
}

.bot-message .message-content {
    background: rgba(245, 240, 235, 0.98);
}

.user-message .message-content {
    background: linear-gradient(135deg, var(--accent-orange) 0%, #c96b4b 100%);
    align-items: flex-end;
}

.message-text {
    font-size: 14px;
    color: var(--text-primary);
    line-height: 1.5;
    letter-spacing: 0.3px;
    white-space: pre-wrap;
    word-break: break-word;
}

.user-message .message-text {
    color: #fff;
}

/* 时间戳 */
.message-time {
    font-size: 10px;
    color: var(--text-muted);
    margin-top: 4px;
    opacity: 0.7;
}

.user-message .message-time {
    color: rgba(255, 255, 255, 0.7);
}

/* ========== 输入区域 ========== */
.input-section {
    padding: 10px 12px;
    background: #fff;
    border-top: 1px solid var(--border-light);
    flex-shrink: 0;
}

.input-wrapper {
    display: flex;
    align-items: center;
    gap: 8px;
}

.chat-input {
    flex: 1;
    height: 38px;
    background: var(--bg-page);
    border-radius: 19px;
    padding: 0 14px;
    font-size: 13px;
    color: var(--text-primary);
}

.chat-input::placeholder {
    color: var(--text-muted);
}

/* 清空按钮 */
.clear-btn {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: rgba(0, 0, 0, 0.06);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.clear-btn:active {
    background: rgba(0, 0, 0, 0.12);
    transform: scale(0.9);
}

.send-btn {
    width: 38px;
    height: 38px;
    border-radius: 19px;
    background: linear-gradient(135deg, var(--accent-orange) 0%, #c96b4b 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    border: none;
    box-shadow: 0 2px 6px rgba(217, 119, 87, 0.3);
    transition: all 0.2s ease;
    padding: 0;
}

.send-btn:disabled {
    opacity: 0.5;
    transform: scale(0.95);
}

.send-btn:not(:disabled):active {
    transform: scale(0.9);
}
</style>
