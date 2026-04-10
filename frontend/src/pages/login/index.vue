<template>
    <view class="container">
        <!-- Logo 包装 -->
        <view class="logo-wrapper">
            <image class="logo" src="/static/images/logo.png" mode="aspectFit"></image>
        </view>

        <!--标题-->
        <text class="title">工地打卡系统</text>
        <text class="subtitle">CONSTRUCTION SITE CHECK-IN</text>

        <!-- 表单卡片 -->
        <view class="form-card">
            <!--切换登录/注册-->
            <view class="tab-box">
                <text
                    :class="['tab-item', isLogin ? 'active' : '']"
                    @click="isLogin = true"
                >登录</text>
                <text
                    :class="['tab-item', !isLogin ? 'active' : '']"
                    @click="isLogin = false"
                >注册</text>
            </view>

            <!--手机号输入框-->
            <view class="input-group">
                <text class="input-label">手机号</text>
                <input
                    class="input"
                    type="number"
                    placeholder="请输入手机号"
                    maxlength="11"
                    v-model="phone"
                    name="phone_{{timestamp}}"
                    autocomplete="one-time-code"
                />
            </view>

            <!--密码输入框-->
            <view class="input-group">
                <text class="input-label">密码</text>
                <view class="password-wrapper">
                    <input
                        class="input"
                        :type="showPassword ? 'text' : 'password'"
                        placeholder="请输入密码"
                        maxlength="20"
                        v-model="password"
                        name="pwd_{{timestamp}}"
                        autocomplete="one-time-code"
                    />
                    <text class="eye-btn" @click="showPassword = !showPassword">
                        {{ showPassword ? '👁' : '👁‍🗨' }}
                    </text>
                </view>
            </view>

            <!--注册时需要确认密码-->
            <view class="input-group" v-if="!isLogin">
                <text class="input-label">确认密码</text>
                <input
                    class="input"
                    :type="showPassword ? 'text' : 'password'"
                    placeholder="请再次输入密码"
                    maxlength="20"
                    v-model="confirmPassword"
                    name="cpwd_{{timestamp}}"
                    autocomplete="one-time-code"
                />
            </view>

            <!--登录/注册按钮-->
            <button class="login-btn" @click="handleSubmit" :disabled="isLoading">
                {{ isLoading ? '处理中...' : (isLogin ? '登 录' : '注 册') }}
            </button>
        </view>

        <!--提示文字-->
        <text class="hint" v-if="isLogin">
            还没有账号？<text class="link" @click="isLogin = false">立即注册</text>
        </text>
        <text class="hint" v-else>
            已有账号？<text class="link" @click="isLogin = true">立即登录</text>
        </text>

        <!-- 底部装饰 -->
        <view class="footer-decoration">
            <text class="footer-text">AI 工地安全管理系统</text>
        </view>
    </view>
</template>

