<template>
    <view class="container">
        <!-- 页面标题 -->
        <view class="header">
            <view class="header-icon">
                <Icon name="message-circle" :size="24" color="#D97757" />
            </view>
            <text class="header-title">AI安全助手</text>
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
            <view class="chat-messages" id="chatMessages">
                <!-- 欢迎消息 -->
                <view class="message bot-message" v-if="messages.length === 0">
                    <view class="message-avatar bot-avatar">
                        <Icon name="bot" :size="20" color="#D97757" />
                    </view>
                    <view class="message-content">
                        <text class="message-text" v-if="userName">{{ userName }}，您好！我是AI安全助手。</text>
                        <text class="message-text" v-else>您好！我是AI安全助手。</text>
                        <text class="message-text">我可以帮您解答：</text>
                        <text class="message-text">• 工地安全知识</text>
                        <text class="message-text">• 小程序使用问题</text>
                        <text class="message-text">• 考勤打卡相关问题</text>
                        <text class="message-text">请选择上方常见问题或直接输入您的问题～</text>
                    </view>
                </view>

                <!-- 对话消息 -->
                <view
                    class="message"
                    :class="msg.role === 'user' ? 'user-message' : 'bot-message'"
                    v-for="(msg, index) in messages"
                    :key="index"
                >
                    <view class="message-avatar" :class="msg.role === 'user' ? 'user-avatar' : 'bot-avatar'" v-if="msg.role === 'bot'">
                        <Icon name="bot" :size="20" color="#D97757" />
                    </view>
                    <view class="message-content">
                        <!-- 加载中显示省略号 -->
                        <view class="typing-dots" v-if="msg.role === 'bot' && !msg.content">
                            <text class="typing-dot">.</text>
                            <text class="typing-dot">.</text>
                            <text class="typing-dot">.</text>
                        </view>
                        <text class="message-text" v-else>{{ msg.content }}</text>
                    </view>
                </view>

            </view>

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
                        <Icon name="send" :size="20" color="#fff" />
                    </button>
                </view>
            </view>
        </view>
    </view>
</template>

