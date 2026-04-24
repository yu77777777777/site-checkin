/**
 * API 请求封装
 * 这个文件负责：
 * 1. 统一配置API地址
 * 2. 封装请求方法
 * 3. 处理响应和错误
 */

// 后端API地址
// H5开发环境：使用代理，所以用相对路径
// 其他平台（小程序、App）：使用完整地址
// #ifdef H5
var BASE_URL = '/api'
// #endif
// #ifndef H5
var BASE_URL = 'http://172.20.10.4:8000/api'
// #endif

/**
 * 封装的请求方法
 * @param {string} url - 请求路径
 * @param {object} options - 请求配置
 * @returns {Promise} - 返回Promise
 */
const request = (url, options = {}) => {
  // 从本地存储获取token（用户登录凭证）
  const token = uni.getStorageSync('token')

  // 默认配置
  const defaultOptions = {
    method: 'GET',
    header: {
      'Content-Type': 'application/json',
      // 如果有token，添加到请求头
      'Authorization': token ? `Bearer ${token}` : ''
    }
  }

  // 合并配置
  const finalOptions = {
    ...defaultOptions,
    ...options,
    header: {
      ...defaultOptions.header,
      ...options.header
    }
  }

  // 返回Promise
  return new Promise((resolve, reject) => {
    // 防御：确保 resolve 和 reject 都是函数
    const safeResolve = (value) => {
      if (typeof resolve === 'function') {
        resolve(value)
      }
    }
    const safeReject = (error) => {
      if (typeof reject === 'function') {
        reject(error)
      }
    }

    uni.request({
      url: BASE_URL + url,
      ...finalOptions,
      success: (res) => {
        // 请求成功
        if (res.statusCode === 200) {
          // 业务成功
          safeResolve(res.data)
        } else if (res.statusCode === 401) {
          // 未登录或token过期
          // 如果是在登录页（url包含login），不跳转，避免死循环
          const pages = getCurrentPages()
          const currentPage = pages[pages.length - 1]
          const isLoginPage = currentPage && currentPage.route && currentPage.route.includes('login')

          if (!isLoginPage) {
            uni.removeStorageSync('token')
            uni.removeStorageSync('userInfo')
            uni.reLaunch({
              url: '/pages/login/index'
            })
          }
          safeReject(new Error(res.data?.detail || '请先登录'))
        } else {
          // 其他错误
          safeReject(new Error(res.data?.detail || '请求失败'))
        }
      },
      fail: () => {
        // 网络错误
        safeReject(new Error('网络错误，请检查网络连接'))
      }
    })
  })
}

// 导出请求方法
export default request

// ========== 用户相关API ==========

/**
 * 用户登录
 * @param {string} phone - 手机号
 * @param {string} password - 密码
 */
export const login = (phone, password) => {
  return request('/user/login', {
    method: 'POST',
    data: { phone, password }
  })
}

/**
 * 用户注册
 * @param {object} data - 注册信息
 */
export const register = (data) => {
  return request('/user/register', {
    method: 'POST',
    data
  })
}

/**
 * 获取用户信息
 */
export const getUserInfo = () => {
  return request('/user/info')
}

/**
 * 更新用户信息
 * @param {object} data - 更新的信息
 */
export const updateUserInfo = (data) => {
  return request('/user/update', {
    method: 'PUT',
    data
  })
}

/**
 * 上传头像
 * @param {string} avatar - Base64 编码的头像图片
 */
export const uploadAvatar = (avatar) => {
  return request('/user/avatar', {
    method: 'POST',
    data: { avatar }
  })
}

// ========== 打卡相关API ==========

/**
 * 打卡
 * @param {object} data - 打卡信息
 */
export const doCheckIn = (data) => {
  return request('/checkin/do', {
    method: 'POST',
    data
  })
}

/**
 * 获取今天的打卡记录
 */
export const getTodayRecords = () => {
  return request('/checkin/today')
}

/**
 * 获取指定月份的打卡记录
 * @param {number} year - 年份
 * @param {number} month - 月份
 */
export const getMonthRecords = (year, month) => {
  return request(`/checkin/month?year=${year}&month=${month}`)
}

/**
 * 获取打卡统计
 * @param {number} year - 年份
 * @param {number} month - 月份
 */
export const getStats = (year, month) => {
  return request(`/checkin/stats?year=${year}&month=${month}`)
}

/**
 * 获取工时统计（用于图表）
 * @param {number} year - 年份
 * @param {number} month - 月份
 */
export const getWorkHours = (year, month) => {
  return request(`/checkin/work-hours?year=${year}&month=${month}`)
}

/**
 * 删除今日打卡记录（测试用）
 */
export const deleteTodayRecords = () => {
  return request('/checkin/today', {
    method: 'DELETE'
  })
}

// ========== 人脸识别相关API ==========

/**
 * 人脸录入
 * @param {string} image - Base64 编码的图片
 */
export const registerFace = (image) => {
  return request('/user/register-face', {
    method: 'POST',
    data: { image }
  })
}

/**
 * 获取人脸录入状态
 */
export const getFaceStatus = () => {
  return request('/user/face-status')
}

/**
 * 人脸验证打卡
 * @param {object} data - 打卡信息（包含人脸照片）
 */
export const faceVerifyCheckin = (data) => {
  return request('/checkin/face-verify', {
    method: 'POST',
    data
  })
}

// ========== AI 相关API ==========

/**
 * AI 对话
 * @param {string} message - 用户消息
 */
export const aiChat = (message) => {
  return request('/ai/chat', {
    method: 'POST',
    data: { message }
  })
}

/**
 * 获取AI服务状态
 */
export const getAiStatus = () => {
  return request('/ai/status')
}

// ========== 设置相关API ==========

/**
 * 获取用户设置
 */
export const getSettings = () => {
  return request('/user/settings')
}

/**
 * 更新用户设置
 * @param {object} settings - 设置对象
 */
export const updateSettings = (settings) => {
  return request('/user/settings', {
    method: 'PUT',
    data: settings
  })
}

/**
 * 获取App版本信息
 */
export const getAppVersion = () => {
  return request('/user/version')
}

/**
 * 退出登录
 * 注意：由于后端没有专门的logout接口，这里只清理本地存储
 */
export const logout = () => {
  return new Promise((resolve) => {
    uni.removeStorageSync('token')
    uni.removeStorageSync('userInfo')
    resolve({ success: true })
  })
}