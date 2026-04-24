<template>
    <!-- 图片图标 -->
    <image
        v-if="isImageIcon"
        class="icon-img"
        :style="{ width: size + 'px', height: size + 'px' }"
        :src="getImageIcon()"
        mode="aspectFit"
    ></image>
    <!-- 文字/emoji图标 -->
    <text
        v-else
        class="icon"
        :style="{ fontSize: size + 'px', color: color }"
    >{{ getIcon() }}</text>
</template>

<script>
export default {
    name: 'Icon',
    props: {
        name: {
            type: String,
            required: true
        },
        size: {
            type: Number,
            default: 20
        },
        color: {
            type: String,
            default: 'currentColor'
        }
    },
    data() {
        return {
            // 图片图标列表（本地PNG文件）
            imageIcons: {
                'message-circle': '/static/images/icons/message-circle.png',
                'user': '/static/images/icons/user.png',
                'camera': '/static/images/icons/camera.png',
                'calendar': '/static/images/icons/calendar.png',
                'settings': '/static/images/icons/settings.png',
                'help-circle': '/static/images/icons/help-circle.png',
                'x': '/static/images/icons/x.png',
                'send': '/static/images/icons/send.png',
                'rotate-ccw': '/static/images/icons/rotate-ccw.png',
                'chevron-right': '/static/images/icons/chevron-right.png',
                'chevron-down': '/static/images/icons/chevron-down.png',
                'shield-check': '/static/images/icons/shield-check.png',
                'bot': '/static/images/icons/bot.png',
                'log-out': '/static/images/icons/log-out.png',
                'file-text': '/static/images/icons/file-text.png',
                'info': '/static/images/icons/info.png',
                'headphones': '/static/images/icons/headphones.png',
                'bell': '/static/images/icons/bell.png',
                'hard-hat': '/static/images/icons/安全帽.png',
                'clock': '/static/images/icons/clock.png',
                'alert-circle': '/static/images/icons/提示.png',
                'alert-triangle': '/static/images/icons/重点注意.png',
                'timer': '/static/images/icons/计时器.png',
                'map-pin': '/static/images/icons/定位.png',
                'users': '/static/images/icons/24gf-userGroup2.png',
                'unlock': '/static/images/icons/解锁.png',
                'shield': '/static/images/icons/盾牌保卫_o.png',
                'log-in': '/static/images/icons/登录,进入,进.png',
                'check-circle': '/static/images/icons/check-circle.png',
            },
            // 文字/emoji图标
            emojiIcons: {
                // 用户相关
                'users': '👥',

                // 相机相关
                'image': '🖼️',

                // 日历/时间相关
                'clock': '🕐',
                'timer': '⏱️',
                'alert-circle': 'ⓘ',

                // 设置/工具
                'tool': '🔧',

                // 文件相关
                'hard-hat': '⛑️',

                // 安全/盾牌
                'shield': '🛡️',

                // 登出/登录
                'log-in': '🚶',

                // 状态图标
                'check': '✓',
                'check-circle': '✅',
                'alert-triangle': '⚠️',

                // 定位
                'map-pin': '📍',

                // 通知
                'bell': '🔔',

                // 解锁
                'unlock': '🔓',

                // 默认
                'default': '○'
            }
        }
    },
    computed: {
        isImageIcon() {
            return this.name in this.imageIcons
        }
    },
    methods: {
        getIcon() {
            return this.emojiIcons[this.name] || this.emojiIcons['default']
        },
        getImageIcon() {
            return this.imageIcons[this.name] || ''
        }
    }
}
</script>

<style scoped>
.icon {
    display: inline-block;
    vertical-align: middle;
    flex-shrink: 0;
    line-height: 1;
}
.icon-img {
    display: inline-block;
    vertical-align: middle;
    flex-shrink: 0;
}
</style>