<script>
import { aiChat, getStats } from '@/api/request.js'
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
            userName: '',
            typingTimer: null,  // 打字机效果定时器
            safetyStats: {
                safeCheckins: 0,
                violations: 0,
                complianceRate: 100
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
    },
    onUnload() {
        if (this.typingTimer) {
            clearTimeout(this.typingTimer)
        }
    },
    methods: {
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

        // 发送消息
        sendMessage() {
            const message = this.inputMessage.trim()
            if (!message || this.isLoading) return

            // 添加用户消息
            this.messages.push({
                role: 'user',
                content: message
            })

            this.inputMessage = ''

            // 滚动到底部
            this.$nextTick(() => {
                this.scrollToBottom()
            })

            // 调用AI
            this.isLoading = true

            // 添加一个临时消息泡用于打字机效果
            const botMessageIndex = this.messages.length
            this.messages.push({
                role: 'bot',
                content: ''
            })

            aiChat(message).then(res => {
                const fullReply = res.success ? res.reply : '抱歉，AI服务暂时不可用，请稍后再试。'
                this.startTypewriter(botMessageIndex, fullReply)
            }).catch(e => {
                this.messages[botMessageIndex].content = '网络错误，请检查网络连接后重试。'
                this.isLoading = false
                this.$nextTick(() => {
                    this.scrollToBottom()
                })
            })
        },

        // 打字机效果
        startTypewriter(botMessageIndex, fullText) {
            let index = 0
            const type = () => {
                if (index < fullText.length) {
                    index++
                    // 使用索引直接修改数组元素，确保Vue响应式更新
                    this.messages[botMessageIndex].content = fullText.substring(0, index)
                    this.$nextTick(() => {
                        this.scrollToBottom()
                    })
                    this.typingTimer = setTimeout(type, 30) // 每30ms显示一个字符
                } else {
                    // 打字完成
                    this.isLoading = false
                    this.$nextTick(() => {
                        this.scrollToBottom()
                    })
                }
            }

            type()
        },

        // 点击问题标签
        askQuestion(question) {
            this.inputMessage = question
            this.sendMessage()
        },

        // 滚动到底部 - 针对聊天容器内部滚动
        scrollToBottom() {
            this.$nextTick(() => {
                const chatContainer = document.getElementById('chatMessages')
                if (chatContainer) {
                    chatContainer.scrollTop = chatContainer.scrollHeight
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
    padding-bottom: 100px;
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

/* ========== 安全数据卡片 ========== */
.safety-card {
    background: linear-gradient(135deg, #e98363 0%, #D97757 50%, #c96b4b 100%);
    border-radius: 16px;
    padding: 20px;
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
    font-size: 28px;
    font-weight: 700;
    color: #fff;
    margin-bottom: 4px;
    font-variant-numeric: tabular-nums;
}

.safety-stat-value.warning {
    color: #faad14;
}

.safety-stat-label {
    font-size: 11px;
    color: rgba(255, 255, 255, 0.7);
    letter-spacing: 1px;
}

.safety-stat-divider {
    width: 1px;
    height: 40px;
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
    border-radius: 20px;
    overflow: hidden;
    box-shadow: var(--shadow-card);
    display: flex;
    flex-direction: column;
    height: 380px;
}

.chat-messages {
    flex: 1;
    padding: 20px;
    overflow-y: auto;
    padding-bottom: 10px;
    min-height: 0;
}

.message {
    display: flex;
    margin-bottom: 16px;
}

.message.user-message {
    flex-direction: row-reverse;
}

.message-avatar {
    width: 36px;
    height: 36px;
    border-radius: 18px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.bot-avatar {
    background: rgba(217, 119, 87, 0.1);
}

.user-avatar {
    background: rgba(91, 143, 249, 0.1);
}

.message-content {
    max-width: 75%;
    padding: 12px 16px;
    border-radius: 16px;
    display: flex;
    flex-direction: column;
}

.bot-message .message-content {
    background: rgba(245, 240, 235, 0.8);
    margin-left: 12px;
    border-bottom-left-radius: 4px;
}

.user-message .message-content {
    background: linear-gradient(135deg, var(--accent-orange) 0%, var(--accent-orange-dark) 100%);
    margin-right: 12px;
    border-bottom-right-radius: 4px;
}

.message-text {
    font-size: 14px;
    color: var(--text-primary);
    line-height: 1.6;
    letter-spacing: 0.5px;
}

.user-message .message-text {
    color: #fff;
}

/* 加载动画 */
.message-content.loading {
    flex-direction: row;
    align-items: center;
    gap: 6px;
    padding: 14px 18px;
}

.loading-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--accent-orange);
    animation: loadingPulse 1.4s ease-in-out infinite;
}

.loading-dot:nth-child(2) {
    animation-delay: 0.2s;
}

.loading-dot:nth-child(3) {
    animation-delay: 0.4s;
}

@keyframes loadingPulse {
    0%, 80%, 100% {
        opacity: 0.3;
        transform: scale(0.8);
    }
    40% {
        opacity: 1;
        transform: scale(1);
    }
}

/* 省略号加载动画 */
.typing-dots {
    display: flex;
    align-items: center;
    gap: 2px;
    padding: 4px 0;
}

.typing-dot {
    font-size: 18px;
    font-weight: bold;
    color: var(--accent-orange);
    animation: typingBounce 1.4s ease-in-out infinite;
}

.typing-dot:nth-child(2) {
    animation-delay: 0.2s;
}

.typing-dot:nth-child(3) {
    animation-delay: 0.4s;
}

@keyframes typingBounce {
    0%, 60%, 100% {
        opacity: 0.3;
        transform: translateY(0);
    }
    30% {
        opacity: 1;
        transform: translateY(-4px);
    }
}

/* ========== 输入区域 ========== */
.input-section {
    padding: 12px 16px;
    background: #fff;
    border-top: 1px solid var(--border-light);
}

.input-wrapper {
    display: flex;
    align-items: center;
    gap: 12px;
}

.chat-input {
    flex: 1;
    height: 44px;
    background: var(--bg-page);
    border-radius: 22px;
    padding: 0 20px;
    font-size: 14px;
    color: var(--text-primary);
    letter-spacing: 0.5px;
}

.chat-input::placeholder {
    color: var(--text-muted);
}

/* 清空按钮 */
.clear-btn {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    background: rgba(0, 0, 0, 0.08);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    transition: all 0.2s ease;
}

.clear-btn:active {
    background: rgba(0, 0, 0, 0.15);
    transform: scale(0.9);
}

.send-btn {
    width: 44px;
    height: 44px;
    border-radius: 22px;
    background: linear-gradient(135deg, var(--accent-orange) 0%, var(--accent-orange-dark) 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    border: none;
    box-shadow: 0 4px 12px rgba(217, 119, 87, 0.3);
    transition: all 0.2s ease;
}

.send-btn:disabled {
    opacity: 0.5;
    transform: scale(0.95);
}

.send-btn:not(:disabled):active {
    transform: scale(0.9);
}
</style>