<script>
    // 导入API方法
    import { login, register } from '@/api/request.js'

    export default {
        data() {
            return {
                phone: '',           // 手机号
                password: '',        // 密码
                confirmPassword: '', // 确认密码
                isLogin: true,       // true=登录模式，false=注册模式
                showPassword: false, // 是否显示密码
                isLoading: false,    // 是否正在加载
            };
        },
        methods: {
            // 验证手机号格式
            isValidPhone(phone) {
                const reg = /^1[3-9]\d{9}$/;
                return reg.test(phone);
            },

            // 表单验证
            validateForm() {
                // 验证手机号
                if (!this.phone) {
                    uni.showToast({ title: '请输入手机号', icon: 'none' });
                    return false;
                }
                if (!this.isValidPhone(this.phone)) {
                    uni.showToast({ title: '手机号格式不正确', icon: 'none' });
                    return false;
                }

                // 验证密码
                if (!this.password) {
                    uni.showToast({ title: '请输入密码', icon: 'none' });
                    return false;
                }
                if (this.password.length < 6) {
                    uni.showToast({ title: '密码至少6位', icon: 'none' });
                    return false;
                }

                // 注册时验证确认密码
                if (!this.isLogin) {
                    if (!this.confirmPassword) {
                        uni.showToast({ title: '请确认密码', icon: 'none' });
                        return false;
                    }
                    if (this.password !== this.confirmPassword) {
                        uni.showToast({ title: '两次密码不一致', icon: 'none' });
                        return false;
                    }
                }

                return true;
            },

            // 提交表单
            async handleSubmit() {
                // 验证表单
                if (!this.validateForm()) {
                    return;
                }

                // 设置加载状态
                this.isLoading = true;

                try {
                    if (this.isLogin) {
                        // 登录
                        await this.doLogin();
                    } else {
                        // 注册
                        await this.doRegister();
                    }
                } finally {
                    // 无论成功失败，都取消加载状态
                    this.isLoading = false;
                }
            },

            // 登录
            async doLogin() {
                try {
                    // 调用登录API
                    const res = await login(this.phone, this.password);

                    // 保存token到本地存储
                    uni.setStorageSync('token', res.token);

                    // 保存用户信息到本地存储
                    uni.setStorageSync('userInfo', res.user);

                    // 提示成功
                    uni.showToast({ title: '登录成功', icon: 'success' });

                    // 通过事件总线通知打卡页刷新（登录成功）
                    uni.$emit('login-success');

                    // 返回打卡页（使用 reLaunch 确保页面状态刷新）
                    setTimeout(() => {
                        uni.reLaunch({ url: '/pages/checkin/index' });
                    }, 1000);

                } catch (error) {
                    // 显示错误信息
                    uni.showToast({
                        title: error.message || '登录失败',
                        icon: 'none'
                    });
                }
            },

            // 注册
            async doRegister() {
                try {
                    // 调用注册API
                    const res = await register({
                        phone: this.phone,
                        password: this.password
                    });

                    // 提示成功
                    uni.showToast({ title: '注册成功', icon: 'success' });

                    // 切换到登录模式
                    setTimeout(() => {
                        this.isLogin = true;
                        this.confirmPassword = '';
                    }, 1000);

                } catch (error) {
                    // 显示错误信息
                    uni.showToast({
                        title: error.message || '注册失败',
                        icon: 'none'
                    });
                }
            },
        },
    }
</script>

<style>
/* ========================================
   温暖工业风 2.0 - 工地人文美学
   ======================================== */

/* 页面容器 */
.container {
    background: #F5F0EB;
    min-height: 100vh;
    padding: 50px 30px;
    font-family: 'Alibaba PuHuiTi', 'PingFang SC', -apple-system, BlinkMacSystemFont, 'Microsoft YaHei', sans-serif;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    position: relative;
    overflow: hidden;
}

/* 背景装饰 - 工业网格纹理 */
.container::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-image:
        linear-gradient(rgba(217, 119, 87, 0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(217, 119, 87, 0.03) 1px, transparent 1px);
    background-size: 20px 20px;
    pointer-events: none;
}

