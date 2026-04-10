<template>
    <view class="container">
        <!--logo-->
        <image class="logo" src="/static/images/logo.png" mode="aspectFit"></image>

        <!--标题-->
        <text class="title">工地打卡系统</text>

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
                {{ showPassword ? '隐藏' : '显示' }}
            </text>
        </view>

        <!--注册时需要确认密码-->
        <view class="input-group" v-if="!isLogin">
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
            {{ isLoading ? '处理中...' : (isLogin ? '登录' : '注册') }}
        </button>

        <!--提示文字-->
        <text class="hint" v-if="isLogin">
            还没有账号？<text class="link" @click="isLogin = false">立即注册</text>
        </text>
        <text class="hint" v-else>
            已有账号？<text class="link" @click="isLogin = true">立即登录</text>
        </text>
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

                    // 跳转到打卡页
                    setTimeout(() => {
                        uni.reLaunch({
                            url: '/pages/checkin/index'
                        });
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
    /*页面容器*/
    .container {
        background-color: #F5F0EB;
        min-height: 100vh;
        padding: 40px 30px;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }

    /*logo*/
    .logo {
        width: 100px;
        height: 100px;
        display: block;
        margin: 0 auto 20px;
        animation: fadeIn 0.8s ease-out;
    }

    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(-20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    /*标题 */
    .title {
        color: #1a1a1a;
        font-size: 28px;
        font-weight: 600;
        text-align: center;
        margin-bottom: 30px;
        display: block;
    }

    /*切换tab*/
    .tab-box {
        display: flex;
        justify-content: center;
        margin-bottom: 30px;
    }

    .tab-item {
        padding: 10px 30px;
        font-size: 16px;
        color: #999;
        border-bottom: 2px solid transparent;
    }

    .tab-item.active {
        color: #D97757;
        border-bottom-color: #D97757;
        font-weight: bold;
    }

    /*输入框容器*/
    .input-group {
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        position: relative;
    }

    /*输入框*/
    .input {
        flex: 1;
        height: 50px;
        padding: 0 15px;
        border-radius: 8px;
        background-color: #ffffff;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    }

    /* 覆盖浏览器自动填充的蓝色背景 */
    .input:-webkit-autofill,
    .input:-webkit-autofill:hover,
    .input:-webkit-autofill:focus,
    .input:-webkit-autofill:active {
        -webkit-box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08) !important;
        -webkit-text-fill-color: #1a1a1a !important;
        transition: background-color 5000s ease-in-out 0s;
    }

    /*显示/隐藏密码按钮*/
    .eye-btn {
        position: absolute;
        right: 15px;
        font-size: 12px;
        color: #999;
    }

    /*登录按钮 - 硅胶感效果*/
    .login-btn {
        background-color: #D97757;
        /* 渐变增加质感 */
        background-image: linear-gradient(180deg, #e98363 0%, #D97757 50%, #c96b4b 100%);
        color: #ffffff;
        width: 100%;
        height: 50px;
        border-radius: 25px;
        margin-top: 30px;
        font-size: 16px;
        font-weight: bold;
        /* 深色边框 */
        border: 2px solid #a85638;
        /* 内阴影 + 外阴影：营造通透硅胶感 */
        box-shadow:
            inset 0 2px 6px rgba(255, 255, 255, 0.3),  /* 内高光 */
            inset 0 -2px 6px rgba(0, 0, 0, 0.2),       /* 内阴影 */
            4px 4px 10px rgba(0, 0, 0, 0.2),           /* 外阴影 */
            -2px -2px 6px rgba(255, 255, 255, 0.2);    /* 外高光 */
        transition: all 0.2s ease;
    }

    .login-btn:active {
        /* 按下时阴影变小，模拟凹陷效果 */
        box-shadow:
            inset 0 3px 8px rgba(0, 0, 0, 0.15),
            2px 2px 5px rgba(0, 0, 0, 0.15),
            -1px -1px 3px rgba(255, 255, 255, 0.1);
        transform: translateY(2px);
    }

    .login-btn[disabled] {
        opacity: 0.6;
        box-shadow: none;
    }

    /*提示文字*/
    .hint {
        display: block;
        text-align: center;
        margin-top: 20px;
        font-size: 14px;
        color: #999;
    }

    .link {
        color: #D97757;
    }
</style>