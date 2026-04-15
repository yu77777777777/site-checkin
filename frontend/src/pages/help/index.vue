<template>
    <view class="container">
        <!-- 常见问题列表 -->
        <view class="faq-list">
            <view
                v-for="(item, index) in faqList"
                :key="index"
                class="faq-item"
                :class="{ expanded: item.expanded }"
                @click="toggleFaq(index)"
            >
                <view class="faq-question">
                    <Icon :name="item.icon" :size="18" :color="item.iconColor" class="faq-icon" />
                    <text class="faq-question-text">{{ item.question }}</text>
                    <Icon
                        :name="item.expanded ? 'chevron-down' : 'chevron-right'"
                        :size="18"
                        class="faq-arrow"
                    />
                </view>
                <view class="faq-answer" v-if="item.expanded">
                    <text class="faq-answer-text">{{ item.answer }}</text>
                </view>
            </view>
        </view>

        <!-- 联系客服 -->
        <view class="contact-section">
            <view class="contact-card">
                <view class="contact-header">
                    <Icon name="headphones" :size="20" color="#D97757" />
                    <text class="contact-title">联系客服</text>
                </view>
                <text class="contact-desc">如有其他问题，请联系管理员获取帮助</text>
                <button class="contact-btn" @click="callService">拨打电话</button>
            </view>
        </view>

        <!-- 底部版权 -->
        <view class="footer">
            <text class="footer-text">AI 工地打卡系统 v1.0.0</text>
            <text class="footer-text">© 2024 版权所有</text>
        </view>
    </view>
</template>

<script>
import Icon from '@/components/Icon.vue'

