<template>
  <view class="container">
    <view class="content">
      <view class="logo-section">
        <image class="logo" src="/static/images/logo.png" mode="aspectFit"></image>
      </view>
      <view class="text-area">
        <text class="title">AI 工地打卡系统</text>
        <text class="subtitle">智慧工地 · 安全为先</text>
      </view>
      <view class="loading-dots">
        <view class="dot"></view>
        <view class="dot"></view>
        <view class="dot"></view>
      </view>
    </view>
  </view>
</template>

<script>
export default {
  data() {
    return {
      title: 'Hello',
    }
  },
  onLoad() {
    // 直接跳转到打卡页（不再检查登录状态）
    setTimeout(() => {
      uni.reLaunch({ url: '/pages/checkin/index' });
    }, 1500);
  },
  methods: {},
}
</script>

<style>
/* ============================================
   AI 工地打卡系统 - 温暖工业风
   ============================================ */

page {
  --bg-page: #F5F0EB;
  --accent-orange: #D97757;
  --text-primary: #1a1a1a;
  --text-muted: #999999;
}

.container {
  background-color: var(--bg-page);
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)' opacity='0.03'/%3E%3C/svg%3E");
}

.content {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  animation: fadeIn 0.8s ease-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.logo-section {
  margin-bottom: 30px;
  animation: bounce 2s ease-in-out infinite;
}

@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-10px);
  }
}

.logo {
  height: 120px;
  width: 120px;
  border-radius: 30px;
  box-shadow: 0 10px 30px rgba(217, 119, 87, 0.25);
}

.text-area {
  text-align: center;
  margin-bottom: 40px;
}

.title {
  display: block;
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: 4px;
  margin-bottom: 12px;
  font-family: 'Alibaba PuHuiTi', 'PingFang SC', -apple-system, BlinkMacSystemFont, sans-serif;
}

.subtitle {
  display: block;
  font-size: 14px;
  color: var(--text-muted);
  letter-spacing: 6px;
}

.loading-dots {
  display: flex;
  gap: 8px;
}

.dot {
  width: 10px;
  height: 10px;
  background: var(--accent-orange);
  border-radius: 50%;
  animation: pulse 1.4s ease-in-out infinite;
}

.dot:nth-child(2) {
  animation-delay: 0.2s;
}

.dot:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes pulse {
  0%, 80%, 100% {
    opacity: 0.3;
    transform: scale(0.8);
  }
  40% {
    opacity: 1;
    transform: scale(1);
  }
}
</style>