/* 顶部装饰条 */
.container::after {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: linear-gradient(90deg, #D97757, #e98363, #D97757);
}

/* Logo 包装 */
.logo-wrapper {
    position: relative;
    margin-bottom: 30px;
    animation: slideDown 0.6s ease-out;
}

@keyframes slideDown {
    from {
        opacity: 0;
        transform: translateY(-30px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* Logo */
.logo {
    width: 90px;
    height: 90px;
    display: block;
    margin: 0 auto;
    border-radius: 20px;
    box-shadow:
        0 8px 25px rgba(217, 119, 87, 0.25),
        0 2px 8px rgba(0, 0, 0, 0.08);
    border: 3px solid rgba(255, 255, 255, 0.8);
}

/* 标题 */
.title {
    color: #1a1a1a;
    font-size: 26px;
    font-weight: 700;
    text-align: center;
    margin-bottom: 8px;
    letter-spacing: 2px;
    animation: slideDown 0.6s ease-out 0.1s both;
}

.subtitle {
    color: #999;
    font-size: 13px;
    text-align: center;
    margin-bottom: 40px;
    letter-spacing: 1px;
    animation: slideDown 0.6s ease-out 0.15s both;
}

/* 表单卡片 */
.form-card {
    background: #ffffff;
    border-radius: 20px;
    padding: 30px 25px;
    box-shadow:
        0 4px 20px rgba(0, 0, 0, 0.06),
        0 1px 3px rgba(0, 0, 0, 0.04);
    position: relative;
    animation: slideUp 0.6s ease-out 0.2s both;
}

@keyframes slideUp {
    from {
        opacity: 0;
        transform: translateY(20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* 切换 Tab */
.tab-box {
    display: flex;
    justify-content: center;
    margin-bottom: 25px;
    position: relative;
}

.tab-box::after {
    content: '';
    position: absolute;
    bottom: 0;
    left: 50%;
    transform: translateX(-50%);
    width: 60%;
    height: 1px;
    background: linear-gradient(90deg, transparent, #eee, transparent);
}

.tab-item {
    padding: 12px 35px;
    font-size: 15px;
    color: #999;
    position: relative;
    transition: all 0.3s ease;
}

.tab-item.active {
    color: #D97757;
    font-weight: 600;
}

.tab-item.active::after {
    content: '';
    position: absolute;
    bottom: -1px;
    left: 50%;
    transform: translateX(-50%);
    width: 40px;
    height: 3px;
    background: #D97757;
    border-radius: 3px;
}

/* 输入框容器 */
.input-group {
    margin-bottom: 18px;
    position: relative;
}

.input-label {
    display: block;
    font-size: 12px;
    color: #999;
    margin-bottom: 8px;
    letter-spacing: 1px;
    text-transform: uppercase;
}

/* 输入框 */
.input {
    width: 100%;
    height: 52px;
    padding: 0 18px;
    border-radius: 12px;
    background: #fafafa;
    border: 2px solid transparent;
    font-size: 15px;
    color: #1a1a1a;
    transition: all 0.3s ease;
    box-sizing: border-box;
}

.input:focus {
    border-color: #D97757;
    background: #fff;
    box-shadow: 0 0 0 4px rgba(217, 119, 87, 0.1);
    outline: none;
}

.input::placeholder {
    color: #ccc;
}

/* 覆盖浏览器自动填充 */
.input:-webkit-autofill,
.input:-webkit-autofill:hover,
.input:-webkit-autofill:focus {
    -webkit-box-shadow: 0 0 0 30px #fafafa inset !important;
    -webkit-text-fill-color: #1a1a1a !important;
}

/* 密码容器 */
.password-wrapper {
    position: relative;
}

.eye-btn {
    position: absolute;
    right: 15px;
    top: 50%;
    transform: translateY(-50%);
    font-size: 12px;
    color: #999;
    padding: 8px;
    cursor: pointer;
}

/* 登录按钮 - 保留硅胶质感 */
.login-btn {
    background: linear-gradient(180deg, #e98363 0%, #D97757 50%, #c96b4b 100%);
    color: #ffffff;
    width: 100%;
    height: 52px;
    border-radius: 26px;
    margin-top: 25px;
    font-size: 16px;
    font-weight: 600;
    letter-spacing: 3px;
    border: 2px solid #a85638;
    box-shadow:
        inset 0 2px 6px rgba(255, 255, 255, 0.35),
        inset 0 -2px 6px rgba(0, 0, 0, 0.2),
        6px 6px 15px rgba(217, 119, 87, 0.35),
        -2px -2px 8px rgba(255, 255, 255, 0.3);
    transition: all 0.2s ease;
}

.login-btn:active {
    box-shadow:
        inset 0 3px 10px rgba(0, 0, 0, 0.2),
        2px 2px 6px rgba(217, 119, 87, 0.25);
    transform: translateY(2px);
}

.login-btn[disabled] {
    opacity: 0.6;
    box-shadow: none;
}

/* 提示文字 */
.hint {
    display: block;
    text-align: center;
    margin-top: 25px;
    font-size: 13px;
    color: #999;
    animation: fadeIn 0.5s ease-out 0.4s both;
}

@keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
}

.link {
    color: #D97757;
    font-weight: 500;
}

/* 底部装饰 */
.footer-decoration {
    position: absolute;
    bottom: 30px;
    left: 0;
    right: 0;
    text-align: center;
}

.footer-text {
    font-size: 11px;
    color: #ccc;
    letter-spacing: 1px;
}
</style>