export default {
    components: {
        Icon
    },
    data() {
        return {
            faqList: [
                {
                    icon: 'user',
                    iconColor: '#D97757',
                    question: '如何录入人脸？',
                    answer: '点击底部导航"我的"，进入"人脸录入"功能，按照提示将面部对准摄像头完成录入。录入后即可使用人脸打卡。',
                    expanded: false
                },
                {
                    icon: 'clock',
                    iconColor: '#5B8FF9',
                    question: '打卡时间有什么要求？',
                    answer: '上班打卡建议在 9:00 前完成，下班打卡建议在 18:00 后完成。系统会自动统计出勤情况，迟到或早退会被记录。',
                    expanded: false
                },
                {
                    icon: 'map-pin',
                    iconColor: '#667EEA',
                    question: '打卡时需要定位吗？',
                    answer: '是的，系统会在打卡时自动获取您的位置信息，确保您在工地范围内打卡。GPS 信号弱时请到空旷处重试。',
                    expanded: false
                },
                {
                    icon: 'alert-triangle',
                    iconColor: '#FAAD14',
                    question: '未佩戴安全帽会怎样？',
                    answer: '根据安全规定，进入工地必须佩戴安全帽。系统检测到未佩戴安全帽时会拒绝打卡，并记录违规一次。请您配合安全施工。',
                    expanded: false
                },
                {
                    icon: 'check-circle',
                    iconColor: '#52c41a',
                    question: '如何查看打卡记录？',
                    answer: '点击底部导航"记录"，可以查看每日的打卡详情，包括上班时间、下班时间、工作时长等信息。',
                    expanded: false
                },
                {
                    icon: 'unlock',
                    iconColor: '#D97757',
                    question: '忘记密码怎么办？',
                    answer: '请联系管理员重置密码。管理员可在后台管理系统中为用户设置新密码。',
                    expanded: false
                }
            ]
        }
    },
    methods: {
        toggleFaq(index) {
            this.faqList[index].expanded = !this.faqList[index].expanded
        },
        callService() {
            uni.makePhoneCall({
                phoneNumber: '400-800-8888',
                fail: () => {
                    uni.showToast({
                        title: '客服电话：400-800-8888',
                        icon: 'none',
                        duration: 3000
                    })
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
    --accent-blue: #5B8FF9;
    --text-primary: #1a1a1a;
    --text-secondary: #666666;
    --text-muted: #999999;
    --border-light: #f0f0f0;
    --shadow-card: 0 2px 8px rgba(0, 0, 0, 0.04), 0 8px 24px rgba(0, 0, 0, 0.06);
    --accent-shadow: rgba(217, 119, 87, 0.3);
    --accent-text: #ffffff;
}

/* 暗黑模式 */
html.dark-mode page {
    --bg-page: #1a1a1a;
    --bg-card: #2a2a2a;
    --accent-orange: #ffffff;
    --accent-orange-dark: #e0e0e0;
    --accent-blue: #e0e0e0;
    --text-primary: #f0f0f0;
    --text-secondary: #b0b0b0;
    --text-muted: #707070;
    --border-light: #3a3a3a;
    --shadow-card: 0 2px 8px rgba(0, 0, 0, 0.3), 0 8px 24px rgba(0, 0, 0, 0.4);
    --accent-shadow: rgba(0, 0, 0, 0.3);
    --accent-text: #1a1a1a;
}

.container {
    background-color: var(--bg-page);
    min-height: 100vh;
    padding: 20px;
    padding-bottom: 40px;
}

/* FAQ 列表 */
.faq-list {
    background-color: var(--bg-card);
    border-radius: 20px;
    overflow: hidden;
    box-shadow: var(--shadow-card);
    margin-bottom: 20px;
}

.faq-item {
    border-bottom: 1px solid var(--border-light);
}

.faq-item:last-child {
    border-bottom: none;
}

.faq-question {
    display: flex;
    align-items: center;
    padding: 18px 20px;
}

.faq-icon {
    margin-right: 12px;
    width: 32px;
    height: 32px;
    background: rgba(0, 0, 0, 0.03);
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.faq-question-text {
    flex: 1;
    font-size: 15px;
    color: var(--text-primary);
    font-weight: 500;
    letter-spacing: 1px;
}

.faq-arrow {
    flex-shrink: 0;
    transition: transform 0.2s ease;
}

.faq-item.expanded .faq-arrow {
    transform: rotate(90deg);
}

.faq-answer {
    padding: 0 20px 18px 64px;
    animation: slideDown 0.2s ease;
}

@keyframes slideDown {
    from {
        opacity: 0;
        transform: translateY(-10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.faq-answer-text {
    font-size: 14px;
    color: var(--text-secondary);
    line-height: 1.7;
    letter-spacing: 0.5px;
}

/* 联系客服 */
.contact-section {
    margin-bottom: 30px;
}

.contact-card {
    background-color: var(--bg-card);
    border-radius: 20px;
    padding: 24px;
    box-shadow: var(--shadow-card);
    display: flex;
    flex-direction: column;
    align-items: center;
}

.contact-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 12px;
}

.contact-title {
    font-size: 16px;
    font-weight: 600;
    color: var(--text-primary);
    letter-spacing: 1px;
}

.contact-desc {
    font-size: 13px;
    color: var(--text-muted);
    margin-bottom: 20px;
    text-align: center;
}

.contact-btn {
    background: linear-gradient(180deg, #e98363 0%, #D97757 50%, #c96b4b 100%);
    color: #ffffff;
    width: 100%;
    height: 46px;
    border-radius: 23px;
    font-size: 15px;
    font-weight: 600;
    letter-spacing: 2px;
    border: 2px solid #a85638;
    box-shadow:
        inset 0 2px 6px rgba(255, 255, 255, 0.35),
        inset 0 -2px 6px rgba(0, 0, 0, 0.2),
        4px 4px 12px rgba(217, 119, 87, 0.3);
    display: flex;
    align-items: center;
    justify-content: center;
}

.contact-btn:active {
    transform: scale(0.98);
}

/* 底部版权 */
.footer {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
}

.footer-text {
    font-size: 11px;
    color: var(--text-muted);
    letter-spacing: 1px;
}
</style>
