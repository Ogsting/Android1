// 统一的网络请求封装：baseUrl 按端区分 + 超时 + 错误拦截 + Promise
// 用法：request({ url: '/api/emps', data: { page: 1 } })  ->  Promise<数据>

// #ifdef APP-PLUS
// 模拟器里访问宿主机后端必须用 10.0.2.2；真机改成电脑的局域网 IP
const BASE_URL = 'http://10.0.2.2:8080'
// #endif
// #ifndef APP-PLUS
// H5 与微信开发者工具都跑在本机，直接 localhost 即可
const BASE_URL = 'http://localhost:8080'
// #endif

/**
 * @param {Object} options { url, method, data, header }
 * @returns {Promise<any>} 解析后的响应体
 */
export function request(options = {}) {
  return new Promise((resolve, reject) => {
    uni.request({
      url: BASE_URL + (options.url || ''),
      method: options.method || 'GET',
      data: options.data || {},
      header: Object.assign({ 'Content-Type': 'application/json' }, options.header || {}),
      timeout: 8000,
      success: (res) => {
        if (res.statusCode === 200) {
          resolve(res.data)
        } else {
          // 非 200 统一拦截，交给调用方做兜底 UI
          uni.showToast({ title: `接口异常 ${res.statusCode}`, icon: 'none' })
          reject({ type: 'http', statusCode: res.statusCode, data: res.data })
        }
      },
      fail: (err) => {
        // 断网 / 超时 / 后端未启动 都走这里
        uni.showToast({ title: '网络异常，请检查后端是否启动', icon: 'none' })
        reject({ type: 'network', error: err })
      }
    })
  })
}

/** 分页获取员工列表 */
export function fetchEmpPage(page, size, keyword) {
  return request({
    url: '/api/emps',
    method: 'GET',
    data: { page, size, keyword: keyword || '' }
  })
}

/** 获取单个员工详情 */
export function fetchEmpDetail(id) {
  return request({ url: '/api/emp/' + id, method: 'GET' })
}
